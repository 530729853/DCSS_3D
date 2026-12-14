"""Local stereo mixer. Only the audio thread reads sample data."""
import json, queue, random, time
import numpy as np
from lobby_music import LobbyMusic, TRACK, FRAMES, relative_gain
from sound_events import Director,MAGIC

# Exploration, alert, fight, danger, critical, aftermath, recovery.
LEVELS = (
 (1,0,0,0,0), (.84,.18,.65,0,0), (.85,.85,.31,0,0),
 (.74,1.22,.51,.41,.19), (.46,.11,.47,0,1),
 (.84,.1,.23,0,0), (.89,0,0,0,0))
RATE=44100
EFFECT_GAIN=.8
FIXED_SAMPLES={'石板','浅水','挥动','发射',MAGIC}
PRIORITY={
    '沿阶上行':1,'沿阶下行':1,'解除围困':1,'发现隐秘入口':1,'发现宝藏':1,
    '初见新分支':2,'具名强敌现身':2,'远古强敌苏醒':2,'踏入地牢':2,
    '神明赐福':2,'神明惩罚':2,'限时传送门关闭':2,'背弃神明':2,'立誓信奉':2,
    '击败重要敌人':3,'取得神器':3,'取得符文':3,'集齐三枚符文':4,
    '夺得佐特宝珠':5,'冒险者死亡':6,'重见天光 · 逃出地牢':6,
}

def layers(scene,now):
    base,mode,changed=scene
    if not base:return {}
    if base=='menu':return {base:1}
    if mode==5 and now-changed>10:mode=0
    if mode==6 and now-changed>16:mode=0
    gain=1.41 if mode in (2,3) else 1
    beat='beat_'+base[3:] if base.startswith('ii_') else 'stride'
    result={k:v*gain for k,v in zip((base,beat,'watch','siege','pulse'),LEVELS[mode]) if v}
    if mode==6:result['haven']=.46
    if mode==5:result['echo']=.15
    return result

