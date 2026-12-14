"""Shared first-person rendering and camera functions."""
import os,sys,time,math
import numpy as np
from monsters import CREATURES, DISTANT
from math import sin,cos,pi
BASE=(2,3,12)
LEVEL="""___________________________________###________________________________
___________________________________#.#______________________###_______
___________________________________#.############___________#.######__
___________________________________#............#___________#......#__
___________________________________#.##########.#___________#.####.#__
___________________________________#.#________#.#___________#.#..#.#__
___________________________________#.##########.#___________#.#..#.#__
________###########________________#.#........#.#___________#.#..#.#__
________#.........#________________#.#.######>#.#___________#.#..#.#__
________#.........##################:#.######.#.#######_____#.#..#.#__
________#......>......................................#___###.#....#__
________#.................$..........###..###.#.......#___#.......##__
________#.........#...##.##########......$....#.......#___#.#.#.###___
________#..!......##.....########.#.##....#.#.........#####.#.#.#_____
________#.........##..##..........#.##....+.....##..........#.#.#_____
________#.........##..###.#######$#.##....#.##..##..#########.#.#_____
________#.........................#.##....#.##..##..###.......#.#_____
________#######+#.#########..........+...............>#.#######.#_____
______________#.#..............####.##....#.###..:....#.........#_____
______________#.#...##########.####.##....#.#_#.##....###########_____
______________#.#.........####.$..#.##....#.###.##..[.#_______________
______________#.##...........#....#.##........#.##..#.#_______________
______________#.##..$...).##.#....#+##....#####.##..#.##______________
________#######.##........##.#.......#....#_###........#______________
________#.................##.#.......#.!..###...#####..#______________
________#.#####....#########.#.........................#______________
________#.#___##.........#_#.##........................###############
________#.#____#.#######.###.########.....7.....7....................#
________#.#____#.#...........########..................#############.#
________#.######.#.#####............#.....7.....7......#___________#.#
________#........#.##...###########.#..................#___________#.#
________#######..#......+....#____#.#.....7.....7......#___________#.#
______________#..####...####.#____#.#..................##__________#.#
__________#####..#__#...#__#.#____#.#.....7.....7.......##_________#.#
__________#......#__#...#__#.#____#.#....................#_________#.#
###########.####.####...####.#____#.#......#+++#........>###########.#
#...........#__#...........#.#____#.#....###...###....#..............#
##.#######..##############.#.######.#....#.......#....#.##############
_#.#..............................#.#....#.......#....#.#_____________
_#.#.#####..##############.#.#......#....#.......#....#.#_____________
_#.#........#__________#.....#.##.###....#.......#....#.#_____________
_#.#######.#############.#.#....#.#_#....#...@...#....#.#_____________
##.#######.............#.#.#.#..#.#_#..###.......###..#+#####_________
#..........#.#########.#.#.#.#..#.#_#..#...........#........#_________
##########.#?#_______#.#.#.#.#..#.#_#..#.8.......8.#........#_________
_#.........#.#########.#.#.#.#..#.#_#..#...#####...#........#_________
_#.#########...............#.#..#.#_#..#####...#####........#_________
_#.#_______#.#########.#.....#.?#.#_#.......................#_________
_#.#_______#.#.........#######$.#.#_#.................#+#####_________
_#.#_______#.#.######..#_____#..#.#_#........-........#.#_____________
_#.#_______#.#.........#######..#.#_#.......-.-.......#.#_____________
_#.#_______#.#....:.....$.........#_#.................#.#_____________
_#.#_______#.#.######.#################################.#_____________
_#.#_______#..................................#_______#.#_____________
_#.###########......#.#######################.#_______#.#_____________
_#...........######.#.#_____________________#.#_______#.#_____________
_##########...........#__________________####.##______#.#_____________
__________#########.###__________________#.....#______#.#_____________
__________________#.#____________________#.#####______#.#_____________
__________________#.#____________________#.#__________#.#_____________
__________________#.#____________________#.############.#_____________
__________________#.#____________________#..............#_____________
__________________#.#####________________################_____________
__________________#.....#_____________________________________________
__________________#.#####_____________________________________________
__________________###_________________________________________________""".splitlines()

MANOR=LEVEL
MANOR_VIEWS=[(45,41,6),(45,34,6),(21,10,4),(45,39,2),(45,47,2),(22,20,2),(39,32,6)]
DIRECTIONS=((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1))
COLORS={'>':(72,243,255),'@':(154,222,255),'$':(255,193,56),'?':(247,213,143),':':(212,145,255),'[':(119,186,255),'|':(241,149,255),'^':(249,72,66)}
COLORS.update({'7':(76,195,125),'8':(163,178,200),'+':(234,151,60),'-':(98,213,255),'!':(239,70,104),')':(182,205,220)})
# Original scenery for objects in the generated arrival hall.
ART={
'7':['     ^     ','    %*%    ','   **%**   ','  %**@*%%  ',' **%*#***% ','   *%**%   ','  %@**%*%  ',' %***#%**% ','**%***%**@*','    |#|    ','    |#|    ','   /###\\   '],
'8':['    /+\\    ','   /###\\   ','   [*:*]   ','  _|###|_  ',' /##%#%##\\ ',' |#/|+|\\#| ',' |#|$$$|#| ','  V|###|V  ','  /##|##\\  ','  ##/ \\##  ',' [=======] ','/#########\\'],
'-':['     *     ','   .^^^.   ','  /  |  \\  ',' :   |   : ','*===@@@===*',' \\#######/ ','   |###|   ','  /=====\\  ']}
LIVE=None
NAMES={'@':'上行出口','>':'下行楼梯','!':'药水','$':'金币','?':'卷轴',':':'书籍',
       ')':'武器','[':'护甲','|':'法杖','^':'陷阱','/':'魔杖','=':'戒指',
       '"':'护符','(':'投掷物','%':'遗骸','}':'杂物'}
