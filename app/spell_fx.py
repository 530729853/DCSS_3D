"""Presentation only. No engine commands, random gameplay state or sleeps."""
import math,re
from math import sin,cos,pi,hypot
import numpy as np
from combat_fx import ease,outgoing

# Priority matters for spells such as Summon Ice Beast and Ignite Poison.
RULES=[
 ('summon',r'summon|^call (?!down|tide)|canine|menagerie|gateway|forge |servitor|crocodile|brothers in arms|awaken|sporangium|clockwork|construct|paragon|battlesphere|dragon.s call|shadow creatures|swarm|simulacrum|vanguard|servant|tentacles|snakes|sphinx sisters|infestation|legion|martyr|forceful invitation|hoarfrost cannonade'),
 ('death',r'dead|ghost|death|drain|soul|blood|haunt|vampir|grave|necrom|shadow|agony|agonising|pain|torment|spectral|borgnjor|siphon|funeral|doom|flay|fugue|sorrow|sacrifice|mourning|offering|fallen'),
 ('lightning',r'lightning|thunder|electric|arcjolt|shock|volt|galvanic|capacitive|static discharge|plasma|electro'),
 ('frost',r'ice|cold|frost|freez|frozen|icicle|glaci|hail|chill|sleet|serac|polar|rime'),
 ('fire',r'fire|flam|igni|magma|lava|py[r]|scorch|blaze|combust|torch|searing|eruption|damnation|starburst|detonation|volatile|bomblet'),
 ('venom',r'poison|venom|toxic|mephitic|noxious|acid|corros|caustic|mercury|miasma|sting|putrefaction|virulence|sludge|alembic|sporulate|vapour|ink cloud|irradiate|fusillade'),
 ('earth',r'stone|earth|sand|shatter|bombard|iron|dig$|crystal|deconstruction|boulder|petrif|seismic|liquefaction|metal|mud|piledriver|upheaval|landbreaker|vitrif|roots|brambles|sawblades|roll$'),
 ('warp',r'blink|teleport|warp|dispers|disjunction|golubria|passwall|portal|phase|apportation|beckoning|banish|recall|manifold|gavotte|dimension|planar|plane rend|paradox|sojourning|entropic'),
 ('bless',r'haste|heal|might|swiftness|armour|regenerat|invisib|prayer|berserk|deflect|bolster|injury|battlecry|fleetfoot|tempering|divine|stoke|trog|bestow|woodweal|warning cry'),
 ('wind',r'airstrike|wind|gust|gale|sirocco|tide|primal wave|water|steam'),
 ('hex',r'hex|jinx|confus|sleep|slow|fear|enfeeble|vex|hibernation|paraly|charm|polymorph|binding|silence|discord|mesmer|malmut|ill omen|anguish|gaze|sap |diminish|dream|unravelling|willpower|dance|song|ensnare|mirror|corrupt|porkalator|mark|torpor|weakening|antimagic|nullifying|dominate|blind|mindburst|sign of ruin|ostracise|abjuration')]
RULES=[(k,re.compile(s,re.I)) for k,s in RULES]
def family(name):
    return next((k for k,r in RULES if r.search(name)),'arcane')

COLORS=dict(arcane=('459aff','d6fbff'),fire=('ff4920','ffdb57'),frost=('30b9ff','ddffff'),
 lightning=('9762ff','b5efff'),venom=('65bd39','dfff65'),earth=('b86b36','ffda91'),
 death=('7435bf','f8abff'),summon=('af6cff','ffd66e'),warp=('16bab7','93ffff'),
 bless=('f5a530','fff4a9'),hex=('cf359d','ffd0ed'),wind=('61b9bb','d7ffed'))
