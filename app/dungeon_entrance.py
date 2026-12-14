"""Terminal dungeon entrance. One single-width glyph per cell."""
from functools import lru_cache
from math import atan2, cos, exp, floor, hypot, pi, sin
from random import Random

INK='070f1b'
LAMPS=((19.5,46,1),(80.5,46,1),(36.5,56,.24),(63.5,56,.24))
RAMP=' .,:;i+ox%#@'

def noise(x,y):
    return (sin(x*127.1+y*311.7)*43758.5453)%1

def rgb(r,g,b):
    return bytes(max(0,min(255,round(v))) for v in (r,g,b)).hex()

def stone(x,y,i,j,h):
    dx=x-50
    u=abs(dx)
    n,m=noise(i,j),noise(i+30,j+70)
    def blocks(a,b,width,height):
        row=floor(b/height)
        p=a/width+row%2*.5+noise(row,7)*.28
        r,s=p%1,(b/height)%1
        v=noise(floor(p),row)
        l=(.53+.45*v)*(.78+.32*n)
        if min(r*width,(1-r)*width,s*height,(1-s)*height)<.25+.10*m:return l*.12,' '
        if s*height<.79 or r*width<.72:return l*1.48,'_' if s*height<.79 else '|'
        if (1-s)*height<.95 or (1-r)*width<.75:return l*.42,'.' if m<.5 else '-'
        if m<.065:return l*.42,'/' if n<.5 else '\\'
        return l,':' if v>.68 and n>.8 else ''
    zone=0
    col=(63,85,106)
    for k,scale in enumerate((1,.645,.378,.194)):
        cy=43+6.6*k
        dy=min(0,y-cy)
        depth=(hypot(dx,dy)/scale-23)/7.7
        zone=k
        if depth>1:
            if k:
                l,ch=blocks(x/scale,y/scale,10,5.2)
                shade=.5*scale+.06
            else:
                l,ch=blocks(x,y,12,6.1)
                shade=.67-.22*abs(y-45)/53
            break
        if depth<0:continue
        shade=(.94,.53,.35,.28)[k]
        col=(45,81,91) if k else (77,96,112)
        if y<cy:
            count=13 if k else 19
            seg=atan2(dx,-dy)/pi*count+.5
            edge=min(seg%1,1-seg%1)*23*pi/count
            l=(.76+.38*noise(floor(seg),7))*(.87+.24*n)
            ch=''
            if edge<.31:l,ch=.14,' '
            elif edge<.76:l,ch=l*1.29,'/' if dx>0 else '\\'
            if depth<.11 or depth>.89:l,ch=l*1.41,'='
            if depth<.036 or depth>.972:l,ch=.21,'.'
        else:
            l,ch=blocks(u/scale,(y-cy)/scale,23,5.9)
            l*=1.3
            if depth<.12 or depth>.87:l,ch=l*1.55,'|'
            if depth<.039 or depth>.97:l,ch=.19,' '
            if y-cy<2.1*scale:l,ch=(1.65 if y-cy<1.15*scale else .49),'='
        break
    else:
        l,ch,shade,col,zone=.32+n*.35,'',.8,(7,56,53),4
    if y<36 and hypot(dx,y-43)<22.7:
        gate=(x-49.8)/3.05
        point=32.6+noise(floor(gate),0)*2
        if (gate%1<.235 and y<point) or 27.3<y<28.8 or 21.7<y<22.6:
            col,shade,zone=(35,50,60),.82,1
            l=1.1 if gate%1<.1 else .34
            ch=('v' if y>point-1.5 else '|') if gate%1<.235 else '='
    if y>76:
        z=1/(y-49)
        l,ch=blocks(dx*z*43,3400*z,15,5.3)
        shade,col,zone=.64,(56,76,92),0
        if n>.81:ch='-'
    width=4.4+(y-60)*.82
    if 60<=y<87 and u<width+3.7:
        f=(y-60)/27
        zone=3 if f<.34 else 2 if f<.65 else 1
        if u<width:
            step=min(10,max(3,h*.10))*f**.69
            l=(.29+f*.49)*(.7+.36*n)*(1-(u/width)**5*.58)
            shade,col,ch=1,(52,98,105),'.' if n<.65 else ':'
            if step%1>.45:ch,l='-',l*1.36
            if step%1>.76:ch,l='_',l*1.37
            if step%1<.15:ch,l=' ',l*.29
            if (x/(6+f*7)+floor(step)*.4)%1<.037:l*=.35
        else:
            edge=u-width
            l,ch=blocks(edge*2,y,15,4.1)
            shade,col=.63,(66,97,108)
            if edge<.65 or edge>3.1:ch,l=('/' if dx<0 else '\\'),l*1.9
    if 87<=y<89 and u<30:l,ch,shade=.95+.18*n,'=',.86
    haze=exp(-(dx**2/95+(y-62)**2/74))*(1 if zone else .28)
    heat=0
    for idx,(px,py,power) in enumerate(LAMPS):
        distance=hypot((x-px)*1.02,y-py-1)
        weight=(.12 if zone else 1) if idx<2 else (1 if zone==1 else .065)
        heat+=weight*power*exp(-distance/(10 if idx<2 else 5))*l*(.93+.35*m)
    if hypot(u-30.5,y-43)<5:heat*=.55
    vignette=max(.4,min(1,1.7-hypot(dx/53,(y-48)/53)))
    light=[(c*shade*l+t*haze+v*heat)*vignette for c,t,v in zip(col,(1,86,65),(304,130,34))]
    ch=ch or RAMP[min(len(RAMP)-1,int((.12+.49*l+.13*n)*len(RAMP)))]
    return ch,rgb(*(v*1.24 for v in light)),rgb(*(v*.39+b for v,b in zip(light,(2,4,7))))