COLORS.update({'@':(255,197,67),'<':(255,197,67),'>':(62,236,255),
               '!':(255,74,125),')':(117,255,196),'[':(130,179,255),
               '?':(255,235,165),':':(214,129,255),'$':(255,199,48)})
LOOT_ART={
    '!':['  ===  ','  | |  ',' /~~~\\ ','|@@@@@|',' \\___/ '],
    '$':['    ___ ',' __($$$)','($$$)===','========'],
    '?':[' .---o',' | ? |',' | ~ |','o----o'],
    ':':[' __ __ ','|::|::|','|__|__|'],
    ')':['     /|','    /#/', '   /#/ ','--/#/  ',' /+--  ','o/     '],
    '[':[' /---\\ ','|  +  |',' \\   / ','  \\_/  '],
    '|':[' <*> ','  |  ','  |  ','  |  '],
    '^':['  /\\  ',' /!!\\ ','/____\\ '],
}
LOOT_MID={
    '!':['  =  ',' / \\ ','(@@@)',' \\_/ '],
    '$':['  __ ','($$$)','====='],
    '?':['.---o','| ? |','o---o'],
    ':':['__ __','|:|:|','|_|_|'],
    ')':['   /|','  // ','-+/  ','/    '],
    '[':['/---\\','| + |',' \\_/ '],
    '|':[' * ',' | ',' | '],
    '^':[' /\\ ','/!!\\','----'],
}
LOOT_SMALL={'!':[' = ','(@)',' V '],'$':[' __','($)','==='],
            ')':['  /',' / ','+/ '],'[':['/-\\','|+|',' V '],
            '?':['.-o','|?|','o-\''],':':['_:_','|:|','---']}

def loot_icon(kind,k):
    # k is the projected width of one tile in terminal columns.
    if k<9:return [kind]
    if k<13:return [' i ','(@)'] if kind=='!' else [' '+kind+' ','---']
    if k<20:return LOOT_SMALL.get(kind,[' '+kind+' ','---'])
    if k<30:return LOOT_MID.get(kind,['['+kind+']','---'])
    return LOOT_ART.get(kind,[' .-. ','( '+kind+' )'," '-' "])

ARROWS=[
    ['  #  ','  #  ','\\###/',' \\V/ '],
    ['   ##   ','   ##   ','\\######/',' \\####/ ','  \\##/  ','   \\/   '],
    ['    ###    ','    ###    ','    ###    ','\\#########/',' \\#######/ ','  \\#####/  ','   \\###/   ','    \\V/    '],
]
def ground_symbols():
    # Keep mapped items, adding new drops reported by the live console.
    objects={(x,y):c for x,y,c in OBJECTS if c in NAMES}
    if LIVE and FLOOR==1:
        for p,c in LIVE.loot.items():
            if objects.get(p) not in ('@','>'):objects[p]=c
    return objects

def marker(chars,rgb,depth,kind,cx,feet,k,d,t,dist,X,Y,floor):
    h,w=chars.shape
    center=round(cx-.5)
    if not 0<=center<w or dist[center]<d-.03:return
    stair=kind in '>@'
    color=np.array(COLORS.get(kind,(223,166,255)),float)
    if stair:
        size=0 if h<19 or k<6 else 1 if h<31 or k<16 else 2
        icon=ARROWS[size]
        if kind=='@':
            icon=[s.translate(str.maketrans('/\\V','\\/^')) for s in icon[::-1]]
    else:
        icon=loot_icon(kind,k)
        color*=min(1.,.44+.04*k)
    width=max(map(len,icon))
    height=len(icon)
    # Integer placement avoids missing or doubled rows from rounding half-cells.
    left=center-width//2
    base=min(h-2,round(feet-max(1,k*.27))) if stair else min(h-2,round(feet))
    top=max(0,base-height)
    pulse=.91+.09*sin(t*3.1)
    visible=(dist>=d-.03)&(depth>=d-.03)
    radius=((X-center)/(width*.66))**2+((Y-top-height*.5)/(.7*height+1))**2
    rgb*=1-(.85*np.exp(-radius)*visible)[...,None]
    spread=max(35,min(185,k*k*.12)) if stair else max(1,min(90,k*k*.055))
    pool=np.exp(-((X-center)**2+7*(Y-feet)**2)/spread)
    rgb+=(pool*floor*(dist>=d-.03)*pulse)[...,None]*color*(.65 if stair else min(.55,k*.02))
    for j,row in enumerate(icon):
        y=top+j
        for i,ch in enumerate(row):
            x=left+i
            if ch==' ' or not 0<=x<w or not visible[y,x]:continue
            chars[y,x]=ord(ch)
            rgb[y,x]=color*pulse*(.82 if stair and ch=='#' else 1.25)
            depth[y,x]=d
    if stair:
        for row in range(top+height+1,min(h,round(feet)),2):
            if visible[row,center]:
                chars[row,center]=ord(':')
                rgb[row,center]=color*.63
    elif k>=30:
        # A second cue above the object stays visible over the carried gear.
        y=max(0,top-(3 if h>=24 else 2))
        for i,ch in enumerate('<'+kind+'>'):
            x=center+i-1
            if 0<=x<w and visible[y,x]:
                chars[y,x]=ord(ch)
                rgb[y,x]=[255,249,210] if i==1 else color*pulse
                depth[y,x]=d
        y=top+height
        for x in range(max(0,left-1),min(w,left+width+1)):
            if visible[y,x]:
                chars[y,x]=ord('_')
                rgb[y,x]=color*.68
                depth[y,x]=d

