"""Transient first-person combat feedback. All times are monotonic seconds."""
import re
from functools import lru_cache
import numpy as np

# The wizard interpreter exposes exact HP. Query only cells already reported
# as visible by the normal scene callback. No monster or player state is set.
VITALS='function vz3(s) local r="ZVIT" for p in s:gmatch("....") do local a,b=tonumber(p:sub(1,2)),tonumber(p:sub(3,4)) local m=dgn.mons_at(a,b) r=r..(m and m.hp or 0).."," end crawl.mpr(r.."END") end'

def sample(game,rows,marker):
    result={}
    cells=list(game.mobs)
    for start in range(0,len(cells),12):
        group=cells[start:start+12]
        arg=''.join(f'{x-1:02d}{y-1:02d}' for x,y in group)
        screen=game.wait(lambda r:next((s.strip() for s in reversed(r[21:]) if s.strip()),'')=='>',
                         key='&\x14vz3("'+arg+'")\r')
        rows=game.wait(marker,key='\x1b')
        body=' '.join(screen[21:]).rpartition('> vz3("'+arg+'")')[2]
        match=re.search(r'ZVIT([\d,]+)END',body)
        if match:
            values=[int(n) for n in match[1].split(',') if n]
            if len(values)==len(group):
                for pos,hp in zip(group,values):
                    if hp>0:result[pos]=(game.actors[pos],hp)
    return rows,result

def ease(v):
    v=min(1.,max(0.,v))
    return v*v*(3-2*v)

DIGITS={'0':'75557','1':'26227','2':'71747','3':'71717','4':'55711',
        '5':'74717','6':'74757','7':'71122','8':'75757','9':'75717','-':'00700'}

LETTERS={
    'A':(14,17,31,17,17),'B':(30,17,30,17,30),'C':(15,16,16,16,15),
    'D':(30,17,17,17,30),'E':(31,16,30,16,31),'F':(31,16,30,16,16),
    'G':(15,16,23,17,14),'I':(7,2,2,2,7),'K':(17,18,28,18,17),
    'L':(16,16,16,16,31),'M':(17,27,21,17,17),'N':(17,25,21,19,17),
    'O':(14,17,17,17,14),'P':(30,17,30,16,16),'R':(30,17,30,18,17),
    'S':(15,16,14,1,30),'T':(31,4,4,4,4),'U':(17,17,17,17,14),
    ' ':(0,0,0,0,0)}
COLORS={'MISS':(225,233,246),'FAIL':(255,103,42),'NO MP':(110,205,255),
        'RESIST':(203,125,255),'BLOCK':(205,222,255),'IMMUNE':(179,162,205),
        '0':(184,186,193),'DODGE':(70,255,190),'hurt':(255,63,58)}

@lru_cache(maxsize=128)
def stencil(text,unit):
    rows=[[] for _ in range(5)]
    for letter in text:
        bits=LETTERS[letter] if letter in LETTERS else DIGITS[letter]
        size=3 if letter in DIGITS or letter in 'I ' else 5
        for row,b in zip(rows,bits):
            row.extend(bool(int(b)&(1<<i)) for i in reversed(range(size)))
            row.append(False)
    ink=np.repeat(np.array(rows)[:,:-1],unit,axis=1)
    mask=np.pad(ink,1)
    outline=np.zeros_like(mask)
    for j in range(3):
        for i in range(3):outline[j:j+5,i:i+ink.shape[1]]|=ink
    return mask,outline & ~mask

