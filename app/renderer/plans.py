"""Deterministic plans. Empty cells are navigation space, not spawn tables."""
from catalog import *
import random
import sys
sys.path.insert(0,str(ROOT.parent))
import Estate as e

START=(19,26,6)
world=None
def plan(i):
    p=PLACES[i]
    name=p.layout
    rng=random.Random(1713+i)
    Y,X=np.mgrid[:35,:39]
    x,y=X-19,Y-18
    a,b=abs(x),abs(y)
    r=np.hypot(x,y)
    angle=np.arctan2(y,x)
    q=i%3
    ring=abs(r-12)<1.8
    axes=(a<=1)|(b<=1)
    rng_phase=rng.random()*6
    wave=np.sin(.59*x+rng_phase)+np.cos(.69*y-rng_phase)
    space=(a<16)&(b<14)
    if name in ('grove','marsh','park','camp','ruins','coast'):
        space=r<15+2*wave
        if name in ('ruins','camp','park'):
            for u in (-10,10):
                for v in (-7,7):
                    xx,yy=abs(x-u),abs(y-v)
                    space&=~((((xx==4)&(yy<=3))|((yy==3)&(xx<4)))&(xx>0)&(yy>0))
    elif name in ('cave','pools','shards','rift'):
        space=(r<14+2*wave)&(wave>-.7+q*.12)
        if name=='rift':space|=abs(x-4*np.sin(.35*y))<4
        if name=='shards':space&=(a+b)%8!=0
        space|=axes|ring
    elif name in ('crypt','stacks','rail','canal','hall'):
        space&=(a<=4+q)|(a>=12)|(abs(y%5-2)<=1)
        if name in ('rail','canal'):space&=(a<5)|(b<2)|(abs(b-9)<2)|(a==12)
        if name=='hall':space|=(a<10)
    elif name in ('keep','pocket','vault','lab','town','grid'):
        spacing={'keep':10,'pocket':6,'vault':9,'lab':7,'town':8,'grid':5}[name]
        for u in range(-spacing,spacing+1,spacing):
            for v in range(-spacing,spacing+1,spacing):
                ww=spacing//2-1
                xx,yy=abs(x-u),abs(y-v)
                border=((xx==ww)&(yy<=ww))|((yy==ww)&(xx<=ww))
                space&=~(border&(xx!=0)&(yy!=0))
        if name=='pocket':space&=r<11
        if name=='lab':space|=(abs(x+y)<2)
    elif name in ('tier','ring','arena','island','crater'):
        radius=np.maximum(np.maximum(a,b),(a+b)*.72) if name in ('tier','arena') else r
        space=(radius<15)&(abs(radius-10)>1)
        space|=axes|(abs(a-b)<=1)
        if name=='tier':space&=(abs(radius-6)>.6)|axes
        if name=='island':space&=(r<9)|ring|axes
    elif name in ('star','cross'):
        space=(r<6+q)|axes|ring
        space|=abs(a-b)<(2 if name=='cross' else 4)
        if name=='cross':space|=(a<4)|(b<4)
    elif name=='coil':
        space=(np.cos(r*1.25+angle)>.01)|axes|(r<5)
    elif name=='maze':
        space=((a%4!=2)&(b%4!=2))|axes
        for u in range(1,38,4):
            for v in range(2,34,4):
                space[v:v+3,u:u+3]=True
                space[v+1,u-1:u+4]=True
                if rng.random()<.7:space[v-1:v+4,u+1]=True
    elif name=='honey':
        space=r<5
        for u in range(-3,4):
            for v in range(-2,3):
                space|=np.hypot(x-u*5,y-6*v-3*(u%2))<3.15
    else:raise ValueError(name)
    space|=(a<=4)&(y>=-1)&(y<=10)
    space|=(a<=1)&(y>=-13)&(y<=11)
    if name in ('stacks','hall','rail','canal','crypt','pocket','lab','vault','tier'):
        space[(a==4)&(y>=-3)&(y<11)&(y!=4)&(y!=9)]=False
        space[(a<=4)&(y==-3)&(x!=0)]=False
    if name in ('town','keep','camp'):
        for sign in (-1,1):
            space[(x==sign*4)&(y>=1)&(y<=7)&(y!=5)]=False
            space[(a>=4)&(a<8)&((y==1)|(y==7))]=False
    if name in ('hall','crypt','stacks','vault','rail','tier','keep'):
        space&=~((a==4)&((y+q)%4==0))
    # A side gallery branches from the central route. Its bays follow the
    # material family: broad open clearings outside, narrow rooms indoors.
    for sign in (-1,1):
        depth=rng.randint(8,15)
        center=rng.randint(-9,7)
        width=rng.randint(2,4)
        half=3 if p.wall=='sky' else rng.randint(1,3)
        space|=((sign*x>=0)&(sign*x<=depth)&(y==center))
        space|=(abs(x-sign*depth)<=half)&(abs(y-center)<=width)
        if p.wall!='sky':
            space[(y==center+1)&(x==sign*(depth-half))]=False
            space[(y==center-1)&(x==sign*(depth-half))]=False
    space[[0,-1],:]=False
    space[:,[0,-1]]=False
    # Seal isolated pockets, leaving a single explorable component.
    seen=set()
    stack=[START[:2]]
    while stack:
        u,v=stack.pop()
        if (u,v) in seen or not space[v,u]:continue
        seen.add((u,v))
        stack.extend(((u-1,v),(u+1,v),(u,v-1),(u,v+1)))
    grid=np.full(space.shape,'#')
    for u,v in seen:grid[v,u]='.'
    if name not in ('coast','grove','marsh','crater','park','island','rift','ruins','shards','pools'):
        for u,v in sorted(seen):
            if (u==19 and v==12) or (abs(u-19)>5 and rng.random()<.16):
                if (grid[v,u-1]==grid[v,u+1]=='#' and grid[v-1,u]==grid[v+1,u]=='.') or (
                    grid[v-1,u]==grid[v+1,u]=='#' and grid[v,u-1]==grid[v,u+1]=='.'):
                    grid[v,u]='+'
    props={}
    def put(u,v,k,scale):
        if grid[v,u]=='.' and (u,v)!=START[:2]:props[u,v]=(k,scale)
    if name in ('town','camp','stacks','hall','crypt'):
        for v in (9,14,18,22):
            for sign in (-1,1):put(19+sign*3,v,p.main if v%3 else p.side,1.02)
    if name in ('grove','park','marsh','coast','ruins','camp','shards','pools'):
        for u,v in sorted(seen):
            if abs(u-19)>3 and rng.random()<.056:put(u,v,rng.choice([p.side,p.main]),rng.uniform(.6,1.2))
    if name in ('arena','ring','star','crater','tier','island'):
        for t in np.arange(0,6.28,np.pi/6):
            put(round(19+7*np.cos(t)),round(18+7*np.sin(t)),p.side,.95)
    for sign in (-1,1):
        near=23 if name in ('hall','rail','crypt','arena','star','vault','tier') else 21+rng.randrange(3)
        put(19+sign*2,near,p.side,.89 if p.side not in ('tree','palm','beam','pillar','cypress') else 1.2)
        put(19+sign*3,16,p.side,1)
    if name in ('coast','grove','marsh','shards','pools','ruins','cave'):
        put(18,20,p.main,1.65)
        put(21,19,p.main,.94)
    elif name in ('stacks','town','camp','hall'):
        put(17,22,p.main,1.12)
        put(21,21,p.main,1.2)
        put(19,17,p.side,1.6)
    else:
        put(19,21+int(name in ('rail','canal','pocket')),p.main,1.42)
    if p.name=='精灵大厅':
        # Keep the entrance sightline to the spire clear.
        props.pop((START[0],START[1]-1),None)
    return grid,props

def visit(i):
    global world
    world=None
    install(i,*plan(i))
    return START

def install(i,grid,objects):
    global place,props,tiles,base,accent
    place=PLACES[i]
    tiles,props=grid,objects
    base,accent=PALETTES[place.palette]
    e.LEVEL=[''.join(row) for row in tiles]
    e.SOLID=tiles=='#'
    e.CLOSED=tiles=='+'
    e.DOORS=[(int(x),int(y)) for y,x in zip(*np.where(e.CLOSED|(tiles=="'")))]
    e.HORIZONTAL=np.zeros_like(e.CLOSED)
    for u,v in e.DOORS:e.HORIZONTAL[v,u]=e.SOLID[v,u-1] or tiles[v,u-1] in "+'"
    e.SEEN=set()
    s=e.SOLID
    e.CUT=np.zeros((s.shape[0]+1,s.shape[1]+1),bool)
    e.CUT[1:-1,1:-1]=(s[:-1,:-1]==s[1:,1:])&(s[1:,:-1]==s[:-1,1:])&(s[:-1,:-1]!=s[1:,:-1])