ART.update({
'!g':[
 r'       ___       ',
 r'  |\ .%###%. /|  ',
 r'  \#\#\___/#/#/  ',
 r'   \|:@:T:@:|/   ',
 r'    \_:/V\:_/    ',
 r'     \v---v/     ',
 r'    .-======.    ',
 r'   /#|%/%%|#\    ',
 r'  {#}[%==%]{#}   ',
 r'  /V \####/ V\   ',
 r'     /#/\#\      ',
 r'    /_/  \_\     '],
'!r':[
 r'   ()___()      ',
 r'   /#%%%#\___   ',
 r'  |:@\:/@:###\  ',
 r' -=\_:v:_/%##| /',
 r'    /^^\_____/  ',
 r'   ^^   ^^      '],
'!h':[
 r'  |\    /|        ',
 r'  |%\__/ %\____ /|',
 r'  /#%%%%#\#####\%/',
 r'  |:@\/@:|%%###|  ',
 r'   \_TT_/%%####/  ',
 r'    \vv/##/ |#|   ',
 r'    /|  /|  /|    ',
 r'   ^^  ^^  ^^     '],
'!b':[r' /\_       _/\ ',r'/##%\ /^\ /%##\ ',r'\/\##|@ @|##/\/',r'   \/ \v/ \/   '],
'!S':['    ____ ','   /@  @|','   \\_vv/ ','   /#/   ','  |%|__  ','   \\___) '],
})
COLORS.update({'!g':(151,223,87),'!h':(232,144,66),'!r':(193,157,143),
               '!b':(179,133,230),'!S':(116,216,142)})
SIZES={'7':(.83,.96),'8':(.70,.75),'-':(.36,.85),
       '!r':(.29,.69),'!h':(.38,.87),'!b':(.21,.82),'!S':(.31,.55),'!g':(.54,.82)}
FAR={'!'+code:rows for code,rows in DISTANT.items()}
for code,(color,height,width,near,far) in CREATURES.items():
    key='!'+code
    COLORS[key],SIZES[key],ART[key],FAR[key]=color,(height,width),near,far

def sprite(rows):
    width=max(map(len,rows))
    return np.frombuffer(''.join(row.ljust(width) for row in rows).encode('ascii'),np.uint8).reshape(len(rows),width)

SPR={key:sprite(rows) for key,rows in ART.items()}
FAR={key:sprite(rows) for key,rows in FAR.items()}

def monster_image(kind,k,bob):
    if kind not in FAR:kind='!?'
    height,width=SIZES[kind]
    sh=max(3,round(k*height)+bob)
    sw=max(5,round(k*width))
    if sh<=4 or sw<7:
        art=FAR[kind]
        return art,3,max(art.shape[1],sw)
    return SPR[kind],sh,sw
RAMP=np.frombuffer(b'  ..:;-~+oxX%#@',np.uint8)
INSET=.46
FLOORS={}
RETURN=(15,10,4)

def select_floor(number):
    global FLOOR,LEVEL,VIEWS,START,SOLID,OBJECTS,DOORS,CUT,CLOSED,SEEN,HORIZONTAL,BARS
    FLOOR=number
    LEVEL,VIEWS=MANOR,MANOR_VIEWS
    START=VIEWS[0][:2]
    SOLID=np.array([[c in '#_I' for c in row] for row in LEVEL])
    BARS=np.array([[c=='I' for c in row] for row in LEVEL])
    OBJECTS=[(x,y,c) for y,row in enumerate(LEVEL) for x,c in enumerate(row) if c not in '._#I']
    DOORS=[(x,y) for x,y,c in OBJECTS if c=='+']
    CUT=np.zeros((len(LEVEL)+1,len(LEVEL[0])+1),bool)
    nw,ne,sw,se=SOLID[:-1,:-1],SOLID[:-1,1:],SOLID[1:,:-1],SOLID[1:,1:]
    CUT[1:-1,1:-1]=(nw==se)&(ne==sw)&(nw!=ne)
    if number not in FLOORS:
        FLOORS[number]=(np.array([[c=='+' for c in row] for row in LEVEL]),set())
    CLOSED,SEEN=FLOORS[number]
    HORIZONTAL=np.zeros_like(CLOSED)
    for gx,gy in DOORS:
        HORIZONTAL[gy,gx]=all(LEVEL[gy][gx+i] in '#+I' for i in (-1,1))

select_floor(1)

def reveal(px,py):
    # Visit the crossed cells in order, stopping at the first opaque tile.
    # Equal crossing times are a diagonal step through an existing cut.
    for y in range(max(0,py-8),min(len(LEVEL),py+9)):
        for x in range(max(0,px-8),min(len(LEVEL[0]),px+9)):
            dx,dy=abs(x-px),abs(y-py)
            if dx*dx+dy*dy>64:continue
            sx,sy=(1 if x>px else -1),(1 if y>py else -1)
            i,j=px,py
            while (i,j)!=(x,y):
                tx=(2*abs(i-px)+1)*dy
                ty=(2*abs(j-py)+1)*dx
                if tx==ty and (CLOSED[j,i+sx] or CLOSED[j+sy,i]):break
                if tx<=ty:i+=sx
                if ty<=tx:j+=sy
                if (i,j)!=(x,y) and (CLOSED[j,i] or LEVEL[j][i] in '#_I7'):break
            else:
                SEEN.add((x,y))