def floating(chars,rgb,occupied,text,cx,cy,age,style):
    h,w=chars.shape
    ink,border=stencil(text,2 if w>=156 else 1)
    width=ink.shape[1]
    rise=1-(1-age)**2
    cy-=h*(.08 if text in ('0','IMMUNE','NO MP') else .16)*rise
    if text=='MISS':cx+=w*.09*rise*(-1 if cx>w*.63 else 1)
    elif text=='DODGE':cx+=w*.13*ease(age*2)
    elif text in ('FAIL','BLOCK') and age<.32:cx+=round(2*np.sin(age*65))
    else:cx+=age*3
    opacity=1-ease((age-.62)/.38)
    if text=='NO MP':opacity*=.35+.65*np.cos(age*2*np.pi)**2
    # Reserve each complete box, including its outline. Keep the reticle clear.
    x=max(1,min(w-width-1,round(cx-width/2)))
    y=max(1,min(h-8,round(cy)))
    candidates=[(x,y)]
    for offset in (8,-8,16,-16):
        candidates.append((x,y+offset))
    for l,_,r,_ in occupied:
        candidates.extend(((l-width-1,y),(r+1,y)))
    for i,j in candidates:
        if i<1 or i+width>=w or j<1 or j+7>=h:continue
        if all(i+width<=l or i>=r or j+7<=top or j>=bot for l,top,r,bot in occupied):
            occupied.append((i,j,i+width,j+7))
            break
    else:return
    cell=np.s_[j:j+7,i:i+width]
    layer=rgb[cell]
    layer[border]=layer[border]*(1-opacity)+np.array((7,6,14))*opacity
    row=np.nonzero(ink)[0][:,None]-1
    if style=='hit':color=np.array((255,231,115))-row*np.array((0,29,16))
    else:color=np.minimum(255,np.array(COLORS[style])+(4-row)*9)
    layer[ink]=layer[ink]*(1-opacity)+color*opacity
    chars[cell][ink]=ord('#' if opacity>.6 else '+' if opacity>.3 else '.')

def outgoing(message):
    """Use explicit outcomes only. An unchanged HP sample alone is ambiguous."""
    if re.search(r'\b(?:is|are) (?:completely )?immune\b',message,re.I):return 'IMMUNE'
    if re.search(r'\b(?:resists|is unaffected|are unaffected|shrugs off)\b',message,re.I):return 'RESIST'
    if re.search(r'\bblocks (?:your |the (?:attack|missile|bolt|stone|arrow|shot))|\byour (?:attack|shot|bolt|missile) is blocked',message,re.I):return 'BLOCK'
    if re.search(r'\bYou (?:\w+ ){0,2}miss\b|\bmisses (?!you\b)|\b(?:dodges|evades)\b',message,re.I):return 'MISS'
    if re.search(r'\bYou [^.!?]*\bdo no damage\b|\b(?:hits|strikes) (?!you\b)[^.!?]*\bdoes no damage\b',message,re.I):return '0'

