"""DCSS is the only turn engine. Synchronize on its ready() callback."""
import feedback
import math
from collections import deque
import json,sys,os,time,threading,re,shutil,hashlib
from pathlib import Path
import encounter as c
import entities as ent
import world as w
from native import Reader
from plans import e
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(c.GAME/'zh_console'))
import front
import localize as zh
import combat_fx
import spell_fx
import held
import english
MARK=re.compile(r'ZVIEW(\d+)\|([^|]+)\|([^|]+)\|END\|([^|]+)\|')
HERE=re.compile(r'\((\d+), (\d+)\)')
MAGIC_GUIDE='B 管理法术   大写 Z 施法   方向键瞄准   空格确认'
TRAVEL_MS=125
CONFIG=c.CONFIG+f"travel_delay = {TRAVEL_MS}\nexplore_delay = {TRAVEL_MS}\n"+"""
default_autopickup = true
dump_order -= messages
dump_order += playerhistory
travel_key_stop = true
show_travel_trail = true
feature += travel trail {96}
prompt_menu = true
restart_after_game = false
{
"""+ent.LUA+"""
function playerhistory()
 local ok,history=pcall(crawl.messages,300)
 if not ok or type(history)~="string" then return "" end
 local entries={}
 local internal=false
 for line in history:gmatch("[^\\n]+") do
  local s=line:gsub("<[^>]+>","")
  -- Wizard map reads start at the interpreter and end at the next ready marker.
  if s:find("Enter Wizard Command") or s:find("exit interpreter") then internal=true end
  if s:find("ZVIEW%d+") then internal=false end
  if not internal and not (s:find("^%s*[%w+/=|]+%s*$")
   or s:find("|END") or s:find("abc=") or s:find("code%[") or s:find("dgn%.")
   or s:find(":=?@",1,true)
   or s:find("ZOBJ") or s:find("ZVIEW") or s:find("ZVIT") or s:find("ZFAIL")
   or s:find("^%s*>") or s:find("^MAP%d") or s:find("^DEF.|") or s:find("interpreter")
   or s:find("crawl%.") or s:find("^function ") or s:find("^local ") or s:find("^a,b=")
   or s:find("^or 0%)") or s:find("^%s*$")) then
   table.insert(entries,s)
   if #entries>20 then table.remove(entries,1) end
  end
 end
 if #entries==0 then return "" end
 return "Message History\\n\\n"..table.concat(entries,"\\n")
end
counter=0
local attack_offset=""
function dcss3d_attack(dx,dy)
 attack_offset="|A"..dx..","..dy
end
function ready()
 counter=counter+1
 local ok,num=pcall(collect_scene)
 crawl.mpr("ZVIEW"..counter.."|"..you.where().."|"..view.feature_at(0,0).."|END|"..you.name().."|"..(ok and num or "ERR")..attack_offset)
 attack_offset=""
end
}
"""

def read_meters(rows, hp='—', mp='—'):
    """Use the visible turn, retaining the last value during partial console draws."""
    health=re.search(r'\bHealth:\s*(-?\d+)\s*/\s*(\d+)(?!\d)',rows[2])
    magic=re.search(r'\bMagic:\s*(\d+)\s*/\s*(\d+)(?!\d)',rows[3])
    if health:hp='/'.join(health.groups())
    if magic:mp='/'.join(magic.groups())
    return hp,mp

def map_hud(rows):
    # A transformed player occupies the same cell but may be b, D, #, etc.
    return ('Health:' in rows[2] and 'Time:' in rows[8]
            and len(rows[10])>16 and not rows[10][16].isspace())

def marker(rows):
    # ready() is authoritative even if the centre glyph has not been drawn.
    if 'Health:' not in rows[2]:return None
    last=next((v for v in reversed(rows[21:]) if v.strip()),'')
    return MARK.search(last)

def teaching_data(saves):
    # Crawl packs BOTH text sources into hints.db and may reuse an older
    # database even after the portable folder has been updated in place.
    sources=[(c.GAME/'dat'/'descript'/filename).read_bytes()
             for filename in ('tutorial.txt','hints.txt')]
    db=saves/'db'
    db.mkdir(exist_ok=True)
    stamp=db/'teaching.sha256'
    digest=hashlib.sha256(b'\0'.join(sources)).hexdigest().encode('ascii')
    if not stamp.exists() or stamp.read_bytes()!=digest:
        cache=db/'hints.db'
        if cache.is_file():cache.replace(db/'hints.db.previous')
        stamp.write_bytes(digest)
    return {key.strip():body.strip() for source in sources
            for section in source.decode('utf-8-sig').split('%%%%') if section.strip()
            for key,_,body in [section.strip().partition('\n')]}