def cast(px,py,dx,dy,bevel=True):
    ix=np.full(len(dx),int(px));iy=np.full(len(dx),int(py))
    ax=1/np.maximum(abs(dx),1e-9);ay=1/np.maximum(abs(dy),1e-9)
    tx=(np.where(dx>0,ix+1-px,px-ix))*ax
    ty=(np.where(dy>0,iy+1-py,py-iy))*ay
    sx=np.sign(dx).astype(int);sy=np.sign(dy).astype(int)
    dist=np.zeros_like(dx);side=np.zeros_like(dx,bool)
    diagonal=np.zeros_like(dx)
    for _ in range(sum(SOLID.shape)+2):
        active=dist==0
        if not active.any():break
        across=tx<ty
        a=active&across;b=active&~across
        ix[a]+=sx[a];iy[b]+=sy[b]
        hit=active&(SOLID[iy,ix]|CLOSED[iy,ix])
        entry=np.minimum(tx,ty)
        if bevel and hit.any():
            # If the grid crossing falls inside a removed triangle, test
            # the ray against its diagonal edge before the next grid line.
            ids=np.flatnonzero(hit & ~CLOSED[iy,ix])
            t0=entry[ids]
            u=px+t0*dx[ids]-ix[ids]
            v=py+t0*dy[ids]-iy[ids]
            right=(u>.5).astype(int)
            lower=(v>.5).astype(int)
            nx,ny=1-2*right,1-2*lower
            gap=INSET-(nx*(u-right)+ny*(v-lower))
            inside=(gap>0)&CUT[iy[ids]+lower,ix[ids]+right]
            if inside.any():
                rate=nx*dx[ids]+ny*dy[ids]
                travel=np.divide(gap,rate,out=np.full_like(gap,np.inf),where=rate>1e-10)
                end=np.minimum(tx[ids]+ax[ids]*a[ids],ty[ids]+ay[ids]*b[ids])
                reaches=t0+travel<=end+1e-10
                hit[ids[inside & ~reaches]]=False
                face=inside & reaches
                entry[ids[face]]+=travel[face]
                diagonal[ids[face]]=(nx*ny)[face]
        dist[hit]=entry[hit];side[hit]=across[hit]
        tx[a]+=ax[a];ty[b]+=ay[b]
    return dist,side,ix,iy,diagonal

# Four connection bits (left, right, up, down) index the line glyphs.
LINES=" ───│┘└┴│┐┌┬│┤├┼"
GLYPHS=tuple(chr(i) for i in range(128))+tuple(LINES)

def outline(chars,rgb,wall,floor,side,diagonal,ix,iy,dist,mid,f):
    h,w=wall.shape
    edges=np.zeros((h,w),np.uint8)
    # Identify planes, not individual wall tiles. A long flat wall gets no seams.
    axis=np.where(diagonal!=0,2+diagonal,side.astype(int)*2)
    plane=np.where(diagonal!=0,ix+diagonal*iy,np.where(side,ix,iy))
    turns=(np.diff(axis)!=0)|(np.diff(plane)!=0)
    # The two ends of the vertical edge are projected from the same ray.
    base=np.floor(mid+.32*f/dist-.5).astype(int)
    cap=np.ceil(mid-.535*f/dist-.5).astype(int)
    for j in np.flatnonzero(turns):
        k=j if dist[j]<dist[j+1] else j+1
        a,b=max(0,cap[k]),min(h-1,base[k])
        if b<=a:continue
        edges[a:b,k]|=8
        edges[a+1:b+1,k]|=4
    for line in (base,cap):
        for j in range(w-1):
            a,b=int(line[j]),int(line[j+1])
            if not (0<=a<h and 0<=b<h):continue
            # At an occlusion boundary the far edge stops at the nearer wall.
            k=j if dist[j]<dist[j+1] else j+1
            y=b if k==j else a
            edges[y,j]|=2
            edges[y,j+1]|=1
            if a!=b:
                lo,hi=sorted((a,b))
                edges[lo:hi,k]|=8
                edges[lo+1:hi+1,k]|=4
    Y=np.arange(h)[:,None]
    marked=edges!=0
    # Use the wall's colour, with restrained highlights at the foot.
    tone=np.minimum(rgb,190)*.32+[51,79,99]
    gain=np.where(Y>=base-1,1.12,np.where(Y<=cap+1,.45,.71))
    gain*=np.clip(1.12-dist*.075,.35,1)
    rgb[marked]=(tone*gain[...,None])[marked]
    chars[marked]=128+edges[marked]

def open_frames(chars,rgb,depth,px,py,dx,dy,v,features=None):
    # Only the visible timber writes depth. The opening stays transparent.
    for gx,gy in DOORS:
        if CLOSED[gy,gx]:continue
        material=features[gy,gx] if features is not None else ''
        clear='clear' in material
        broken='broken' in material
        a,b,da,db=px-gx,py-gy,dx,dy
        if not HORIZONTAL[gy,gx]:
            a,b,da,db=b,a,db,da
        # Both faces of the arch and a leaf folded against the hinge side.
        for plane in (0.,1.,None):
            leaf=plane is None
            ray=da if leaf else db
            d=np.divide(.098-a if leaf else plane-b,ray,
                        out=np.full_like(ray,-1.),where=abs(ray)>1e-8)
            u=b+db*d if leaf else a+da*d
            cols=np.flatnonzero((d>.075)&(d<22)&(u>=0)&(u<=1)&(d<=depth.max(axis=0)+.0001))
            if not cols.size:continue
            u=u[cols];d=d[cols]
            z=.64-v[:, :1]*d
            mask=(d<=depth[:,cols]+.0001)&(z>=0)&(z<=1.71)
            light=np.clip(1.09-.061*d,.42,1)[:,None]
            def ink(region,ch,color):
                y,i=np.nonzero(mask&region)
                x=cols[i]
                depth[y,x]=d[i]
                chars[y,x]=ord(ch)
                rgb[y,x]=light[i]*(np.array(color)[::-1]*[1.45,1.4,.95] if clear else color)
            if leaf:
                mask&=(z<(.15+.26*((u*7)%1) if broken else 1.28))
                ink(True,'|',[123,63,31])
                ink((u*8)%1<.18,':',[63,34,23])
                ink((abs(z-.22)<.044)|(abs(z-.84)<.044),'=',[182,128,68])
                ink((abs(u-.78)<.055)&(abs(z-.57)<.062),'O',[250,204,103])
            else:
                radius=np.hypot(u-.5,np.maximum(z-.88,0))
                sill=z<.036
                mask&=(radius>.403)|sill
                ink(True,':',[74,44,32])
                ink(radius<.505,'|',[147,77,35])
                ink((radius<.505)&(z>.88),'#',[166,95,42])
                ink(abs(radius-.424)<.018,'+',[220,151,74])
                ink((abs(z-.16)<.05)|(abs(z-.87)<.045)|sill,'=',[186,123,65])
                ink((abs(u-.5)<.055)&(abs(z-1.35)<.08),'*',[255,202,94])