PAL={k:tuple(np.array(list(bytes.fromhex(s)),float) for s in pair) for k,pair in COLORS.items()}
HAND=(
"          __",
"     _   /::|   _",
"    /:|  |::|  /:|",
" _  |:|  |::| /:/",
"|:| |::| |::|/:/",
" \\:\\|::|_|::/:/    __",
"  \\::::::::::|   /::/",
"   |::..:::::|__/::/",
"   |:::.::::::::::/",
"    \\:::::::::::/",
"     |::::::::/",
"    [==<>====]",
"   /##%####%/",
"  /##%####%/")
LOW=re.compile(r"(?:not enough|don.t have enough|insufficient|too little) (?:magic|mana|mp)|lack the magic",re.I)

class SpellFX:
    def __init__(self):
        self.pending=False
        self.start=-100.
        self.speed=1.
        self.result=''
        self.last=-100.
        self.target=None
        self.name=''
    def begin(self,game):
        self.pending=True
        self.start=-100.
        self.name=''
        self.target=None
        self.old=dict(game.actors)
        self.origin=game.state[:2]
        self.notice=''
    def select(self,rows,key):
        if not self.pending or not rows[0].strip().startswith('Your spells (cast)'):return
        for line in rows:
            m=re.match(r'\s*([a-zA-Z])\s+[-+*]\s+(.+?)(?:\s{2,}|$)',line)
            if m and m[1]==key:
                self.name=m[2].strip()
                self.target=None
                return
    def aim(self,info,dx,dy):
        if not self.pending:return
        if info.startswith('Aiming: '):self.name=info[8:].split(' (')[0].strip()
        if abs(dx)<=8 and abs(dy)<=8:self.target=(self.origin[0]+dx,self.origin[1]+dy)
    def finish(self,now,advanced,msg,actors):
        if not self.pending:return
        self.pending=False
        msg=self.notice+' '+msg
        if not advanced:
            if not LOW.search(msg):return
            self.result='low'
        elif not self.name:return
        elif re.search(r'You miscast|You fail to cast|Your spell fizzles',msg,re.I):self.result='fail'
        else:self.result={'RESIST':'resist','IMMUNE':'resist','BLOCK':'resist','MISS':'miss'}.get(outgoing(msg),'cast')
        self.kind=family(self.name)
        self.speed=1.45 if now-self.last<1.45 else 1.
        self.last=self.start=now
        self.spawn=set(actors)-set(self.old) if self.kind=='summon' and self.result=='cast' else set()
        if self.spawn and not self.target:self.target=min(self.spawn,key=lambda p:(math.dist(p,self.origin),p))
        self.dist=math.dist(self.target,self.origin) if self.target else 3.
        self.impact=.51+min(.22,self.dist*.037)
        self.end=.52 if self.result=='low' else .81 if self.result=='fail' else self.impact+.46
        return now+self.impact/self.speed if self.result in ('cast','resist','miss') else None
    def age(self,t):return (t-self.start)*self.speed
    def moving(self,t):return 0<=self.age(t)<getattr(self,'end',0)
    def flash(self,t):return self.result=='low' and self.moving(t) and int(self.age(t)*10)%2==0
    def pose(self,state,t):
        if not self.moving(t) or not self.target or self.result=='low' or self.origin!=state[:2]:return state
        x,y,d=state
        dx,dy=self.target[0]-x,self.target[1]-y
        if not (dx or dy):return state
        delta=(math.atan2(dy,dx)*4/pi-d+4)%8-4
        return (x,y,d+delta*ease((self.end-self.age(t))/.2))
    def actors(self,live,t):
        if self.moving(t) and self.result=='cast' and self.age(t)<self.impact:
            if self.spawn:return {p:v for p,v in live.actors.items() if p not in self.spawn}
            if self.target in self.old and self.target not in live.actors and self.old[self.target] not in live.actors.values():
                return {**live.actors,self.target:self.old[self.target]}
        return live.actors
    def lift(self,t):
        if self.result=='low' or not self.moving(t):return 0.
        a=self.age(t)
        return ease(a/.18)*ease((self.end-a)/.24)

    def draw(self,c,r,t,anchors):
        up=self.lift(t)
        if not up:return
        a=self.age(t)
        h,w=c.shape
        k=self.kind
        base,light=PAL[k]
        scale=h/42
        push=ease((a-.38)/.15) if self.result!='fail' else 0
        x=w*(.18+.115*push)
        y=h*(1.27-up*(.54+.085*push))
        tx,ty=anchors.get(self.target,(w*.5,h*.36))
        ty=min(h*.62,ty+.09*h)
        if self.result=='miss':tx+=.17*w
        q=(a-self.impact)/.32
        fade=1-ease((q-.45)/.7)
        def dot(i,j,ch,col):
            i,j=round(i),round(j)
            if 0<=i<w and 0<=j<h:
                c[j,i]=ord(ch)
                r[j,i]=col
        def halo(i,j,size,col):
            radius=max(1.,size)
            l,b=max(0,int(i-radius*2)),max(0,int(j-radius))
            v,z=min(w,int(i+radius*2)+1),min(h,int(j+radius)+1)
            if v<=l or z<=b:return
            yy,xx=np.ogrid[b:z,l:v]
            g=np.maximum(0,1-((xx-i)**2*.25+(yy-j)**2)/radius**2)**2
            r[b:z,l:v]+=g[:,:,None]*col
        def ring(i,j,rx,ry,phase,col,pattern):
            for n in range(48):
                b=phase+n*pi/24
                dot(i+rx*cos(b),j+ry*sin(b),pattern[n%len(pattern)],col)
        # Articulated fingers fan out around the cuff as the palm turns forward.
        s=max(.78,scale*1.1)
        for j in range(max(0,round(y-7*s)),h):
            row=min(13,round((j-y)/s)+7)
            if row<0:continue
            width=s*(1-.34*(1-ease(a/.32))*max(0,6-row)/6)
            left=x-10*width-max(0,j-y-6*s)*.78
            for n in range(round(21*width)):
                ch=HAND[row][int(n/width):int(n/width)+1]
                if not ch or ch==' ':continue
                col=(104,69,51) if ch in ':.' else (58,93,128) if ch in '#%' else (255,197,107) if row==11 else (251,183,125)
                dot(left+n,j,ch,col)
        charge=ease((a-.1)/.31)
        if a<.52 or self.result=='fail':
            loss=ease((a-.39)/.31) if self.result=='fail' else push
            halo(x,y,scale*9,base*.88*charge*(1-loss))
            for n in range(39):
                angle=n*2.4+a*5
                rad=scale*(2+((n*.618-a*2)%1)*(15-13*charge)+loss*11)
                dot(x+2*rad*cos(angle),y+rad*sin(angle)+loss*loss*8,'...+*'[n%5],
                    (base if n%3 else light)*up*(1-loss*.7))
            ring(x,y,scale*6*charge,scale*2.8*charge,a*8,light*(1-loss),'+...*...')
            dot(x,y,'@',light*1.4*(1-loss))
        if a<.42 or self.result=='fail' or fade<=0:return
        p=ease((a-.42)/(self.impact-.42))
        x0,y0=.288*w,.65*h
        if self.result=='resist' and q>=0:
            ring(tx,ty,13*scale,8*scale,a*2,light*fade,'<>|:')
            ring(tx,ty,16*scale,9*scale,-a*2,base*fade,'+....')
            halo(tx,ty,10*scale,light*.45*fade)
            return
        if k in ('summon','warp','bless','wind','hex'):
            if k=='summon':
                ty=min(.87*h,h*.425+.32*min(.495*w,1.69*h)/max(1,self.dist))
                for n in range(3):
                    ring(tx,ty,scale*(19-n*4)*p,scale*(4.8-n)*p,(-1)**n*a*3,
                         (base if n==1 else light)*fade,'<>----+----*')
            if k=='warp':
                for n in range(5):
                    rad=scale*(5+((a*55+n*6)%30))*p
                    ring(tx,ty,rad*1.6,rad,a*6+n,light*fade*(1-n*.15),'~:...+')
            if k=='hex':
                for n in (-1,1):
                    for j in range(-16,17):
                        dot(tx+j*scale*p,ty+n*scale*5*(1-(j/16)**2)*p,'*' if j%4==0 else '-',base*fade)
                ring(tx,ty,4*scale*p,4*scale*p,a*3,light*fade,'*+')
            for n in range(62):
                u=(a*1.8+n*.618)%1
                i=tx+scale*(17 if k=='summon' else 27)*sin(n*37+a*3)
                j=ty-scale*17*u
                if k=='bless':i=w*((n*.382)%1);j=h*(1-u)
                if k=='wind':i=tx+scale*(10+25*u)*sin(u*14+a*15+n%2*pi);j=h*(.74-.6*u)
                dot(i,j,'..+*' [n%4] if k!='wind' else '~',(base if n%3 else light)*fade*p)
            halo(tx,ty,scale*14,base*.56*p*fade)
            return
        def bolt(x1,y1,x2,y2,seed):
            steps=max(8,int(hypot(x2-x1,y2-y1)*1.5))
            for n in range(steps+1):
                u=n/steps
                j=y1+(y2-y1)*u+scale*sin(pi*u)*(2.8*sin(23*u+seed)+sin(56*u+seed))
                i=x1+(x2-x1)*u
                dot(i,j+1,'~',base*fade)
                dot(i,j,'#' if n%4==0 else '*',light*fade)
        if k=='lightning':
            seed=int(a*25)
            bolt(x0,y0,x0+(tx-x0)*p,y0+(ty-y0)*p,seed)
            if p>.8:
                ends=[v for pos,v in anchors.items() if pos!=self.target] if self.name=='Chain Lightning' else []
                for i,j in ends[:3] or [(tx+scale*n,ty+scale*9*sin(n+seed)) for n in (-17,11,23)]:
                    bolt(tx,ty,i,j,seed+1)
        elif q<.18:
            for n in reversed(range(24)):
                u=max(0,p-n*.022)
                i=x0+(tx-x0)*u
                j=y0+(ty-y0)*u-scale*(7 if k=='earth' else 3)*sin(u*pi)
                if k=='death':j+=scale*2*sin(u*14+a*20)
                dot(i,j,'*' if n<7 else '+.'[n%2],light*(1-n/30))
                for sign in (-1,1):dot(i,j+sign*scale*(1+n*.07)*sin(n+a*22),'.',base)
            size=scale*(4.4 if k=='fire' else 3 if k in ('earth','venom') else 1.7)
            halo(i,j,size*2.2,base)
            ring(i,j,size*1.7,size,a*9,base,{'fire':'#@*','earth':'#%','frost':'<>','venom':'o:','death':'~.'}.get(k,'+*'))
            dot(i,j,'@',light*1.4)
        if q<0 or self.result=='miss':return
        radius=scale*(1+ease(min(1,q*1.7))*(21 if k=='fire' else 15))
        halo(tx,ty,radius*.89,base*.69*fade)
        for n in range(88):
            b=n*2.4
            rad=radius*(.21+.79*((n*.618)%1))
            if k=='frost':b=round(b*3/pi)*pi/3
            i,j=tx+1.65*rad*cos(b),ty+rad*sin(b)
            if k=='earth':j+=scale*10*q*q
            if k in ('venom','fire'):j-=q*scale*7;i+=3*sin(n+9*a)
            if k=='death':i+=(x0-tx)*q*.6;j+=(y0-ty)*q*.6
            glyphs={'earth':'%#.:','fire':'*#^+.','frost':'*+<>','death':'~o.:','venom':'o:~.'}.get(k,'*+..')
            dot(i,j,glyphs[n%len(glyphs)],(base if n%3 else light)*fade)