class GameAudio(LobbyMusic):
    def __init__(self,*args):
        super().__init__(*args)
        self.scene=('',0,0)
        self.events=queue.SimpleQueue()
        self.director=Director(self)
        self.last={}
        self.game=False
        self.ended=False
        self.panel=(None,0,0)
        self.error=None
        self.priority=(0,0.)

    def update(self,page):
        if not self.game and page:
            self.scene=('' if page in ('welcome','lessonstart') else 'menu',0,0)
        if self.enabled and not self.worker:super().update('audio')

    def cue(self,key,delay=0,gain=1):
        if not self.enabled or self.ended:return
        t=time.monotonic()
        if t-self.last.get(key,-100)<.055:return
        # Give narrative cues room to finish across fast turns.
        rank=PRIORITY.get(key,0)
        if rank:
            if self.priority[0]>rank and self.priority[1]>t:return
            self.priority=(rank,t+(.8 if rank==1 else 2.8 if rank<4 else 8.))
        self.last[key]=t
        self.events.put((key,delay,gain))

    def sync(self,game):
        # Audio failures must not put the game into its manual recovery mode.
        try:
            self.director.sync(game)
        except (ValueError,IndexError,TypeError,AttributeError,KeyError) as exc:
            self.error=str(exc)

    def stream(self):
        try:
            super().stream()
        except (KeyError,TypeError,IndexError,BufferError,MemoryError) as exc:
            self.error=str(exc)
            self.enabled=False

    def passage(self,kind,feature=''):
        self.game=True
        if kind=='enter':
            self.scene=('',0,0)
            self.cue('踏入地牢')
        elif kind in ('exit','death'):
            if self.ended:return
            self.scene=('',0,0)
            self.cue('冒险者死亡' if kind=='death' else '重见天光 · 逃出地牢')
            self.ended=True
        elif feature.startswith(('stone_stairs','escape_hatch')):
            self.cue('上楼' if kind=='up' else '下楼')
            self.cue('沿阶上行' if kind=='up' else '沿阶下行',.12)
        elif feature.startswith(('enter_','exit_')):
            self.cue('开门')

    def observe(self,dash):
        new=(dash.group,dash.tab,dash.category)
        if new==self.panel:return
        old,self.panel=self.panel,new
        if new[0]=='i' and old[0]!='i':self.cue('背包打开')
        elif old[0]=='i' and new[0]!='i':self.cue('背包关闭')
        elif new[0] and old[0]:self.cue('切换标签')

    def chunks(self,wav):
        bank=json.loads(TRACK.with_name('bank.json').read_text('utf8'))
        data=np.memmap(TRACK.with_name('game.pcm'),mode='r',dtype='<i2').reshape(-1,2)
        menu=np.frombuffer(wav.readframes(wav.getnframes()),'<i2').reshape(-1,2)
        rng=random.Random()
        last={}
        voices=[]
        levels={}
        clock=phase=0
        base=None
        origins={}
        duck=1.
        ramp=np.linspace(0,1,FRAMES)[:,None]
        while not self.done.is_set():
            scene=self.scene
            if scene[0]!=base:
                base=scene[0]
                phase=clock
            while not self.events.empty():
                key,delay,amount=self.events.get()
                variants=bank[key][:1] if key in FIXED_SAMPLES else bank[key]
                index=rng.randrange(len(variants))
                if len(variants)>1 and last.get(key)==index:
                    index=(index+rng.randrange(1,len(variants)))%len(variants)
                last[key]=index
                offset,length,category,_=variants[index]
                major=category=='07'
                if major:
                    if key in ('冒险者死亡','重见天光 · 逃出地牢'):
                        for v in voices:v[4]=True
                    for v in voices:
                        if v[3]:v[4]=True
                elif len(voices)>=16:
                    voices.pop(next(i for i,v in enumerate(voices) if not v[3] or v[4]))
                voices.append([data[offset:offset+length],-int(delay*RATE),amount,major,False])
            mix=np.zeros((FRAMES,2))
            remaining=[]
            for v in voices:
                samples,pos,amount,major,fade=v
                i=max(0,-pos)
                n=min(FRAMES-i,len(samples)-max(0,pos))
                if n>0:
                    volume=.86*relative_gain(self.combat.volume) if major else EFFECT_GAIN
                    if fade:volume=volume*(1-ramp[i:i+n])
                    mix[i:i+n]+=samples[max(0,pos):max(0,pos)+n]*(volume*amount)
                v[1]+=FRAMES
                if not fade and v[1]<len(samples):remaining.append(v)
            voices=remaining
            duck+=((.32 if any(v[3] for v in voices) else 1)-duck)*.12
            desired=layers(scene,time.monotonic())
            for key in levels.keys() | desired.keys():
                prior=levels.get(key,0)
                if key not in levels:origins[key]=phase
                level=self.volume if key=='menu' else self.combat.volume
                goal=desired.get(key,0)*relative_gain(level)*duck*(86/80 if key=='menu' else .86)
                new=prior+(goal-prior)*(.24 if not level or not base else .075)
                if new<.0001 and not goal:
                    levels.pop(key,None)
                    continue
                levels[key]=new
                if key=='menu':samples=menu
                else:
                    start,size=bank[key][0][:2]
                    samples=data[start:start+size]
                pos=(clock-origins[key])%len(samples)
                block=samples[pos:pos+FRAMES]
                if len(block)<FRAMES:block=np.vstack((block,samples[:FRAMES-len(block)]))
                mix+=block*(prior+(new-prior)*ramp)
            clock+=FRAMES
            hot=np.abs(mix)>30000
            peaks=mix[hot]
            mix[hot]=np.sign(peaks)*(30000+2767*np.tanh((np.abs(peaks)-30000)/2767))
            yield mix.astype('<i2').tobytes()

