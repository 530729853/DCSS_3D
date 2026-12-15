"""Local stereo mixer. Only the audio thread reads sample data."""
import json, queue, random, time
import numpy as np
from lobby_music import LobbyMusic, TRACK, FRAMES, relative_gain
from sound_events import Director,MAGIC

# Exploration, alert, fight, danger, critical, aftermath, recovery.
# A switch fades the current music to silence before starting another cue.
FADE_SECONDS=.12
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
    beat='beat_'+base[3:] if base.startswith('ii_') else 'stride'
    key,gain=((base,1),('watch',1),(beat,1.2),('siege',1.2),
              ('pulse',1),('echo',1),('haven',1))[mode]
    return {key:gain}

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
        current=None
        gain=0.
        fade_step=FRAMES/(RATE*FADE_SECONDS)
        clock=phase=0
        base=None
        origin=0
        pending=active=None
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
                if category in ('07','08','bg'):
                    if key in ('冒险者死亡','重见天光 · 逃出地牢'):
                        for v in voices:v[3]=True
                    # The newest accepted event replaces any queued music.
                    pending=(key,offset,length,amount,clock+int(delay*RATE))
                    continue
                if len(voices)>=16:voices.pop(0)
                voices.append([data[offset:offset+length],-int(delay*RATE),amount,False])
            mix=np.zeros((FRAMES,2))
            remaining=[]
            for v in voices:
                samples,pos,amount,fade=v
                i=max(0,-pos)
                n=min(FRAMES-i,len(samples)-max(0,pos))
                if n>0:
                    volume=EFFECT_GAIN
                    if fade:volume=volume*(1-ramp[i:i+n])
                    mix[i:i+n]+=samples[max(0,pos):max(0,pos)+n]*(volume*amount)
                v[1]+=FRAMES
                if not fade and v[1]<len(samples):remaining.append(v)
            voices=remaining
            # A single slot for all music, including one-shot event scores.
            # Finish fading the previous source before consuming a pending cue.
            wanted,amount=next(iter(layers(scene,time.monotonic()).items()),(None,0.))
            if not gain and not active:
                if pending:
                    if clock>=pending[4]:
                        active,pending=pending,None
                        current,start,size,amount,_=active
                        origin=clock
                    else:
                        current=None
                else:
                    current=wanted
                    origin=phase
            if current:
                if active:
                    _,start,size,amount,_=active
                    samples=data[start:start+size]
                    pos=clock-origin
                else:
                    if current=='menu':samples=menu
                    else:
                        start,size=bank[current][0][:2]
                        samples=data[start:start+size]
                    pos=(clock-origin)%len(samples)
                level=self.volume if current=='menu' else self.combat.volume
                goal=amount*relative_gain(level)*(86/80 if current=='menu' else .86)
                if pending or (not active and current!=wanted):goal=0.
                new=gain+max(-fade_step,min(fade_step,goal-gain))
                block=samples[pos:pos+FRAMES]
                if not active and len(block)<FRAMES:
                    block=np.vstack((block,samples[:FRAMES-len(block)]))
                mix[:len(block)]+=block*(gain+(new-gain)*ramp[:len(block)])
                gain=new
                if active and (pos+FRAMES>=size or (pending and not gain)):
                    active=current=None
                    gain=0.
            clock+=FRAMES
            hot=np.abs(mix)>30000
            peaks=mix[hot]
            mix[hot]=np.sign(peaks)*(30000+2767*np.tanh((np.abs(peaks)-30000)/2767))
            yield mix.astype('<i2').tobytes()