def rapier(chars,rgb,t,sway,thrust=0.,lower=0.):
    h,w=chars.shape
    small=h<26 or w<100
    # Each row specifies the column on the blade axis, including the wrist.
    grip=(
        (3, r"o--\--o"),
        (2, r"( @ )"),
        (1, r"[#]\ "),
        (2, r"{==}\ "),
        (2, r"\###\ "),
        (2, r"\###\ "),
    ) if small else (
        (1, r"_\_       _o"),
        (4, r".-'(@)'-.--'"),
        (9, r"o--'  \__V__/ \ "),
        (3, r"\ [X]  )"),
        (2, r"/==#\ |"),
        (3, r"(===##)/"),
        (3, r"{==##}/"),
        (3, r"\##/@\ "),
        (3, r"[====]\ "),
        (3, r"\%###%\ "),
        (3, r"\%###%\ "),
        (3, r"\%###%\ "),
    )
    x=round(.845*w+sway)
    y=h-len(grip)+2+round(abs(sway))
    length=min(y-1,round(h*.42),int(w*.145))
    if lower:
        y+=round(h*.26*lower)
    if thrust:
        # Move the blade and grip about a common axis, extending the sleeve
        # to the lower edge as the wrist reaches forward.
        reach=max(4,min(length,round(h*.33)))
        x=round(x+(.5*w+reach-x)*thrust)
        y=round(y-min(.13*h,max(0,y-reach-2))*thrust)
        length=min(y-1,round(length+(reach-length)*thrust))
        grip+=grip[-1:]*max(0,h-y-len(grip))
    for i in range(length):
        j,k=y-1-i,x-1-i
        if j>=h:continue
        chars[j,k]=92
        rgb[j,k]=[192+max(0,thrust)*63,229,251]
        if i<length*.78:
            chars[j,k+1]=92
            rgb[j,k+1]=[76,126,169]
        if not small and i<length*.36:
            chars[j,k-1]=92
            rgb[j,k-1]=[116,158,179]
        if i==length-1:chars[j,k]=42
        rgb[j,k]+=max(0,1-abs(i-length*(.54+.34*sin(t*1.7)))/2)*np.array([54,26,4])
    for j,(anchor,row) in enumerate(grip[:max(0,h-y)]):
        for i,c in enumerate(row):
            if c==' ':continue
            k=x+j+i-anchor
            if k>=w:continue
            color=[211,145,63]
            if c in 'o@V':color=[255,222,128]
            elif c=='#':color=[106,59,38]
            elif c=='%':color=[69,89,113]
            elif c=='=' and j<len(grip)-4:color=[186,110,60]
            elif c in '{}':color=[225,156,91]
            elif c=='X':color=[131,68,36]
            chars[y+j,k]=ord(c)
            rgb[y+j,k]=color