def write(board,x,y,s,fg,bg=None):
    if 0<=y<len(board):
        row=board[y]
        for i,ch in enumerate(s,x):
            if 0<=i<len(row):row[i]=(ch,fg,bg or row[i][2])

@lru_cache(maxsize=3)
def landscape(w,h):
    rng=Random(1827)
    sx,sy=w/100,h/100
    board=[[stone((i+.5)/sx,(j+.5)/sy,i,j,h) for i in range(w)] for j in range(h)]
    def put(x,y,s,fg,bg=None):
        write(board,round(x*sx-.5),round(y*sy-.5),s,fg,bg)
    for x,length,sag in ((6,51,2),(10,25,1),(14,13,0),(89,21,-1),(94,49,-1.5),(98,37,-.5)):
        for j in range(round(length*sy)):
            i=round((x+sag*sin(j/sy*.05))*sx)
            write(board,i,j,'()' if j%2 else '||','566068' if j%2 else '242e39','090e12')
        put(x+sag*sin(length*.05)-.7,length,'(@)','766f62')
    for k in range(-8,9,1 if w>=75 else 2):
        a=k*pi/19
        put(50+26.8*sin(a),43-26.8*cos(a),'*XVY+A<>Z'[abs(k)],'e5a558' if k else 'ffe2a6','28211c')
    for x in (23.2,76.8):
        for y in (42.5,45,72,75.2):
            put(x-5,y,'='*round(10*sx),'ba9067','211e1d')
    for _ in range(w):
        x,y=rng.random()*100,77+rng.random()*21
        if abs(x-50)>29 or y>90:put(x,y,rng.choice('.o_~%x'),rng.choice(('11171d','566b7a')))
    def sprite(x,y,rows,colors):
        for j,row in enumerate(rows,round(y*sy)):
            for i,ch in enumerate(row,round(x*sx)):
                if ch!=' ':write(board,i,j,ch,colors.get(ch,colors['base']),'0c1115')
    oak={'base':'a46d39','#':'573b2a','=':'71828c','o':'d0ad73'}
    if w>=90 and h>=44:
        barrel=(' .======. ','/|#|#|#|#\\','[=o====o=]','|#||#||#||','|#||#||#||','[=o====o=]','\\|#|#|#|#/',' ========')
        sprite(3,73,barrel,oak)
        sprite(8,77,barrel,oak)
        sprite(81,81,(' .---. ','/#@@#@\\',' \\#^#/ ',' |m:m| '),{'base':'c1b49a','#':'988a6e','@':'161712','^':'413226'})
        sprite(87,86,('o-. .-o','  -X-  ',"o-' '-o"),{'base':'948875'})
    else:
        sprite(5,75,(' ___ ','[===]','|#|#|','[===]'),oak)
        sprite(80,81,('.--.','(@@)',' mm '),{'base':'bea77a','@':'171715'})
    for _ in range(16):put(43+rng.random()*12,92+rng.random()*4,'~'*rng.randint(2,6),'467678')
    lights=[]
    for x,y,p in LAMPS:
        big=p==1
        rows=('\\###/',' [=] ',' |#| ',' (o) ') if big and w>80 else ('#','|','o')
        sprite(x-len(rows[0])*.5/sx,y,rows,{'base':'b77d4b','#':'4c3224','=':'ffbe6d','o':'deb06e'})
        # Quantise flicker levels for the terminal's incremental repaint.
        patches=[]
        for j in range(h):
            for i in range(w):
                d=hypot((i+.5)/sx-x,(j+.5)/sy-y+2)/(1 if big else .48)
                if d>12:continue
                ch,fg,bg=board[j][i]
                power=exp(-d/5.6)
                def add(color,amount):
                    return rgb(*(v+amount*power*c for v,c in zip(bytes.fromhex(color),(255,113,24))))
                patches.append((i,j,[(ch,add(fg,q),add(bg,q)) for q in (.38,.53,.68,.84)]))
        lights.append(patches)
    return board,lights


