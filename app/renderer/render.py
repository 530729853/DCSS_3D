"""First-person materials and scenery, sharing the estate DDA and terminal compositor."""
from math import pi,cos,sin
import numpy as np
import plans as m
from plans import e,ART,color
import atlas
import hand_art

FLUIDS={k:color(v) for k,v in dict(sea='28cbef',water='459cce',lava='ff5912',acid='91e834',
    void='875cff',blood='eb2556',marsh='729858',honey='ffb532',frost='8edcff').items()}

# Keep the arrowhead distinct when ordinary projection leaves only 3 rows.
STAIR_DOWN=(e.sprite(['  ###  ','\\ ### /',' \\###/ ','  \\V/  ','   V   ']),
            e.sprite(['   ###   ','   ###   ','\\\\ ### //',' \\\\###// ','  \\\\V//  ','    V    ']))
_FLIP=np.frombuffer(bytes.maketrans(b'V/\\',b'^\\/'),dtype=np.uint8)
STAIR_UP=tuple(_FLIP[s[::-1]] for s in STAIR_DOWN)

def scene(state,w,h,t,sway=0.):
    p=m.place
    soft=p.name in ('蜘蛛巢穴','精灵大厅','巫师实验室','几何城堡')
    base,light=m.base,m.accent
    px,py,d=state
    px+=.5;py+=.5
    fx,fy=cos(d*pi/4),sin(d*pi/4)
    f=min(w*.495,h*1.69)
    u=(np.arange(w)+.5-w/2)/f
    dx,dy=fx-fy*u,fy+fx*u
    dist,side,ix,iy,diagonal=e.cast(px,py,dx,dy)
    Y,X=np.mgrid[:h,:w]
    mid=h*.425
    v=(Y+.5-mid)*2/f
    depth=np.minimum(np.where(v>0,.64,1.07)/np.maximum(abs(v),1e-8),dist)
    wall=depth==dist
    floor=(~wall)&(v>0)
    ceil=~(wall|floor)
    x=px+depth*dx;y=py+depth*dy
    z=.64-v*depth
    s=np.where(diagonal!=0,(x-diagonal*y)*.707,np.where(side,y,x))
    mat=p.wall
    g=p.floor
    gate=e.CLOSED[iy,ix]
    rows=z*(6 if mat in ('brick','book') else 4)
    cols=s*2+.5*(np.floor(rows)%2)
    a,b=cols%1,rows%1
    n=np.cos(np.floor(cols)*14+np.floor(rows)*39)
    bands=np.sin(19*s+4*np.sin(z*8))
    br=.72+.16*n+.09*bands
    br[(a<.06)|(b<.09)]=.21
    br[b>.9]*=1.28
    if mat in ('rock','ice','moss','basalt','flesh','slime'):
        veins=np.sin(12*s+np.sin(12*z)*2)+np.cos(s*6+z*12)
        br=.68+.21*veins+.11*bands
        if mat in ('slime','flesh'):br+=.28*np.sin(5*s+7*z+t)
    elif mat in ('glass','marble','window','tank'):
        br=.65+.17*bands+.25*np.sin(13*(z+s)+bands)
        br[(s%1<.08)|(z%1<.06)]=.25
    elif mat in ('bars','wood','metal','sewer'):
        br=.28+.53*((s*6)%1<.48)+.11*bands
        br[(z*2)%1<.12]=1.08
    elif mat=='scale':br=.66+.28*np.cos(5*abs(a-.5)+6*b)
    tiles=np.minimum((x*1.3)%1,(y*1.7)%1)
    lightfall=np.exp(-.073*np.maximum(depth-1,0))
    bright=np.where(wall,br*np.where(side,.72,1.),np.where(floor,
        .44+.17*np.cos(np.floor(x*1.3)+np.floor(y*1.7)*67)+.065*bands,.18+.1*n))
    bright[floor&(tiles<.08)&(depth<6)]*=.27
    bright*=lightfall
    rgb=bright[...,None]*base+(.44/(.6+depth**2))[...,None]*light
    rgb+=(1-lightfall[...,None])*base*.18
    chars=e.RAMP[np.clip((bright*12).astype(int),0,14)]
    def draw(mask,ch,c):
        chars[mask]=ord(ch)
        rgb[mask]=c
    panel=wall&~gate
    if mat in ('book','bars','wood','metal','sewer','tank','window','glass'):
        draw(panel&((s*5)%1<.21),'|',base*.9)
        draw(panel&((z*2.4)%1<.12),'=',light*.66)
    if mat=='book':
        books=panel&((z*2.4)%1>.16)
        chars[books]=np.array(list(b'|!i#|lI'))[np.floor(s[books]*13+z[books]*.05).astype(int)%7]
        rgb[books]=np.where((np.floor(s[books]*13)%3==0)[:,None],base,light*.77)
    if mat in ('tank','window','glass','rune','web','bone','flesh','scale','ice','slime','basalt'):
        pattern={
            'tank':('~',np.sin(9*z+4*s+t)>.83),'window':('*',abs(np.cos(s*7)+np.sin(6*z))<.24),
            'glass':('/',(s+z)%.62<.06),'rune':('+',np.cos(12*s)*np.cos(10*z)>.74),
            'web':('X',np.abs(np.sin(6*s)*np.sin(6*z))<.12),'bone':('o',(a<.33)&(b>.28)&(b<.72)),
            'flesh':('~',bands>.87),'scale':('v',abs(abs(a-.5)-b)<.12),
            'ice':('/',bands>.92),'slime':('o',bands>.93),'basalt':(':',bands>.98)}
        ch,mask=pattern[mat]
        draw(panel&mask,ch,light*.87)
    if mat not in ('sky','void','tank','slime','ice'):
        lamps=panel&((ix+iy*3)%5==1)
        glow=lamps*np.exp(-((s%1-.5)**2+(z-.84)**2)*13)
        rgb+=glow[...,None]*light*((.48+.02*sin(4*t)) if soft else (.73+.09*sin(11*t)))
        draw(lamps&(abs(s%1-.5)<.1)&(abs(z-.84)<.12),'@',light*1.6)
    draw(wall&gate,'|',[166,99,50])
    draw(wall&gate&((z*2)%1<.12),'=',light)
    draw(wall&gate&(abs(s%1-.68)<.07)&(abs(z-.55)<.08),'O',[255,211,93])
    # Floor markings stay fixed in world space.
    lateral=abs(x-19.5)
    radius=np.hypot(x-19.5,y-21.5)
    if m.world is not None:
        from world import surfaces
        local_soft=surfaces(m.world,chars,rgb,wall,floor,gate,ix,iy,x,y,s,z,depth,t)
    elif g in FLUIDS:
        width={'sea':.94,'lava':1.2,'honey':.88,'water':1.12,'void':1.1}.get(g,.72)
        if p.layout in ('marsh','pools','cave','rift','shards'):
            width+=.52*np.sin(y*1.3)+.18*np.sin(x*3)
        if p.layout in ('coast','marsh','island','pools','crater','grove'):
            width=np.maximum(0,width+.6*np.sin(y*1.8)-.72)
        wet=floor&(lateral>width)
        if mat=='tank':wet=floor&(lateral>1.65)
        if g=='frost':wet=floor
        wave=np.sin(14*y+3*np.sin(5*x+t)+t*2)+.37*np.sin(7*x+y*3-t)
        chars[wet]=np.where(wave[wet]>.68,126,np.where(wave[wet]<-.65,46,45))
        rgb[wet]=FLUIDS[g]*(.52+.26*wave[wet,None])*lightfall[wet,None]
        if g in ('lava','acid','blood','void','honey'):
            rgb[wet]*=1.55
            draw(wet&(wave>1.27),'*',light*1.3)
        draw(floor&(abs(lateral-width)<.065),'=',light*.85)
    elif g=='track':
        draw(floor&(lateral<1.6)&((y*2)%1<.3),'=',[144,90,50])
        draw(floor&(abs(lateral-.88)<.086),'#',base*1.6)
    elif g in ('rug','zig'):
        rug=floor&(lateral<1.65)
        rgb[rug]=light*.52
        trim=abs(lateral-1.45)<.09 if g=='rug' else abs(lateral-abs(y%2-1))<.13
        draw(rug&trim,'+',light*1.3)
    elif soft and g in ('star','web'):
        # Fade the tracery as it approaches the camera or becomes sub-cell.
        web=g=='web'
        angle=np.arctan2(y-21.5,x-19.5)
        rays=abs(np.sin((7 if web else 6)*angle))*radius
        rings=abs((radius+.65)%1.3-.65) if web else abs(radius%2-.9)
        weight=np.clip(1-np.minimum(rays,rings)/.14,0,1)
        weight*=np.clip((depth-1.1)/2,0,1)*np.clip((10-depth)/4,0,1)
        trace=floor&(weight>.06)
        chars[trace]=ord('x' if web else '*')
        rgb[trace]=rgb[trace]*.72+weight[trace,None]*light*.56
    elif g=='star':
        draw(floor&((abs(radius%2-.9)<.065)|(abs(np.sin(6*np.arctan2(y-21.5,x-19.5)))<.052)),'*',light)
    elif g=='web':
        draw(floor&(abs(np.sin(10*np.arctan2(y-21.5,x-19.5))*np.sin(5*radius))<.13),'x',base*1.4)
    elif g=='grass':
        draw(floor&(lateral>1.12)&(np.sin(27*x+4*np.sin(12*y))>.26),'"',[114,185,78])
    elif g in ('sand','salt'):
        rgb[floor]=([226,188,119] if g=='sand' else [200,222,235])*(.63+.19*bands[floor,None])*lightfall[floor,None]
    e.outline(chars,rgb,wall,floor,side,diagonal,ix,iy,dist,mid,f)
    if mat in ('sky','void'):
        horizon=np.arctan2(dy,dx)
        elev=-v
        sky=ceil|(wall&(dist>6)&(elev>.018+.018*np.cos(12*horizon)))
        dark=mat=='void' or g=='lava'
        chars[sky]=32
        rgb[sky]=0
        stars=np.sin(np.floor(horizon*98)*71+np.floor(elev*82)*37)*np.cos(np.floor(horizon*173)*12)
        draw(sky&(stars>.967),'*' if dark else '.',light*.92)
        if not dark:
            cloud=np.sin(horizon*17+np.sin(elev*21)+t*.09)+np.cos(elev*38+horizon*5)
            draw(sky&(cloud>1.12),'~',base*.74)
        sun=sky&(((horizon+1.23)**2+(elev-.26)**2)<.004)
        draw(sun,'@',light*1.45)
    # Billboard decorations are scenery only. Draw in view-depth order.
    sprites=[]
    live=getattr(m.world,'live',None)
    combat=getattr(live,'combat',None)
    spell=getattr(live,'spell_fx',None)
    anchors={}
    heads={}
    objects=m.props
    if live:
        objects=m.props.copy()
        objects.update({pos:('feat:'+kind,1.) for pos,kind in live.traps.items()})
        objects.update({pos:('loot:'+live.goods.get(pos,ch),1.) for pos,ch in live.loot.items()})
        actors=spell.actors(live,t) if spell else live.actors
        objects.update({pos:('actor:'+str(kind),1.) for pos,kind in actors.items()})
        for (ox,oy),kind in live.clouds.items():
            ax,ay=ox+.5-px,oy+.5-py
            dd=ax*fx+ay*fy
            if dd>.42:sprites.append((dd-.06,ay*fx-ax*fy,'cloud:'+kind,1.,ox,oy))
    for (ox,oy),(key,scale) in objects.items():
        ax,ay=ox+.5-px,oy+.5-py
        dist0=ax*fx+ay*fy
        if .42<dist0<17 and (m.world is None or abs(ay*fx-ax*fy)<w*.5*dist0/f+2):
            sprites.append((dist0,ay*fx-ax*fy,key,scale,ox,oy))
    for dd,offset,key,scale,ox,oy in sorted(sprites,reverse=True):
        k=f/dd
        cx=w*.5+offset*k
        mob=key.startswith('actor:')
        typed=':' in key
        lift=0
        far_stair=False
        if typed:
            art,tone,ht,wd,kind=atlas.model(key)
            sh=max(3,round(k*ht))
            sw=max(5,round(k*wd))
            far_stair=kind in ('up','down') and sh<6
            if far_stair:
                # An enlarged silhouette must not peek around a wall.
                if not 0<=cx<w or dist[int(cx)]<dd-.05:continue
                art=(STAIR_UP if kind=='up' else STAIR_DOWN)[int(h>=38)]
                sh,sw=art.shape
                lift=1
            if mob:
                sleeping=(ox,oy) in live.asleep
                flags=atlas.db.species[actors[ox,oy]][5]
                # Reserve the upper extent of the animation, independent of phase.
                peak_h,peak_lift=sh,0
                if not sleeping and 'stationary' not in flags:
                    if 'flies' in flags:
                        peak_lift=round(k*(.17+.039))
                        lift=round(k*(.17+.039*sin(t*4+ox)))
                    else:
                        peak_h+=round(.017*k)
                        sh=max(3,sh+round(.017*k*sin(t*4+ox)))
                scale_limit=min(1.,h*.95/(peak_h+peak_lift),w*.86/sw)
                peak_h,peak_lift=round(peak_h*scale_limit),round(peak_lift*scale_limit)
                bar_y=max(0,min(h-peak_h,round(mid+.32*k)-peak_h-peak_lift))
                if sh<=4 and kind in e.FAR:art=e.FAR[kind]
            elif kind=='cloud':lift=round(k*(.18+.045*sin(1.7*t+oy)))
            if mob and (sh+lift>h*.95 or sw>w*.86):
                ratio=min(h*.95/(sh+lift),w*.86/sw)
                sh,sw,lift=round(sh*ratio),round(sw*ratio),round(lift*ratio)
        else:
            art=ART[key]
            sh=max(3,round(k*.59*scale))
            sw=max(3,round(sh*np.clip(art.shape[1]/art.shape[0],.65,2.5)))
        x0=round(cx-sw/2);y0=round(mid+.32*k)-sh-lift
        if mob:y0=max(0,min(h-sh,y0))
        i,j=max(0,x0),min(w,x0+sw)
        l,r=max(0,y0),min(h,y0+sh)
        if i>=j or l>=r:continue
        ys=np.rint(np.linspace(0,len(art)-1,sh)).astype(int)[l-y0:r-y0]
        xs=np.rint(np.linspace(0,art.shape[1]-1,sw)).astype(int)[i-x0:j-x0]
        pic=art[np.ix_(ys,xs)]
        if typed and (sh<art.shape[0] or sw<art.shape[1]):
            # Retain fine outlines when projecting a large silhouette to a few cells.
            sy,sx=np.where(art!=32)
            py0=np.rint(sy*(sh-1)/max(1,len(art)-1)).astype(int)+y0-l
            px0=np.rint(sx*(sw-1)/max(1,art.shape[1]-1)).astype(int)+x0-i
            ok=(py0>=0)&(py0<r-l)&(px0>=0)&(px0<j-i)
            pic[py0[ok],px0[ok]]=art[sy[ok],sx[ok]]
        if mob:
            pic[pic==64]=35
            ey,ex=np.where(art==64)
            ey=np.rint(ey*(sh-1)/(art.shape[0]-1)).astype(int)+y0-l
            ex=np.rint(ex*(sw-1)/(art.shape[1]-1)).astype(int)+x0-i
            ok=(ey>=0)&(ey<r-l)&(ex>=0)&(ex<j-i)
            pic[ey[ok],ex[ok]]=45 if sleeping else 64
        box=np.s_[l:r,i:j]
        if far_stair:
            # A distant corridor may be only two rows high. The marker may
            # overlap its ceiling, but never a nearer wall or closed door.
            visible=dist[i:j]>=dd-.05
            mask=(pic!=32)&visible
        else:
            mask=(pic!=32)&(depth[box]>=dd-.05)
        if mob and combat and mask.any():
            anchors[ox,oy]=(round(cx),y0+sh*.22)
            if (ox,oy) in combat.vitals:
                heads[ox,oy]=(box,mask,dd,(round(cx),bar_y))
        c=light if key==p.main else base*1.26
        if m.world is not None:
            c=m.world.glow[oy,ox]
            if key=='up':c=np.array([255,195,77])
            if key=='down':c=np.array([71,228,248])
        if key in ('tree','fern','palm','cypress','reed','vine','bush'):c=np.array([118,201,86])
        if key in ('briar','withered'):c=np.array([172,139,79])
        if key in ('beam','crate','cart','barrel','desk','book'):c=np.array([200,138,80])
        if key=='sail':c=np.array([255,230,166])
        if typed:c=tone
        colors=c*(.85+.16*np.cos(xs*.67))[None,:,None]*np.where(pic==35,.72,1.12)[...,None]
        colors[pic==64]=light*1.65
        colors[pic==37]=[145,86,54]
        colors[pic==42]=[244,245,178]
        if mob:
            colors[pic==64]=[145,232,192] if (ox,oy) in live.neutral else [255,74,46]
            colors[pic==118]=[255,225,155]
            if sleeping:
                colors*=.74
                u0=round(cx)
                if l>0 and 0<=u0<w and depth[l-1,u0]>=dd-.05:
                    chars[l-1,u0]=122;rgb[l-1,u0]=[117,215,255]
        if mob and combat:
            flash=combat.flash((ox,oy),t)
            if flash:colors=colors*(1-.65*flash)+np.array([245,88,38])*flash
        if typed and kind=='cloud':colors=.6*colors+.4*rgb[box]
        chars[box][mask]=pic[mask]
        if far_stair:
            if not mask.any():continue
            # Keep the hue at range. Leave closer geometry and sprites untouched.
            ink=np.array([255,173,46] if kind=='up' else [43,222,255])
            colors[:]=ink*(1.65+.12*sin(3*t))
            colors[(pic==94)|(pic==86)]=[385,345,213] if kind=='up' else [210,365,395]
            rgb[box][visible&~mask]*=.32
            rgb[box][mask]=colors[mask]
        else:
            rgb[box][mask]=colors[mask]*max(.55,1.1-dd*.047)
        depth[box][mask]=dd
    e.open_frames(chars,rgb,depth,px,py,dx,dy,v,getattr(m.world,'padded',None))
    if combat:
        combat.heads={}
        for pos,(box,mask,dd,head) in reversed(heads.items()):
            # Other sprites can cover a monster after its initial depth test.
            if (mask & (depth[box]>=dd-.05)).any():
                combat.heads[pos]=head
    if m.world is not None:
        # A close wall can fill the whole screen. Limit very bright highlights.
        rgb*=1/(1+np.maximum(rgb.max(axis=2,keepdims=True)-148,0)/315)
    if soft or (m.world is not None and local_soft.any()):
        # Compress bright facets before bloom while preserving hue and dark detail.
        peak=rgb.max(axis=2,keepdims=True)
        gain=.98/(1+np.maximum(peak-100,0)/365)
        rgb*=gain if soft else np.where(local_soft[...,None],gain,1.)
    rgb*=np.clip(1.09-.87*((X/w-.5)**2+(Y/h-.5)**2),.51,1)[...,None]
    lower=spell.lift(t) if spell else 0.
    if hasattr(live,'gear'):
        hand_art.draw(chars,rgb,t,sway,combat,lower,live.gear)
    else:
        e.rapier(chars,rgb,t,sway,combat.thrust(t) if combat else 0.,lower)
    if spell and spell.moving(t):spell.draw(chars,rgb,t,anchors)
    if combat and combat.moving(t):combat.overlay(chars,rgb,t,state,f,depth,anchors)
    return chars,rgb