def scene(state,w,h,t,bevel=True,lines=True,sway=0.):
    px,py,dir=state
    px+=.5;py+=.5
    fx,fy=cos(dir*pi/4),sin(dir*pi/4)
    f=min(w*.495,h*1.69)
    u=(np.arange(w)+.5-w/2)/f
    dx,dy=fx-fy*u,fy+fx*u
    dist,side,ix,iy,diagonal=cast(px,py,dx,dy,bevel)
    gate=CLOSED[iy,ix]
    gate_u=np.where(side,py+dy*dist-iy,px+dx*dist-ix)
    Y,X=np.mgrid[:h,:w]
    mid=h*.425
    v=(Y+.5-mid)*2/f
    depth=np.minimum(np.where(v>0,.64,1.07)/np.maximum(abs(v),1e-8),dist)
    wall=depth==dist
    floor=(~wall)&(v>0)
    x=px+depth*dx;y=py+depth*dy
    z=.64-v*depth
    facet=wall&(diagonal!=0)
    s=np.where(facet,(x-diagonal*y)/math.sqrt(2),np.where(side,y,x))
    # Each projecting surface carries a world-space texture and normal.
    nx=np.where(side,-np.sign(dx),0.)
    ny=np.where(side,0.,-np.sign(dy))
    face=-np.sign(dx+diagonal*dy)/math.sqrt(2)
    nx=np.where(diagonal!=0,face,nx)
    ny=np.where(diagonal!=0,diagonal*face,ny)
    r=np.where(wall,z*5.6,y*3.0)
    c=np.where(wall,s*2.28+.5*(np.floor(r)%2),x*1.6)
    if FLOOR==2:
        r=np.where(wall,z*3.65,y*1.6)
        c=np.where(wall,s*1.48+.5*(np.floor(r)%2),x*1.12)
    rc=r%1;cc=c%1
    noise=np.sin(np.floor(c*23)*57+np.floor(r*11)*113)
    stone=np.sin(3*np.floor(r)+78*np.floor(c))
    shade=.76+.105*stone+.058*noise
    shade[(rc<.067)|(cc<.035)]=.20
    shade[(rc>.89)&(cc>.04)]=1.02
    pier=wall&~facet&(abs((s+.1)%2-1)<.095)
    shade[pier]=(.58+.2*np.cos(94*s[pier]))
    band=wall&((z<.09)|((z>1.17)&(z<1.24)))
    shade[band]=(.62+.23*np.sin(z[band]*83))
    # Foreshortened flagstones: fade tiny seams before they alias near the horizon.
    detail=np.clip((f/depth**2-1.4)/6,0,1)
    joint=np.minimum(abs(rc-.5)*-1+.5,abs(cc-.5)*-1+.5)
    pave=(.77+.13*stone+.05*noise)*(.36+.64*np.clip(joint*12,0,1))
    shade[floor]=(.61+(pave-.61)*detail)[floor]
    shade[~wall&~floor]*=.34
    # Soft occlusion where the floor meets masonry, independent of screen size.
    contact=np.clip((dist-depth)/(.22+.09*dist),0,1)
    shade[floor]*=(.32+.68*contact[floor])
    shade[wall]*=(.54+.46*np.clip(z[wall]*5,0,1))
    phase=(ix*13+iy*7)%5
    ns=s%1-.5
    torch=wall&~gate&~facet&((phase==1)|(phase==3))
    if FLOOR==2:
        bars=BARS[iy,ix]
        torch&=~bars&(phase==1)
    hearth=np.hypot(ns,z-.76)
    firelight=torch*(.96+.048*sin(t*11)+.04*sin(t*19))/(.52+hearth**2*24)
    # The carried lamp lights faces according to distance and angle of incidence.
    lx=px-.28*fy+.16*fx-x
    ly=py+.28*fx+.16*fy-y
    lz=.38-z
    radius2=lx*lx+ly*ly+lz*lz
    direct=np.where(wall,nx*lx+ny*ly,np.where(floor,lz,-lz))
    diffuse=np.clip(direct/np.sqrt(radius2+.015),0,1)
    warm=firelight+(.20+.86*diffuse)/(1+1.3*radius2)
    skylight=np.where(wall,.68+.29*nx-.15*ny,.79)
    cool=skylight*(.86+.34*np.cos(x*.68-y*.42)**2)
    rgb=(cool[...,None]*[59,147,216]+warm[...,None]*[249,123,43])*shade[...,None]
    if FLOOR==2:
        damp=np.clip(.63-z+.16*np.sin(11*s)+.07*noise,0,1)*wall
        rgb=(cool[...,None]*[84,145,150]+warm[...,None]*[255,142,55])*shade[...,None]
        rgb*=1-damp[...,None]*[.68,.35,.46]
    rgb[torch]*=[1,.80,.49]
    # Grazing reflections from the wall lights along the stone floor.
    for wx,wy in set(zip(ix.tolist(),iy.tolist())):
        if FLOOR==2 and ((wx*13+wy*7)%5!=1 or BARS[wy,wx] or CLOSED[wy,wx]):continue
        if (wx*13+wy*7)%5 not in (1,3):continue
        a,b=wx+.5-px,wy+.5-py
        if a*a+b*b>90:continue
        d2=(x-wx-.5)**2+(y-wy-.5)**2
        light=np.exp(-(d2+(z-.72)**2)*1.85)
        across=((x-px)*b-(y-py)*a)**2/(a*a+b*b+.01)
        glint=np.exp(-across*26-d2*.54)*floor
        warm+=glint*.65
        rgb+=(light+glint*1.65)[...,None]*[105,44,11]*shade[...,None]
    # Compress contrast and shift distant surfaces towards a cool mist.
    haze=np.exp(-.09*np.maximum(depth-1,0))
    rgb=rgb*haze[...,None]+(1-haze[...,None])*[27,64,89]
    density=shade*(cool*.77+warm*.66)
    density=np.where(floor,density*.8,density)
    density=density*haze+.29*(1-haze)
    chars=RAMP[(np.clip(density,0,1)*14).astype(int)]
    # Trace visible paving edges in screen space to retain their perspective.
    seam=np.zeros_like(floor)
    seam[:,1:]|=(np.floor(c[:,1:])!=np.floor(c[:,:-1]))&floor[:,:-1]
    seam[1:]|=(np.floor(r[1:])!=np.floor(r[:-1]))&floor[:-1]
    seam&=floor&(detail>.25)
    chars[seam]=46
    rgb[seam]*=.25
    rgb[wall]*=.88
    chars[pier]=124
    chars[band]=61
    def dab(m,ch,color):
        chars[m]=ord(ch);rgb[m]=color
    dab(torch&(abs(ns)<.065)&(z>.48)&(z<.74),'H',[159,98,38])
    dab(torch&(abs(ns)<.105)&(abs(z-.68)<.04),'=',[255,179,55])
    flame=np.hypot((ns+.015*np.sin(40*z+t*13))/.066,(z-.805)/(.11+.013*sin(t*16)))
    dab(torch&(flame<1),'&',[255,115,26])
    dab(torch&(flame<.69),'@',[255,247,149])
    # A neighbouring closed door exposes its jamb, not a second handle.
    front=side!=HORIZONTAL[iy,ix]
    jamb=wall&gate&~front
    dab(jamb,'|',[99,55,32])
    dab(jamb&((z*5)%1<.12),'=',[155,101,49])
    door=wall&gate&front
    udoor=np.broadcast_to(gate_u,wall.shape)
    if door.any():
        arch=np.hypot(udoor-.5,np.maximum(z-.88,0))
        panel=door&(arch<.46)
        trim=door&(abs(arch-.46)<.042)
        dab(panel,'|',[142,71,29])
        dab(panel&((udoor*8)%1<.17),':',[52,28,21])
        dab(panel&((abs(z-.22)<.044)|(abs(z-.84)<.044)),'=',[178,127,74])
        dab(trim,'#',[186,115,52])
        dab(panel&(abs(z-.57)<.075)&(abs(udoor-.65)<.05),'O',[255,222,118])
        dab(panel&(abs(udoor-.5)<.08)&(z>1)&(z<1.2),'*',[255,204,75])
    if FLOOR==2:
        # Recessed iron grilles, with horizontal straps and rivets.
        grille=wall&bars&(z<1.35)&(z>.12)
        if door.any():grille|=panel
        rod=(s*5)%1
        dab(grille,' ',[3,8,12])
        dab(grille&(rod<.39),'|',[111,147,155])
        dab(grille&(rod<.11),'|',[188,190,167])
        strap=grille&((abs(z-.29)<.042)|(abs(z-1.01)<.042))
        dab(strap,'=',[128,91,66])
        dab(strap&(rod<.29),'o',[223,164,91])
        dab(door&(abs(udoor-.7)<.07)&(abs(z-.59)<.09),'O',[255,198,85])
        # Narrow gutters flank the raised causeway through the north cistern.
        pool=floor&(y>3)&(y<10)&(abs(x-22.5)<3.4)&(abs(x-22.5)>.68)
        gutters=floor&(y>=10)&(y<27)&(abs(abs(x-22.5)-1.55)<.27)
        water=pool|gutters
        ripple=np.sin(22*y+2*t+2*np.sin(8*x-t))+.45*np.cos(30*x+t)
        chars[water]=np.where(ripple[water]>.65,126,46)
        rgb[water]=rgb[water]*.34+(1+.54*ripple[water,None])*[18,100,135]
        # Rings and hanging chain links on cell end walls.
        chain=wall&side&((ix==2)|(ix==42))&(abs(ns)<.054)&(z>.61)&(z<1.47)
        dab(chain,'o',[173,125,78])
        dab(chain&((z*6)%1<.44),'|',[115,138,142])
    court=floor&(FLOOR==1)&(x>37)&(x<54)&(y>25)&(y<35)
    if court.any():
        rgb[court]*=[.58,1.18,.82]
        for line in (43.3,47.7):
            dab(court&(abs(x-line)<.055),':',[175,179,100])
    if lines:
        outline(chars,rgb,wall,floor,side,diagonal,ix,iy,dist,mid,f)
    actors=[] if FLOOR==2 or LIVE is None else [(x,y,'!'+c) for (x,y),c in LIVE.mobs.items()]
    scenery=[obj for obj in OBJECTS if obj[2] not in NAMES]
    symbols=[(x,y,c) for (x,y),c in ground_symbols().items() if FLOOR==2 or not LIVE or (x,y) not in LIVE.mobs]
    for ox,oy,kind in sorted(scenery+symbols+actors,key=lambda obj: -((obj[0]+.5-px)*fx+(obj[1]+.5-py)*fy)):
        if kind=='+':continue
        a,b=ox+.5-px,oy+.5-py
        d=a*fx+b*fy
        if d<.38 or d>19:continue
        k=f/d;cx=w*.5+(b*fx-a*fy)*k
        if cx<-.5*k or cx>w+.5*k:continue
        mob=kind.startswith('!') and len(kind)>1
        color=np.array(COLORS.get(kind,(255,144,97)))
        feet=mid+.32*k
        visible=dist[None,:]>=d-.03
        if kind in SPR or mob:
            if mob:
                asleep=(ox,oy) in LIVE.asleep
                bob=0 if asleep else round(.022*k*sin(4*t+ox))
                art,sh,sw=monster_image(kind,k,bob)
                if kind=='!b':feet-=k*(.27+.06*sin(6*t))
                shadow=((X-cx)/(.45*sw))**2+((Y-feet)/max(1,.055*k))**2
                rgb*=1-(.74*np.exp(-shadow)*floor*visible)[...,None]
            else:
                art=SPR[kind]
                sh,sw=(max(3,round(k*size)) for size in SIZES[kind])
            x0=round(cx-sw/2);y0=round(feet)-sh
            i,j=max(0,x0),min(w,x0+sw)
            m,n=max(0,y0),min(h,y0+sh)
            if j<=i or n<=m:continue
            us=np.rint(np.linspace(0,art.shape[1]-1,sw)).astype(int)
            vs=np.rint(np.linspace(0,art.shape[0]-1,sh)).astype(int)
            pic=art[np.ix_(vs[m-y0:n-y0],us[i-x0:j-x0])]
            if mob:
                # Project each eye once, even if sampling skips or repeats its row.
                pic[pic==64]=35
                ey,ex=np.where(art==64)
                ey=np.rint(ey*(sh-1)/(art.shape[0]-1)).astype(int)+y0-m
                ex=np.rint(ex*(sw-1)/(art.shape[1]-1)).astype(int)+x0-i
                inside=(ey>=0)&(ey<n-m)&(ex>=0)&(ex<j-i)
                pic[ey[inside],ex[inside]]=64
            mask=(pic!=32)&visible[:,i:j]
            tone=(.88+.22*np.cos(us[i-x0:j-x0]*.5)+.08*np.sin(vs[m-y0:n-y0,None]*5))
            shadepic=color*tone[...,None]*max(.5,1-.034*d)
            if kind=='7':
                shadepic[pic==35]=[91,73,42]
                shadepic[pic==37]*=.53
            shadepic[pic==64]=[202,253,157] if kind=='7' else [146,247,255]
            if kind=='8':shadepic[pic==42]=[255,154,61]
            if mob:
                shadepic[pic==35]*=.59
                shadepic[pic==58]=[35,22,22]
                shadepic[pic==37]=[130,83,49]
                shadepic[pic==118]=[255,224,168]
                shadepic[pic==64]=[255,76,36]
                if asleep:
                    shadepic*=.76
                    pic[pic==64]=45
                    if m>=1 and 0<=round(cx)<w and visible[0,round(cx)]:
                        chars[m-1,round(cx)]=122
                        rgb[m-1,round(cx)]=[128,203,255]
            rgb[m:n,i:j][mask]=shadepic[mask]
            chars[m:n,i:j][mask]=pic[mask]
            depth[m:n,i:j][mask]=d
            if kind=='-':
                rgb+=np.exp(-((X-cx)**2+4*(Y-feet)**2)/(.22*k*k))[...,None]*color*.46*visible[...,None]
            continue
        if kind in '>@':
            # Project the treads onto the actual tile, with opposite gradients.
            delta=np.maximum(abs(x-ox-.5),abs(y-oy-.5))
            rim=floor&(delta<.49)
            along=np.clip((x-ox-.5)*fx+(y-oy-.5)*fy+.5,0,.999)
            across=abs((y-oy-.5)*fx-(x-ox-.5)*fy)
            step=np.floor(along*5)
            level=step/4 if kind=='@' else 1-step/4
            dab(rim,' ',[3,8,16])
            dab(rim&(delta>.427),'=',color*.78)
            tread=rim&(delta<.415)&(across<.32)
            edge=np.zeros_like(tread)
            edge[1:]=tread[1:]&((step[1:]!=step[:-1])|~tread[:-1])
            chars[tread]=ord('.')
            rgb[tread]=color*(.10+.22*level[tread,None])
            chars[edge]=ord('=')
            rgb[edge]=color*(.4+.59*level[edge,None])
        marker(chars,rgb,depth,kind,cx,feet,k,d,t,dist,X,Y,floor)
    open_frames(chars,rgb,depth,px,py,dx,dy,v)
    # Vignette and an observer's brass lantern.
    rgb*=np.clip(1.1-.95*((X/w-.5)**2+(Y/h-.5)**2),.5,1)[...,None]
    lamp=['      _n_','    _/   \\_','   /#######\\','  [=========]','   |\\     /|','   | \\ * / |','   |  @@@  |','   | /@@@\\ |','   |/_____\\|','  [=========]','   \\#######/']
    if h<24:lamp=['   _n_',' .-===-.',' |\\ * /|',' | @@@ |',' |/ * \\|',' [=====]']
    lx,ly=round(w*.12),h-len(lamp)-1
    for j,line in enumerate(lamp):
        for i,ch in enumerate(line):
            if ch==' ' and (i<4 or i>len(line)-2):continue
            xx=lx+i-(7 if h>=24 else 4)
            chars[ly+j,xx]=ord(ch)
            rgb[ly+j,xx]=[255,244,147] if ch in '@*' else [198,119,42] if ch!=' ' else [0,0,0]
    rgb+=np.exp(-((X-lx)**2+4*(Y-ly-len(lamp)*.57)**2)/(len(lamp)*.83)**2)[...,None]*[188,76,5]
    rapier(chars,rgb,t,sway)
    return chars,rgb

