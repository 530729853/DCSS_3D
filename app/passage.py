"""First-person terminal transitions. The preview uses the same glyph and RGB planes."""
import os, time, math
from functools import lru_cache
import numpy as np
import dungeon_entrance as entrance

DURATION={'enter':3.8,'down':2.25,'up':2.25,'exit':3.9}
SKY=np.array([255.,235.,175.])
def smooth(t):
    v=np.clip(t,0,1)
    return v*v*(3-2*v)

def change(old,new,feature,key):
    if not old:return 'enter'
    if old==new:return None
    if key in ('<','>'):return 'up' if key=='<' else 'down'
    if feature.startswith(('stone_stairs_up','escape_hatch_up','exit_')):return 'up'
    if feature.startswith(('stone_stairs_down','escape_hatch_down','enter_')):return 'down'
    a,_,i=old.partition(':')
    b,_,j=new.partition(':')
    if a==b and i.isdigit() and j.isdigit() and i!=j:
        return 'up' if int(i)>int(j) else 'down'

def escaped(rows):
    return any(s.strip(' _').startswith(('You have escaped!','You have escaped with the Orb')) for s in rows[21:])

def noise(x,y):
    return np.sin(x*79.31+y*313.1)*.5+.5

@lru_cache(3)
def grid(w,h):
    return np.meshgrid((np.arange(w)+.5-w/2)*2.08/w,(np.arange(h)+.5-h/2)*1.22/h)

@lru_cache(3)
def facade(w,h):
    cells=entrance.view(w,h,2.75)
    return (np.array([[ord(c) for c,_,_ in row] for row in cells],np.uint8),
            *[np.frombuffer(bytes.fromhex(''.join(cell[i] for row in cells for cell in row)),np.uint8).reshape(h,w,3)
              for i in (1,2)])

def outdoors(x,y,t):
    # Mountains at infinity, a second ridge and near pine silhouettes.
    sun=np.hypot(x-.13,y+.185)
    sky=np.clip((y+.54)*2,0,1)[...,None]
    color=np.array([64,143,178])*(1-sky)+np.array([255,209,134])*sky
    ch=np.where(sun<.085,'@',np.where(y<-.31,'.',' '))
    for i,level in enumerate((-.07,.015,.10)):
        u=x*(1+.09*i*t)
        crest=level-.12*np.abs(np.sin(4*u+1.4*i))-.06*np.sin(11*u+3*i)-.025*np.sin(28*u)
        crest+=.12*np.exp(-10*x*x)
        pine=np.abs(u*24%1-.5)
        if i==2:crest-=np.maximum(0,.43-pine)*(.13+.29*noise(np.floor(u*24),2))
        hit=y>crest
        tint=([167,144,122],[82,111,105],[27,68,64])[i]
        color[hit]=tint
        ch[hit]=np.where((y-crest)[hit]<.026,'^',':')
    meadow=y>.12
    path=meadow&(abs(x-.045*np.sin(y*13))<(y-.1)*.57)
    color[meadow]=[78,111,66]
    color[path]=[198,154,92]
    ch[meadow]=np.where(noise(np.floor(x[meadow]*118),np.floor(35/(y[meadow]+.02)+t*32))>.6,'v','.')
    ch[path]='-'
    for side in (-1,1):
        for k in range(4):
            px=side*(.36+.16*k)*(1+.14*t)
            d=abs(x-px)
            height=.36+.09*k+.11*math.sin(k*7+side)
            r=(y-.18+height)/height
            tree=((r>0)&(r<1)&(d<height*(.04+.22*r)*(.55+.45*(r*5%1))))|((d<.009)&(r>.7)&(r<1.1))
            ch[tree]=np.where(x[tree]<px,'/','\\')
            color[tree]=[17,51,51]
    glow=np.exp(-sun*4.4)
    color+=glow[...,None]*[185,144,62]
    color[sun<.082]=[255,255,234]
    return ch,color+20,color*.90