class Game(c.Engine):
    english=False
    log_en=title_en=''
    def actor_name(self,kind):
        return ent.species[kind][0] if self.english else ent.actor_label(kind)

    def __init__(self,work,source=None,name='EmberVale',extra=''):
        self.work=work.resolve()
        self.work.mkdir(parents=True,exist_ok=True)
        saves=self.work/'saves'
        saves.mkdir(exist_ok=True)
        self.teaching=teaching_data(saves)
        self.tips=[]
        self.save=saves/(name+'.cs') if name else None
        if source and not self.save.exists():shutil.copyfile(source,self.save)
        # Crawl can update the save as soon as it opens a character.
        self.camera_files={}
        for path in ([self.save] if self.save else saves.glob('*.cs')):
            camera=self.work/('camera.json' if name or path.stem.lower()=='wander' else 'camera_'+path.stem+'.json')
            if camera.is_file() and path.is_file():
                try:
                    rec=json.loads(camera.read_text(encoding='utf8'))
                    if rec.get('save')==hashlib.sha256(path.read_bytes()).hexdigest():
                        self.camera_files[path]=rec
                except (ValueError,OSError,AttributeError):pass
        (self.work/'init.txt').write_text(CONFIG,encoding='ascii')
        self.screen=c.CrawlScreen(90,32)
        self.lock=threading.Lock()
        self.seq=0
        self.changed=time.monotonic()
        self.pty=c.winpty.PTY(90,32)
        player=f' -name {name}' if name else ''
        self.pty.spawn(str(c.GAME/'crawl.exe'),cmdline=' -rc init.txt -wizard'+player+' -extra-opt-last save_dir=saves'+extra,cwd=str(self.work))
        self.reader=threading.Thread(target=self.pump,daemon=True)
        self.reader.start()
        self.world=None
        self.combat=combat_fx.Combat()
        self.gear=held.Gear()
        self.spell_fx=spell_fx.SpellFX()
        self.direction=6
        self.auto_origin=None
        self.camera_file=self.work/'camera.json'
        self.saved_view={}
        self.stamp=0
        self.state=None
        self.travel_clock=''
        self.visible_meters=None
        self.log=''
        self.hero=''
        self.mobs={}
        self.plants={}
        self.asleep=set()
        self.loot={}
        self.doors={}
        self.history=deque(maxlen=500)
        self.lastlog=[]
        self.reload=False
        self.notice=''
        self.over=False
        self.coach=''

    def wait(self,test,timeout=3,key=''):
        before=self.seq if key else -1
        if key:self.pty.write(key)
        stop=time.monotonic()+timeout
        while time.monotonic()<stop and self.pty.isalive():
            if self.seq>before and time.monotonic()-self.changed>.025:
                with self.lock:rows=self.screen.display
                if test(rows):return rows
            time.sleep(.005)
        raise RuntimeError('等待 DCSS 画面超时')

    def snapshot(self,rows):
        # Wizard mode lives exclusively in the separate 3D save.
        if '*WIZARD*' not in rows[0]:
            self.wait(lambda r:'Confirm with "wiz"' in ''.join(r[21:]),key='&')
            self.wait(lambda r:'*WIZARD*' in r[0] and 'Enter Wizard Command' in ''.join(r[21:]),key='wiz\r')
            key='\x14'
        else:key='&\x14'
        self.wait(lambda r:'interpreter' in ''.join(r[21:]),key=key)
        reader=Reader.__new__(Reader)
        reader.g=self
        reader.first=True
        try:
            data=reader.read()
            reader.cmd(combat_fx.VITALS)
        finally:rows=self.wait(marker,key='\x1b')
        old_branch=self.world.branch if self.world else None
        self.world=w.World(w.decode(data['terrain']),w.decode(data['zones']),data['branch'],data['start'])
        # install() replaces the raycast masks and resets the discovery set.
        # Keep explored cells when refreshing the same, stationary level.
        seen=e.SEEN if old_branch==self.world.branch and not old_branch.startswith('Abyss') else None
        heading=self.world.activate()[2]
        if old_branch is None and np.any(self.world.zones=='tutorial_lesson1'):
            heading=0
        if not self.coach and np.any(self.world.zones=='tutorial_lesson4'):
            self.coach=MAGIC_GUIDE
        if seen is not None:e.SEEN.update(seen)
        if old_branch!=self.world.branch:
            self.direction=heading
            if old_branch is None and self.saved_view.get('branch')==self.world.branch and self.saved_view.get('xy')==data['start']:
                self.direction=int(self.saved_view.get('direction',heading))%8
        self.doors={};self.loot={}
        self.reload=False
        return rows,data['start']

    def update_terrain(self,runs):
        old=self.world
        changes={}
        for (u,v),code in runs:
            idx,length=divmod(code-7000,16)
            feature=ent.features[idx]
            for offset in range(length+1):
                dy,dx=divmod(u-self.x+8+offset,17)
                x,y=self.x+dx-8,v+dy
                if 0<x<=80 and 0<y<=70 and old.padded[y,x]!=feature:
                    changes[x,y]=feature
        if not changes:return
        # Rebuild all renderer masks, props and minimap cells together. Avoid
        # truncating new names to the previous NumPy string column width.
        terrain=old.padded[1:-1,1:-1].astype(object)
        for (x,y),feature in changes.items():terrain[y-1,x-1]=feature
        world=w.World(terrain.astype(str),old.zones[1:-1,1:-1],old.branch,(self.x-1,self.y-1))
        seen=e.SEEN.copy()
        world.opened={p for p in e.DOORS if p not in changes and not e.CLOSED[p[1],p[0]]}
        world.activate()
        e.SEEN.update(seen)
        e.SEEN.update(changes)
        self.world=world

    def travel_frame(self,rows):
        # During travel Crawl redraws the centred viewport without ready().
        # Never open X here: a single input would interrupt the native route.
        if not self.state or not map_hud(rows):return False
        # The trail survives the end of travel. A pending choice owns the keyboard.
        tail=' '.join(rows[21:]).rsplit('ZVIEW',1)[-1].strip()
        if re.search(r'Increase \([Ss]\)trength|Uppercase letters only|\([yYnN]/[yYnN]\)|\? *$|--more--',tail):
            self.travel_clock=''
            return False
        if rows[7].partition('Place:')[2]!=self.viewport[7].partition('Place:')[2]:return False
        clock=re.search(r'Time:\s*([\d.]+)',rows[8])
        if not clock or clock[1]==self.clock:return False
        if clock[1]==self.travel_clock:
            self.visible_meters=read_meters(rows,*(self.visible_meters or (self.hptext,self.mptext)))
            return True
        # The previous square is marked by Crawl's travel trail (ASCII 96).
        # At bends or retraced paths, align earlier marks and static terrain
        # with the previous viewport. Opening a door can take a stationary turn.
        candidates=[]
        for dx,dy in (*e.DIRECTIONS,(0,0)):
            x,y=self.x+dx,self.y+dy
            if not (1<=x<=80 and 1<=y<=70) or self.world.grid[y,x]=='#':continue
            trail=rows[10-dy][16-dx]=='`'
            score=12 if trail else 0
            for j in range(1,20):
                for i in range(1,32):
                    a,b=self.viewport[j+dy][i+dx],rows[j][i]
                    if (i,j)==(16,10) or (i+dx,j+dy)==(16,10):continue
                    if a=='`' or b=='`':score+=4 if a==b else -4
                    elif a in '#.7+<>' and b in '#.7+<>':score+=1 if a==b else -1
            candidates.append((score,trail,dx,dy))
        if not candidates or not self.travel_clock and not any(t for _,t,_,_ in candidates):return False
        _,_,dx,dy=max(candidates)
        self.viewport=rows
        self.travel_clock=clock[1]
        # Keep the last committed turn for damage, sound and hit effects.
        self.visible_meters=read_meters(rows,*(self.visible_meters or (self.hptext,self.mptext)))
        if dx or dy:
            self.x+=dx
            self.y+=dy
            self.direction=e.DIRECTIONS.index((dx,dy))
            self.state=self.x,self.y,self.direction
            self.feature=self.world.padded[self.y,self.x]
        for x,y in e.DOORS:
            i,j=x-self.x+16,y-self.y+10
            if 0<=i<33 and 0<=j<21 and rows[j][i] in "'@`":e.CLOSED[y,x]=False
        return True

    def synchronize(self,rows):
        incoming=marker(rows)
        if not incoming:return False
        origin,self.auto_origin=self.auto_origin,None
        aim=re.search(r'\|A(-?\d+),(-?\d+)',incoming.string) if origin else None
        prior_pose=self.state
        self.hero=incoming[4]
        previous=self.world
        old_hp=getattr(self,'hptext','')
        old_clock=getattr(self,'clock','')
        if previous is None:
            if self.save is None:
                name=incoming[4]
                self.save=self.work/'saves'/(name+'.cs')
                if name.lower()!='wander':
                    self.camera_file=self.work/('camera_'+name+'.json')
            self.saved_view=self.camera_files.get(self.save,{})
            if not self.coach:self.coach=self.saved_view.get('coach','')
            if 'F2 后按 z 施法' in self.coach or self.coach==MAGIC_GUIDE.replace('空格确认','回车确认'):self.coach=MAGIC_GUIDE
        branch=incoming[2]
        self.tips=[]
        messages=[]
        for line in reversed(rows[21:]):
            if not line.strip():continue
            if MARK.search(line):
                if MARK.search(line)[1]!=incoming[1]:break
                continue
            msg=line.partition('ZOBJ')[0].strip(' _;')
            if msg:messages.insert(0,msg)
        if any(s.startswith(('Casting: ','Aiming: ')) for s in messages):
            messages=[s for s in messages if not s.startswith(('Casting: ','Aiming: ','Aim: ','Press: ? - help,','Confirm with . or Enter, or press ?','Cast which spell?'))]
        messages=feedback.clean(messages)
        if messages:
            if self.coach and previous is not None:
                compact=''.join(''.join(messages).split())
                self.tips=list(dict.fromkeys(t for t in self.teaching.values()
                                             if t and ''.join(t.split()) in compact))
            self.log_en=' '.join(english.paragraphs(messages))
            last=messages[-1]
            if last=='Thought so.' and self.hptext.startswith('0/'):
                messages=['你选择了原地复活。']
            chosen=re.match(r"Now building '([^']+)'",last)
            if chosen:messages=['已选择「'+ent.label(chosen[1])+'」。打开魔法 → 特殊能力 → 建造地形，选择放置位置。']
            elif last.startswith("No features matching '"):messages=['未找到匹配的地形，请重新选择。']
            elif 'place feature and continue' in ' '.join(messages):
                # A build can change many tiles without moving or spending a turn.
                # Read the committed floor once, including cells outside our LOS.
                self.reload=True
                messages=['已退出地形放置，地图已同步。']
            # The target picker can leave its instructions above the outcome.
            if any('shatters into small pieces.' in s or 'damaged grate falls apart.' in s for s in messages):
                messages=[s for s in messages if not s.startswith(('Aiming: Dig','Press: ? - help, Shift-Dir'))]
            self.log=zh.message(' '.join(messages).replace('Trog says: Kill them all!','特罗格说：“杀光他们！”'),self.hero)
            turn=(branch,re.search(r'Time:\s*([\d.]+)',rows[8]))
            turn=(turn[0],turn[1][1] if turn[1] else None)
            entry=self.log,self.log_en
            if self.history and turn[1] and getattr(self,'last_entry',None)==(turn,entry):
                self.repeats+=1
                self.history[-1]=tuple(f'{v} ×{self.repeats}' for v in entry)
            else:
                self.last_entry=turn,entry
                self.repeats=1
                self.history.append(entry)
        if previous is None or previous.branch!=branch or self.reload:
            rows,(x,y)=self.snapshot(rows)
        else:
            # The X screen exposes engine coordinates even on a miss or a blink.
            view=self.wait(lambda r:HERE.search(r[0]) and 'help' in r[0],key='X')
            x,y=map(int,HERE.search(view[0]).groups())
            rows=self.wait(marker,key='\x1b')
            if branch.startswith('Abyss') and max(abs(x+1-self.x),abs(y+1-self.y))>1:
                rows,(x,y)=self.snapshot(rows)
        # A crowded LOS can exceed the message pane. X/Esc refreshes it without a turn.
        pages={}
        for _ in range(10):
            pageinfo=re.search(r'\|(\d+)/(\d+)/(\d+)',marker(rows).string)
            if not pageinfo:raise RuntimeError('没有收到实体数据')
            page,total,count=map(int,pageinfo.groups())
            pages[page]=list(ent.decode(rows,x+1,y+1))
            if len(pages)==total:break
            self.wait(lambda r:HERE.search(r[0]) and 'help' in r[0],key='X')
            rows=self.wait(marker,key='\x1b')
        if sum(map(len,pages.values()))!=count:raise RuntimeError('实体列表不完整')
        self.stamp=int(marker(rows)[1])
        self.x,self.y=x+1,y+1
        self.state=(self.x,self.y,self.direction)
        self.hptext,self.mptext=read_meters(rows)
        self.visible_meters=None
        self.clock=rows[8].split('Time:')[-1].strip().split()[0] if 'Time:' in rows[8] else '-'
        self.title_en=rows[0][37:].replace('*WIZARD*','').strip()
        self.title=zh.title(self.title_en)
        if re.search(r'\bBat\b',rows[11][37:]):
            self.title+=' · 蝙蝠形态'
            self.title_en+=' · Bat form'
        self.mobs={};self.asleep=set();self.plants={}
        self.conditions={}
        self.defences={}
        self.resists={}
        self.actors={};self.goods={};self.clouds={};self.neutral=set()
        self.loot={}
        records=dict()
        terrain=[]
        equip={}
        self.audio_stats={}
        self.worn_slots={}
        for pos,code in (pair for page in pages.values() for pair in page):
            if code<2000:
                kind=code%1000
                if kind not in ent.species:continue
                name,ch,shape,_,_,flags,_=ent.species[kind]
                self.actors[pos]=kind
                if code>=1000 or 'no_threat' in flags:
                    self.neutral.add(pos)
                    self.plants[pos]=ch
                else:self.mobs[pos]=ch
            elif 2000<=code<2000+len(ent.wounds):
                self.conditions[pos]=[ent.wounds[code-2000]]
            elif 2100<=code<2100+len(ent.condition_names):
                status=ent.condition_names[code-2100]
                self.conditions.setdefault(pos,[]).append(status)
                if status=='睡眠':self.asleep.add(pos)
            elif 3000<=code<3256:self.defences[pos]=divmod(code-3000,16)
            elif 2500<=code<3000:
                value=code-2500
                self.resists[pos]=(value//125,value//25%5,value//5%5,value%5)
            elif 3300<=code<3700:
                key=33 if code<3400 else 34 if code<3600 else 36
                equip[key]=code-key*100
            elif 3700<=code<3900:
                letter='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'[code%100]
                self.worn_slots[letter]=(pos[0]-self.x+4,code>=3800)
            elif 3900<=code<4000:
                self.audio_stats[code-3900]=(pos[1]-self.y+8)*17+pos[0]-self.x+8
            elif 4000<=code<5000:self.goods[pos]=ent.items[code-4000]
            elif 5000<=code<6000:self.clouds[pos]=ent.clouds[code-5000]
            elif code>=7000:terrain.append((pos,code))
            elif code>=6000:records[pos]=ent.features[code-6000]
        self.gear=held.decode(equip)
        self.update_terrain(terrain)
        if self.world.grid[self.y,self.x]=='#':
            rows,_=self.snapshot(rows)
            self.stamp=int(marker(rows)[1])
        with self.lock:
            for j,row in enumerate(rows[:21]):
                for i,ch in enumerate(row[:33]):
                    u,v=self.x+i-16,self.y+j-10
                    if not (0<u<=80 and 0<v<=70):continue
                    cell=self.screen.buffer[j][i]
                    if (u,v) in self.actors and cell.bg=='blue':self.asleep.add((u,v))
                    if (u,v) in self.goods:
                        if self.goods[u,v]=='Unknown' and ch in '$!?):[|/=%("}{':self.goods[u,v]=ch
                        self.loot[u,v]=ch if ch in '$!?):[|/=%("}{' else '*'
                    if cell.fg=='brightblack' or ch==' ':continue
                    if ch in "+'" and (u,v) in e.DOORS:e.CLOSED[v,u]=ch=='+'
                    if (u,v) in self.actors:continue
                    if ch in '$!?):[|/=%("}{':
                        self.loot[u,v]=ch
                    if (u,v) in e.DOORS and ch in '@.':e.CLOSED[v,u]=False
        if (self.x,self.y) in e.DOORS:e.CLOSED[self.y,self.x]=False
        self.world.live=self
        self.traps=records
        self.feature=marker(rows)[3]
        if previous is None or previous.branch!=branch:self.combat=combat_fx.Combat()
        advanced=bool(old_clock and old_clock!=self.clock)
        if previous and previous.branch==branch:
            # Preserve an exact ranged bearing on idle turns, but never
            # override a manual turn or Space's choice of adjacent enemy.
            if (prior_pose and prior_pose[:2]==self.state[:2]
                    and round(prior_pose[2])%8==self.direction and not self.combat.target):
                self.state=prior_pose
            if origin and advanced:
                if aim:
                    target=(origin[0]+int(aim[1]),origin[1]+int(aim[2]))
                    self.combat.target=target
                    self.face(target[0]-self.x,target[1]-self.y)
                else:
                    # Approach turns follow the actual step, including detours.
                    dx,dy=self.x-origin[0],self.y-origin[1]
                    if (dx,dy) in e.DIRECTIONS:self.face(dx,dy)
        if advanced or previous is None or previous.branch!=branch or set(self.mobs)!=self.combat.vitals.keys():
            rows,vitals=combat_fx.sample(self,rows,marker)
            self.stamp=int(marker(rows)[1])
        else:vitals=self.combat.vitals
        before,after=re.match(r'-?\d+',old_hp),re.match(r'-?\d+',self.hptext)
        loss=int(before[0])-int(after[0]) if before and after else 0
        now=time.monotonic()
        message=' '.join(messages)
        impact=self.spell_fx.finish(now,advanced,message,self.actors)
        if self.spell_fx.start==now and self.spell_fx.notice:
            message=self.spell_fx.notice+' '+message
        self.audio_frame=(now,advanced,loss,message,self.combat.target,impact)
        self.viewport=rows
        self.travel_clock=''
        self.combat.resolve(now,vitals,loss,advanced,message,impact,self.spell_fx.target,self.spell_fx)
        if advanced and re.search(r'\bYou (?:shoot|fire|sling|launch|hit|slash|puncture|strike|punch|whip|barely miss|miss)\b',message):
            self.combat.swing=now
        return True

    def monster_info(self,pos):
        kind=self.actors[pos]
        name=self.actor_name(kind)
        vitals=self.combat.vitals.get(pos)
        if vitals and vitals[0]==kind:name+=f' HP {vitals[1]}'
        states=list(self.conditions.get(pos,()))
        if pos in self.asleep:states.append('睡眠')
        if self.english:states=[ent.status_en.get(s,s) for s in states]
        return ' · '.join([name,*dict.fromkeys(states)])

    def describe(self):
        names=[]
        for pos in sorted(self.mobs,key=lambda p:max(abs(p[0]-self.x),abs(p[1]-self.y)))[:3]:
            names.append(self.monster_info(pos))
        if self.english:return 'x Inspect  '+'  /  '.join(names) if names else 'No enemies in sight'
        return 'x 查看  '+'  /  '.join(names) if names else '附近未见敌人'

    def focus(self):
        dx,dy=e.DIRECTIONS[self.direction]
        for dist in range(1,5):
            p=self.x+dx*dist,self.y+dy*dist
            if not (0<=p[0]<self.world.grid.shape[1] and 0<=p[1]<self.world.grid.shape[0]):break
            if e.CLOSED[p[1],p[0]] or e.SOLID[p[1],p[0]]:break
            n=None
            ahead=f'Ahead ({dist})  ' if self.english else f'前方 {dist} 格  '
            if p in self.mobs:return ahead+self.monster_info(p)
            if p in self.actors:n=self.actor_name(self.actors[p])
            elif p in self.goods:n=self.goods[p]
            elif p in self.traps:n=self.traps[p]
            elif p in self.clouds:n=self.clouds[p]
            elif p in self.world.props:n=str(self.world.padded[p[1],p[0]])
            if n:return ahead+(n if self.english else ent.label(n)).replace('_',' ')
        return ''

    def face(self,dx,dy):
        if dx or dy:
            angle=math.atan2(dy,dx)*4/math.pi%8
            self.direction=round(angle)%8
            self.state=self.x,self.y,angle

    def key_for(self,k):
        self.combat.target=None
        self.auto_origin=(self.x,self.y) if k=='\t' else None
        if k=='Z':
            return 'Z' if 'Use Z to cast anyway' in getattr(self,'log_en','') else 'z'
        if k in ('a','d'):
            self.direction=(self.direction+(1 if k=='d' else -1))%8
            self.state=self.x,self.y,self.direction
            return ''
        if k==' ':
            for delta in (0,-1,1,-2,2,-3,3,4):
                d=(self.direction+delta)%8
                u,v=e.DIRECTIONS[d]
                if (self.x+u,self.y+v) in self.mobs:
                    self.direction=d
                    self.combat.target=(self.x+u,self.y+v)
                    return 'lnjbhyku'[d]
            self.log_en='No adjacent target'
            self.log='没有相邻目标'
            return ''
        if k in ('w','s','z','c'):
            k='lnjbhyku'[(self.direction+{'w':0,'s':4,'z':6,'c':2}[k])%8]
        if len(k)==1 and k in 'lnjbhyku':
            u,v=e.DIRECTIONS['lnjbhyku'.index(k)]
            if (self.x+u,self.y+v) in self.mobs:self.combat.target=(self.x+u,self.y+v)
        if k=='e':
            up=self.feature.startswith(('stone_stairs_up','exit_','escape_hatch_up'))
            return '<' if up else '>'
        if k in ('Q','q','S'):return 'S'
        return k

    def archive_save(self,name,mode=''):
        # Only an exact local filename shown by Crawl can be archived.
        saves=self.work/'saves'
        if self.state or self.save or saves.resolve()!=saves or not name:return False
        subdir={'sprint':'sprint','descent':'descent'}.get(mode.casefold())
        if subdir:
            saves=saves/subdir
            if saves.resolve()!=saves:return False
        path=next((p for p in saves.glob('*.cs') if p.stem==name),None)
        if path is None or not path.is_file() or path.resolve()!=path:return False
        trash=self.work/'deleted_saves'
        trash.mkdir(exist_ok=True)
        if trash.resolve()!=trash:return False
        folder=trash/(time.strftime('%Y%m%d-%H%M%S')+'-'+str(time.time_ns()))
        folder.mkdir()
        camera=self.work/('camera.json' if name.lower()=='wander' else 'camera_'+name+'.json')
        path.rename(folder/path.name)
        try:
            if not subdir and camera.is_file() and camera.resolve()==camera:camera.rename(folder/camera.name)
        except OSError:
            (folder/path.name).rename(path)
            raise
        return True

    def remember_camera(self):
        if self.world is None or not self.save.is_file() or self.pty.isalive():return
        rec=dict(audio=getattr(self,"audio_history",{}),branch=self.world.branch,xy=[self.x-1,self.y-1],direction=self.direction,coach=self.coach,
                 save=hashlib.sha256(self.save.read_bytes()).hexdigest())
        tmp=self.camera_file.with_suffix('.tmp')
        tmp.write_text(json.dumps(rec),encoding='utf8')
        tmp.replace(self.camera_file)

    def save_exit(self):
        if not self.pty.isalive():return
        self.pty.write('S')
        for _ in range(60):
            time.sleep(.025)
            if not self.pty.isalive():return
            with self.lock:tail=' '.join(self.screen.display)
            if 'Save game and exit?' in tail:
                self.pty.write('Y')
                self.reader.join(4)
                return

def profile(arg):
    if not arg or arg=='--estate':return 'estate',ROOT/'app'/'Encounter.cs','EmberVale'
    if arg=='--new':return 'characters',None,None
    src=Path(arg).resolve()
    if not src.is_file() or src.suffix.lower()!='.cs':raise ValueError('请拖入 DCSS 0.35 的 .cs 存档')
    return 'import_'+hashlib.sha256(src.read_bytes()).hexdigest()[:12],src,'EmberVale'