def box(a,rx,ry):
    # Prefix sums keep the cost independent of the halo radius.
    for axis,r in ((1,rx),(0,ry)):
        pads=[(0,0)]*3
        pads[axis]=(r+1,r)
        s=np.pad(a,pads,mode='edge').cumsum(axis=axis)
        n=2*r+1
        a=((s[:,n:]-s[:,:-n]) if axis else (s[n:]-s[:-n]))/n
    return a

def lightmap(chars,colors):
    rgb=colors.clip(0,255)
    strength=np.clip((rgb.max(axis=2)-65)/160,0,1)
    strength[chars==32]=0
    strength[chars>=128]*=.14
    source=rgb*strength[:,:,None]
    core=box(source,1,1)
    wide=box(box(source,5,2),5,2)
    return .12*source+.31*core+.46*wide+.22*box(wide,10,5)


def paint(chars,rgb,previous,bloom,top,left):
    w=chars.shape[1]
    glyph=chars
    halo=lightmap(chars,rgb) if bloom else 0
    if bloom:halo[chars>=128]*=.62
    fg=(rgb+.6*halo).clip(0,255).astype(np.uint64)
    bg=(np.round(halo/4)*4+np.array(BASE)).clip(0,255).astype(np.uint64)
    if not bloom:bg=np.broadcast_to(bg,rgb.shape)
    def pack(rgb):
        return (rgb[:,:,0]<<16)|(rgb[:,:,1]<<8)|rgb[:,:,2]
    cells=(pack(bg)<<32)|(pack(fg)<<8)|glyph
    parts=['\033[48;2;2;3;12m\033[2J'] if previous is None else []
    indices=range(cells.size) if previous is None else np.flatnonzero(cells!=previous).tolist()
    last=ink=paper=-2
    flat=cells.ravel().tolist()
    for i in indices:
        y,x=divmod(i,w)
        if x==0 or i!=last+1:
            parts.append(f'\033[{top+y};{left+x}H')
        n=flat[i]
        front,back=(n>>8)&0xffffff,n>>32
        if back!=paper:
            paper=back
            parts.append(f'\033[48;2;{back>>16};{back>>8&255};{back&255}m')
        if front!=ink and n&255!=32:
            ink=front
            parts.append(f'\033[38;2;{front>>16};{front>>8&255};{front&255}m')
        parts.append(GLYPHS[n&255])
        last=i
    return cells,''.join(parts)




def camera(old,new,t):
    # Use the shortest rotation across 0/360 degrees.
    u=t*t*(3-2*t)
    dx,dy=new[0]-old[0],new[1]-old[1]
    x,y=old[0]+dx*u,old[1]+dy*u
    if dx and dy:
        # Bend into the free side of a one-corner diagonal.
        turn=int(SOLID[old[1],new[0]] or CLOSED[old[1],new[0]])-int(SOLID[new[1],old[0]] or CLOSED[new[1],old[0]])
        shift=.19*turn*4*u*(1-u)
        x-=dx*shift
        y+=dy*shift
    return x,y,old[2]+((new[2]-old[2]+4)%8-4)*u