class Combat:
    def __init__(self):
        self.target=None
        self.vitals={}
        self.heads={}
        self.swing=self.hurt=-100.
        self.hits=[]
        self.labels=[]

    def resolve(self,now,values,loss,advanced,message,impact=None,spell_target=None,spell=None):
        old=self.vitals
        self.vitals=values
        target,self.target=self.target,None
        self.labels=[item for item in self.labels if now-item[2]<.85][-16:]
        def show(text,pos,when):
            self.labels.append((text,pos,when))
        if loss>0:
            self.hurt=now
            show('-'+str(loss),'player',now)
        if spell and spell.start==now:
            if spell.result=='low':show('NO MP','mana',now)
            if spell.result=='fail':show('FAIL','palm',now+.37/spell.speed)
        if not advanced:return
        if target:self.swing=now
        if re.search(r'\bmisses you\b|\bYou (?:dodge|evade)\b',message,re.I):show('DODGE','player',now)
        if re.search(r'\bYou (?:\w+ )?block\b|\byour shield blocks\b',message,re.I):show('BLOCK','player',now)
        if target or impact:
            result=outgoing(message)
            if result:show(result,spell_target if impact else target,impact or now+.14)
        for pos,(kind,hp) in old.items():
            current=values.get(pos)
            if current and current[0]==kind:
                damage=hp-current[1]
            elif (pos==target or (impact and pos==spell_target)) and re.search(r'\bYou (?:kill|destroy|blow up) ',message):
                damage=hp
            else:continue
            if damage>0:
                self.hits.append((pos,damage,impact or now+(.14 if target else .04),not current))
        self.hits=[hit for hit in self.hits if now-hit[2]<.85][-20:]

    def moving(self,t):
        return (t-self.swing<.44 or t-self.hurt<.38 or any(t-start<.85 for _,_,start,_ in self.hits)
                or any(t-start<.85 for _,_,start in self.labels))

    def thrust(self,t):
        age=t-self.swing
        if not 0<=age<.44:return 0.
        if age<.075:return -.14*ease(age/.075)
        if age<.18:return -.14+1.14*ease((age-.075)/.105)
        return 1-ease((age-.18)/.26)

    def flash(self,pos,t):
        return max((1-ease((t-start)/.21) for p,_,start,dead in self.hits
                    if p==pos and not dead and 0<=t-start<.21),default=0.)

    def bar_boxes(self,w,h):
        taken=[(w//2-2,w//2+3,round(.425*h))]
        for pos,(cx,cy) in self.heads.items():
            if pos not in self.vitals:continue
            size=11+max(3,len(str(self.vitals[pos][1])))
            x=min(w-size-1,max(1,cx-size//2))
            base=max(0,cy-2)
            for y in (base,base-1,base-2,base+1,base-3,base-4):
                if 0<=y<h and all(y!=row or x+size<a or x>b for a,b,row in taken):
                    taken.append((x,x+size,y))
                    yield pos,x,y,size
                    break

    def overlay(self,chars,rgb,t,state,f,depth,anchors):
        h,w=chars.shape
        x,y,d=state
        angle=d*np.pi/4
        fx,fy=np.cos(angle),np.sin(angle)
        occupied=[(w//2-3,round(.425*h)-1,w//2+4,round(.425*h)+2)]
        occupied.extend((x,y,x+size,y+1) for _,x,y,size in self.bar_boxes(w,h))
        for pos,damage,start,dead in reversed(self.hits):
            age=(t-start)/.85
            if not 0<=age<1:continue
            if pos in anchors and not dead:
                cx,cy=anchors[pos]
            elif dead:
                dx,dy=pos[0]-x,pos[1]-y
                dist=dx*fx+dy*fy
                if dist<.4:continue
                cx=round(w*.5+(dy*fx-dx*fy)*f/dist)
                if not 0<=cx<w or depth[round(.42*h),cx]<dist-.1:continue
                cy=h*.38
            else:continue
            cy=max(h*.29,cy)
            cx+=min(w*.085,16) * (-1 if cx>w*.7 else 1)
            floating(chars,rgb,occupied,'-'+str(damage),cx,cy,age,'hit')
        pitch=min(54,(w-min(37,w-53)-4)//2)
        for text,pos,start in reversed(self.labels):
            age=(t-start)/.85
            if not 0<=age<1:continue
            if pos=='palm':cx,cy=w*.18,h*.52-4
            elif pos in ('player','mana'):
                cx,cy=pitch*(1.5 if pos=='mana' else .5),h-8
            else:
                cx,cy=anchors.get(pos,(w*.5,h*.38))
                cy=min(round(.425*h)-8,max(h*.19,cy-8))
            floating(chars,rgb,occupied,text,cx,cy,age,'hurt' if text.startswith('-') else text)
        age=t-self.hurt
        if 0<=age<.38:
            alpha=(1-ease(age/.38))*.88
            for i,weight in enumerate((1.,.44,.16)):
                for strip in (np.s_[i,2*i:w-2*i],np.s_[h-1-i,2*i:w-2*i],
                              np.s_[i+1:h-1-i,2*i:2*i+2],np.s_[i+1:h-1-i,w-2*i-2:w-2*i]):
                    blend=alpha*weight
                    rgb[strip]=rgb[strip]*(1-blend)+np.array([255,35,24])*blend
                    if not i and alpha>.08:chars[strip]=ord('#' if alpha>.52 else ':' if alpha>.25 else '.')