def frame(kind,t,w,h):
    x,y=grid(w,h)
    enter=kind=='enter'
    out=kind=='exit'
    sign={'up':1,'down':-1,'enter':0,'exit':0}[kind]
    p=float(t*t*(2-t))
    if out:p=float(t*t*(2-t))
    walk=(6.6 if enter else 7.05 if out else 3.55)*p
    phase=walk*math.pi/(.55 if sign else .76)
    sway=.052*math.sin(phase)
    eye=1.55+.043*math.sin(2*phase)
    slope=.41*sign
    pitch=({1:-.19,-1:.80,0:.095}[sign]+.014*math.sin(phase))
    if out:pitch=.025-.07*p
    # Use vertical FOV as the reference for the entrance and interior.
    if enter:x=x*(w/h)*(1.22/2.08)/1.75
    ray=y+pitch
    # World coordinates use forward distance z, lateral x and elevation.
    # Intersect the horizontal treads and vertical risers in front-to-back order.
    z0=walk
    wall=(1.85-np.sign(x)*sway)/np.maximum(.0001,abs(x))
    ceiling=(eye-3.85)/np.minimum(-.0001,ray+slope)
    d=np.minimum(wall,ceiling)
    face=np.where(wall<ceiling,1,2)
    if sign:
        for n in range(int(z0/.55),int(z0/.55)+32):
            start=n*.55-z0
            level=slope*(start+.275)
            dist=(eye-level)/np.where(abs(ray)<.00001,.00001,ray)
            hit=(dist>max(0,start))&(dist<start+.55)&(dist<d)
            d[hit]=dist[hit];face[hit]=3
            yr=eye-ray*start
            hit=(start>0)&(start<d)&(abs(yr-slope*start)<.275*abs(slope)+1e-6)
            d[hit]=start;face[hit]=4
    else:
        dist=eye/np.maximum(.0001,ray)
        hit=dist<d
        d[hit]=dist[hit];face[hit]=3
    # Stone arches have a separate depth plane and a curved aperture.
    portals=[1.65,4.95,8.25,11.55,14.85,18.15] if not out else [1.65,4.95,6.55]
    archr=np.zeros_like(d)
    for z in portals:
        a=z-z0
        if a<=0:continue
        r=np.hypot(x*a+sway,np.maximum(0,eye-(ray+slope)*a-1.86))
        hit=(a<d)&(r>1.43)
        d[hit]=a;face[hit]=5;archr[hit]=r[hit]
    X=sway+x*d
    Z=z0+d
    Y=eye-ray*d-slope*d
    floor=face==3
    arch=face==5
    step=face==4
    u=np.where(face==1,Z,X)
    v=np.where(floor|(face==2),Z,Y)
    row=np.floor(v/.39)
    U=u/.81+row%2*.5
    V=v/.39
    U=np.where(arch&(Y>1.86),np.arctan2(X,np.maximum(0,Y-1.86))*6+.5,U)
    V=np.where(arch&(Y>1.86),(archr-1.43)*2.65,V)
    if sign:
        U=np.where(floor|step,X/1.15+np.floor(Z/.55)%2*.5,U)
        V=np.where(floor,Z/.55,V)
        V=np.where(step,.5+Y/.2255,V)
    block=noise(np.floor(U),np.floor(V))
    grain=noise(np.floor(u*39),np.floor(v*48))
    seam=(U%1<.038)|(V%1<.065)
    edge=(V%1<.15)&~seam
    l=(.58+.36*block+.13*grain)*np.where(seam,.26,np.where(edge,1.45,1))
    l*=np.where(floor,1.32,np.where(step,.58,1))
    rim=arch&(archr<1.53)
    l[rim]*=1.8
    ch=np.where(grain>.76,'+',np.where(block>.6,':','.'))
    ch[edge]='_';ch[seam]=' ';ch[(U%1<.09)&~seam]='|'
    ch[arch&~seam]='#';ch[rim]='='
    ch[floor&~seam]='-'
    if sign:
        # In descent the near edge is the high end of each tread.
        lip=floor&((V%1<.26) if sign==1 else (V%1>.79))
        l[lip]=2.12;ch[lip]='_'
        ch[step&~seam]=':'
        ledge=(step|floor)&(abs(X)>1.25)
        l[ledge]*=.55
        trim=(step|floor)&(abs(abs(X)-1.26)<.038)
        l[trim]=2.25
        ch[trim]=np.where(X[trim]>0,'\\','/')
        if sign<0:
            l[floor&(V%1<.17)]*=.32
        else:
            l[step]*=1.32
            l[step&(V%1<.22)]*=.38
            nose=step&(V%1>.74)
            l[nose]=1.9
            ch[nose]='=' 
    base=l[...,None]*np.array([67,99,119])
    fog=np.exp(-d*.18)
    light=base*(.22+fog[...,None]*.94)
    light+=((1-fog)**3)[...,None]*[1,57,58]
    if sign:
        light+=np.exp(-((x/.47)**2+(y/.36)**2))[...,None]*[0,27,31]
    if sign>0:
        light+=np.exp(-((x/.37)**2+((y+.23)/.18)**2))[...,None]*[128,65,19]
    elif sign<0:
        light*=.56+.44*smooth((y+.44)*2.3)[...,None]
    bg=light*.34+[1,4,9]
    fg=light*1.32
    # Flickering sconces and their light pools are fixed in world space.
    for index,z in enumerate(portals):
        a=z-.26-z0
        if a<.12:continue
        for side in (-1,1):
            dx=x*a+sway-side*1.61
            dy=(ray+slope)*a+1.74-eye
            flicker=math.sin(46*t+index*13+side)
            power=(.9+.09*flicker)
            heat=np.exp(-1.65*np.sqrt((X-side*1.6)**2+(Y-1.74)**2+(Z-z+.26)**2))*power
            halo=np.exp(-5*np.hypot(dx,dy))*power*(a<d+.4)
            fg+=(l*heat+halo)[...,None]*[330,141,28]
            bg+=(heat*.61+halo)[...,None]*[200,73,10]
            visible=a<d+.21
            bracket=(abs(dx)<.042+.08*(dy<.17))&(dy>.04)&(dy<.54)&visible
            ch[bracket]='|';fg[bracket]=[173,114,62];bg[bracket]=[26,17,14]
            flame=(abs(dx+.035*np.sin(19*dy+t*38))<.12+.25*dy)&(dy<.06)&(dy>-.34-.06*flicker)&visible
            ch[flame]='*';fg[flame]=[255,238,121];bg[flame]=[241,92,9]
            core=flame&(dy>-.16)&(abs(dx)<.067)
            ch[core]='@';fg[core]=[255,255,212];bg[core]=[255,186,42]
    if out:
        far=6.55-z0
        outside=d>=far
        sky,sf,sb=outdoors(x,ray,p)
        ch[outside]=sky[outside];fg[outside]=sf[outside];bg[outside]=sb[outside]
        sun=np.hypot(x-.13,ray+.185)
        bloom=np.exp(-sun*2.9)*(.32+0.74*math.exp(-((p-.84)/.12)**2))
        shaft=(.5+.5*np.sin(22*np.arctan2(ray+.185,x-.13)+t))**4
        scatter=bloom*(.62+.45*shaft)*smooth((Z-1)/5)
        fg+=scatter[...,None]*SKY
        bg+=scatter[...,None]*SKY
    if not out:
        shade=1-.28*(x*x+y*y)
        fg*=shade[...,None];bg*=shade[...,None]
    for k in range(34):
        i=int((.5+.5*math.sin(k*91.3+t*.4))*(w-1))
        j=int(((.61*k-.18*t)%1)*h)
        if d[j,i]>1.5:
            ch[j,i]='+' if k%9==1 else '.'
            fg[j,i]=[243,186,96] if k%3 else [108,215,209]
    glyph=ch.astype('S1').view(np.uint8)
    if enter and t<.54:
        # Project the real lobby masonry in front of the passage. The central
        # opening reveals the moving corridor before the jambs leave the view.
        art=facade(w,h)
        q=float(smooth((t-.04)/.52))
        scale=1-q
        span=entrance.facade_width(h)
        offset=(np.arange(w)+.5-w/2)*scale+sway*.12*span
        xx=.5+offset/span
        yy=.5+(y/1.22)*scale+.09*q+(eye-1.55)*.14
        ix=np.clip((offset+w/2).astype(int),0,w-1)
        iy=np.clip((yy*h).astype(int),0,h-1)
        radius=np.hypot(xx-.5,np.minimum(yy-.43,0))
        boundary=.228-.10*np.maximum(0,yy-.76)
        opening=(radius<boundary)&(yy<.88)&(yy>.215)
        alpha=np.where(opening,smooth((t-.11)/.23),smooth((t-.4)/.13))
        glyph=np.where(alpha<.53,art[0][iy,ix],glyph)
        fg=fg*alpha[...,None]+art[1][iy,ix]*(1-alpha[...,None])
        bg=bg*alpha[...,None]+art[2][iy,ix]*(1-alpha[...,None])
    fade=1 if enter else .24+.76*float(smooth(t/.16))
    if not out:fade*=1-.94*float(smooth((t-.81)/.19))
    else:
        white=float(smooth((t-.93)/.07))
        fg=fg*(1-white)+SKY*white
        bg=bg*(1-white)+SKY*white
    return glyph,np.clip(fg*fade,0,255).astype('u1'),np.clip(bg*fade,0,255).astype('u1')