def _view(w,h,now):
    source,lights=landscape(w,h)
    cells=[row.copy() for row in source]
    sx,sy=w/100,h/100
    def dot(x,y,s,fg,bg=None):
        write(cells,round(x*sx-.5),round(y*sy-.5),s,fg,bg)
    for idx,(x,y,p) in enumerate(LAMPS):
        f=now*9+idx*14
        level=round(1.5+.72*sin(f)+.45*sin(1.71*f)+.32*sin(.61*f))
        for i,j,palette in lights[idx]:cells[j][i]=palette[level]
        big=p==1
        size=1.17 if big else .54
        height=max(2,round(8*sy*size))
        width=max(1,round(2.2*sx*size))
        for i in range(height):
            q=i/height
            u=x+.92*size*sin(f*.64+5*q)*q
            for j in range(-width,width+1):
                d=abs(j)/(width+.25)+q+.15*sin(2*j+f+i*.81)
                if d>1.09:continue
                glyph,fg,bg=(('@','fff6bb','ffb136') if d<.42 else ('#','ffce58','ec7216') if d<.7 else
                             ('*','ff891e','9e360e') if d<.91 else ('^','f34e12','3f1404'))
                dot(u+j/sx,y-(1+i)/sy,glyph,fg,bg)
        for i in range(12 if big else 4):
            a=(noise(i,idx)+now*(.26+.38*noise(i,12)))%1
            dot(x+size*((noise(i,22)-.5)*5+sin(i+6*a)*a*2),y-size*(5+a*13),
                '+' if a<.45 else '.',rgb(255*(1-a),134*(1-a),36))
    for i in range(62):
        x=noise(i,66)*100+1.2*sin(i+now*.7)
        y=((noise(i,77)-now*.016)%1)*100
        lum=(.45+.52*sin(i+now))*max(.16,1-abs(abs(x-50)-28)/15)
        if 15<y<89 and lum>.28:dot(x,y,'.',rgb(176*lum,146*lum,88*lum))
    for i in range(38):
        x=50+12*sin(i*41+now*.26)
        y=64+2*sin(i*31+now*.48)+1.5*sin(x*.2+now)
        dot(x,y,'.' if i%4 else '~',rgb(12,73+18*sin(i+now),71))
    for i in range(2):
        q=(now*.39+i*.5)%1
        x=49+5*i
        if q<.64:dot(x,28+65*(q/.64)**2,"'",'88a7bc')
        else:
            radius=(q-.64)*18
            for j in range(24):
                a=j*pi/12
                dot(x+radius*cos(a),93+radius*.22*sin(a),'-',rgb(90*(1-q),320*(1-q),331*(1-q)))
    # Stagger occasional sightings without advancing Crawl's random state.
    for i,(period,duration) in enumerate(((11,2.7),(17,2.1),(19,2.5),(13,2.1))):
        u=(now%period-1-noise(i,floor(now/period))*(period-duration-2))/duration
        if not 0<=u<=1:continue
        if i in (0,3):
            if not .43<u<.49:
                value=sin(pi*u)
                for offset in (-1,1):dot((57 if i else 43)+offset/sx,62 if i else 60,'o',rgb(255*value,132*value,31))
        elif i==1:
            for k in range(3):
                v=u-k*.095
                if v>0:dot(49+sin(k*7+v*4)*19*v,58-66*v*v+k*2,'\\^o^/' if sin(v*40+k)>0 else '/_v_\\','03060b','142026')
        else:
            x,y=86-70*u,90+.8*sin(u*32)
            dot(x,y,'<:###)~~','816556','151311')
            dot(x+1/sx,y,'.','ffb879')
    return cells


def facade_width(h):
    # Two terminal columns per row keep the arch close to circular.
    return 2*h

@lru_cache(maxsize=4)
def side_walls(w,h):
    span=facade_width(h)
    left=(w-span)//2
    def block(i,j):
        x=(i-left+.5)*100/span
        c,fg,bg=stone(x,(j+.5)*100/h,i-left,j,h)
        shade=max(.21,1-max(-x,x-100)*.033)
        def darken(color):
            return rgb(*(v*shade for v in bytes.fromhex(color)))
        return c,darken(fg),darken(bg)
    return [([block(i,j) for i in range(left)],
             [block(i,j) for i in range(left+span,w)]) for j in range(h)]

def view(w,h,now):
    # The lobby and the first walking frame share the same central masonry.
    span=facade_width(h)
    cells=_view(span,h,now)
    if w<=span:
        offset=(span-w)//2
        return [row[offset:offset+w] for row in cells]
    return [left+row+right for row,(left,right) in zip(cells,side_walls(w,h))]