@lru_cache(8192)
def _ink(code):
    return f'\033[38;2;{code>>16};{code>>8&255};{code&255}m'

@lru_cache(8192)
def _paper(code):
    return f'\033[48;2;{code>>16};{code>>8&255};{code&255}m'

def ansi(planes,top,left):
    chars,fg,bg=planes
    def pack(colors):
        a=(colors&248).astype(np.uint32)
        return (a[:,:,0]<<16)|(a[:,:,1]<<8)|a[:,:,2]
    result=[]
    ink=paper=-1
    for j,(row,front,back) in enumerate(zip(chars.tolist(),pack(fg).tolist(),pack(bg).tolist())):
        result.append(f'\033[{top+j};{left}H')
        for c,a,b in zip(row,front,back):
            if b!=paper:
                paper=b
                result.append(_paper(b))
            if a!=ink and c!=32:
                ink=a
                result.append(_ink(a))
            result.append(chr(c))
    return ''.join(result)

def show(kind,cols,rows,send):
    if os.getenv('DCSS_NO_TRANSITIONS')=='1':return
    w,h=min(cols,235),min(rows,64)
    left,top=1+(cols-w)//2,1+(rows-h)//2
    seconds=DURATION[kind]
    send('\033[0m\033[2J\033[H')
    start=time.monotonic()
    t=0.
    while True:
        send(ansi(frame(kind,t,w,h),top,left))
        if t>=1:break
        deadline=start+(int(t*seconds*20+.001)+1)/20
        time.sleep(max(0,deadline-time.monotonic()))
        t=min(1.,(time.monotonic()-start)/seconds)
    send('\033[0m\033[2J\033[H')
