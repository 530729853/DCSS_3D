"""Procedural first-person ASCII equipment, in height-normalized character cells."""
from math import sin,cos,pi
from functools import lru_cache
import numpy as np
from held import AURAS

@lru_cache(None)
def tint(hexcode):
    return np.array(list(bytes.fromhex(hexcode)),float)

def draw(c,r,t,sway,combat,lower,g):
    if g.hidden:return
    h,w=c.shape
    scale=min(h/40,w/130)
    name,k=g.name,g.kind
    age=t-combat.swing if combat else 100.
    action=combat.thrust(t) if combat else 0.
    heavy=k=='great' or (g.both and k in ('mace','axe','flail'))
    if heavy and 0<age<.44:
        action=sin(pi*age/.44)**2
    if k=='knife' and combat:action=combat.thrust(combat.swing+age*1.24)
    a=action
    bob=.46*sin(t*2.55)+abs(sway)*.75+lower*14
    x=w*.826+scale*(sway*2+.42*sin(t*1.6))
    y=h+scale*(bob-7.2)
    angle=.45
    if k=='pole':angle=.36+.42*a;x-=w*.14*a;y-=scale*2*a
    elif k=='staff':angle=.19+.37*a;x-=w*.12*a;y-=scale*3*a
    elif k=='sling':angle=.18+.17*a;x-=w*.12*a;y+=scale*1.8*a
    elif k=='fist':x-=w*.28*a;y-=scale*(2+10*a)
    elif k in ('knife','sword') and name in ('dagger','rapier','quick blade','athame'):
        angle+=.12*a;x-=w*.18*a;y-=scale*5*a
    else:
        angle=(.32 if heavy else .41)+a*(.79 if heavy else .63)
        x-=w*.135*a;y-=scale*(4 if heavy else 3)*a
    if k=='whip':angle=.12+.5*a
    paired=g.both and k not in ('bow','cross','sling')
    def smooth(v):
        v=min(1.,max(0.,v))
        return v*v*(3-2*v)
    if paired:
        # The lower hand stays outside the first-person crop.
        peak=.21 if heavy else .18
        arc_time=smooth(age/peak)*(1-smooth((age-peak)/(.44-peak)))
        x=w*(.825-.308*arc_time)+scale*(sway*1.4+.32*sin(t*1.6))
        y=h*(.841-.161*arc_time)+scale*(bob-2.25*sin(pi*arc_time))
        angle=.235+arc_time*(.78 if k in ('pole','great','staff') else .94)
    gold=tint('f7c572' if g.quality<4 else 'fff0aa')
    wood=tint('c08044')
    cloth=tint('557492')
    hide=tint('c58150')
    steel=tint('b3d8ef')
    mat=g.material or ('gold' if name in ('eudemon blade','trishula','sacred scourge') else
                       'wood' if 'club' in name else 'silver' if g.quality>=4 else 'iron')
    metal=tint(dict(wood='cc894d',iron='a4c6e2',silver='daf5ff',gold='ffce71',bone='e6d5aa')[mat])
    aura=g.aura or ('void' if g.relic else '')
    glow=tint(AURAS[aura]) if aura else metal
    if aura:metal=.36*metal+.64*glow
    if g.relic:gold=tint('ffde81')
    def dot(u,v,ch,col,m=1.):
        i,j=round(u),round(v)
        if 0<=i<w and 0<=j<h:
            c[j,i]=ord(ch);r[j,i]=col*m
    def stroke(p,q,col,ch=None,m=1.):
        u,v=p;dx=q[0]-u;dy=q[1]-v
        count=max(1,round(max(abs(dx),abs(dy))*1.45))
        if not ch:ch='-' if abs(dx)>3*abs(dy) else '|' if abs(dx)<.55*abs(dy) else '\\' if dx*dy>0 else '/'
        for i in range(count+1):
            f=i/count
            dot(u+dx*f,v+dy*f,ch,col,m)
    def axis(s,z=0):
        return x+2*scale*(z*cos(angle)-s*sin(angle)),y-scale*(s*cos(angle)+z*sin(angle))
    def line(s,z,end,b,col,ch=None,m=1.):
        stroke(axis(s,z),axis(end,b),col,ch,m)
    def mark(s,z,ch,col,m=1.):dot(*axis(s,z),ch,col,m)
    def band(start,end,width,col,tip=0.,ridge=False):
        # Sample along the projected axis, with a dark bevel and moving reflection.
        n=max(2,round(abs(end-start)*scale*2.2))
        for i in range(n+1):
            f=i/n;s=start+(end-start)*f
            rad=width*min(1,(1-f)/tip) if tip else width
            shine=max(0,1-abs(f-.53-.28*sin(t*1.9))*12)
            stroke(axis(s,-rad),axis(s,rad),col,'#' if ridge else '=',.56+.25*shine)
            mark(s,rad,'\\' if angle>.25 else '|',col,.8)
            mark(s,-rad,'\\' if angle>.25 else '|',col,1.15+.4*shine)
            if ridge and rad*scale>.65:mark(s,0,'+',col,.96+.36*shine)
    def hand(u,v,side=1,openhand=False):
        size=scale*(1.17 if openhand else 1.)
        for j in range(max(0,round(v+size)),h):
            f=(j-v)/size
            travel=2.6 if side<0 else 1.25
            center=u+side*max(0,f-1.8)*travel*size
            rad=(3.4+.21*f)*size
            if paired:
                edge=w*(.89-.086*arc_time)
                fraction=max(0.,f-1.35)*size/max(1.,h-v-1.35*size)
                center=u+(edge-u)*fraction
                rad+=(abs(edge-u)/max(1.,h-v))*.72*size
            tone=gold if 2.6<=f<3.5 else cloth
            stroke((center-rad,j),(center+rad,j),tone,'=' if tone is gold else '%',.69)
            dot(center-rad,j,'\\' if side==1 else '/',tone,1.42)
            dot(center+rad,j,'\\' if side==1 else '/',tone,.84)
        for j in range(round(-2*size),round(2.5*size)+1):
            z=j/size
            radius=(3.95-.23*z*z)*size
            stroke((u-radius,v+j),(u+radius,v+j),hide,'#' if z<0 else '=',.65+.15*cos(3*z))
            dot(u-radius,v+j,'(',hide,1.35);dot(u+radius,v+j,')',hide,1.15)
        for i in (-3,-1,1,3):
            dot(u+i*size,v-1.65*size,'o' if openhand else 'n',gold,1.12)
        stroke((u-side*3*size,v-size),(u-side*.3*size,v+.6*size),hide,'%',1.6)
        stroke((u-3*size,v+2*size),(u+3*size,v+2*size),gold,'=',.94)
    if g.shield:
        tier=g.shield
        sx=.112*w+scale*sway;sy=h+scale*(bob-4-.9*tier+1.3*a)
        rad=(4.8+1.85*tier)*scale
        for j in range(max(0,int(sy-rad*1.35)),h):
            dy=(j-sy)/rad
            if tier==1:half=max(0,1-dy**2)**.5
            elif tier==2:half=max(0,min(1,1.14+dy*.2,1-.65*max(0,dy))) if dy>=-1.08 else 0
            else:half=min(1,1.35+dy*.55) if dy>=-1.29 else 0
            if half<=0:continue
            span=rad*1.65*half
            for i in range(max(0,round(sx-span)),round(sx+span)+1):
                dx=(i-sx)/(1.65*rad)
                edge=half-abs(dx)
                lum=.9+.24*dx-.25*dy
                if edge<.125 or (tier>1 and dy<(-.95 if tier==2 else -1.15)):dot(i,j,'#',gold,lum)
                elif abs(dx)<.085 or abs(dy)<.08:dot(i,j,'+',steel,lum)
                elif abs(abs(dx)-abs(dy)*.68)<.065:dot(i,j,'/' if dx*dy<0 else '\\',gold,.85)
                else:dot(i,j,'|' if i%4==0 else ':',cloth,lum*.86)
        for i in range(12):
            q=i*pi/6
            dot(sx+rad*.51*cos(q),sy+rad*.31*sin(q),'o',gold)
        dot(sx,sy,'@',steel,1.6)
    if k=='fist':
        hand(x,y,openhand=True)
        return
    size=.9 if name in ('dagger','hand axe','club','shortbow','short sword') else 1.09 if name in ('triple sword','giant club','giant spiked club','longbow','battleaxe',"executioner's axe") else 1.
    end=18*size
    if k in ('knife','sword','great'):
        end={'knife':12,'sword':20,'great':25}[k]*size
        width=.29 if name=='rapier' else {'knife':.81,'sword':1.05,'great':1.76}[k]
        band(-6 if paired else -3,3,.47,hide)
        band(3,end,width,metal,.23,True)
        if k=='great':
            for s in range(6,17,2):mark(s,0,'v',glow if aura else gold)
        guard=2.35 if k=='knife' else 4.4 if k=='great' else 3.35
        for sign in (-1,1):
            line(3,0,3.45,guard*sign,gold,'=')
            mark(3.45,guard*sign,'o',gold,1.3)
        mark(3,0,'@',glow,1.48);mark(end,0,'*',metal,1.55)
    elif k in ('axe','mace','flail','pole','staff'):
        end={'axe':16,'mace':15,'flail':13,'pole':26,'staff':25}[k]*size
        band(-7,end-2,.57 if not heavy else .85,wood)
        for z in (3,4,end-5,end-4):line(z,-.62,z,.62,gold,'=')
        if k=='axe':
            for sign in ([-1,1] if heavy else [-1]):
                for i in range(20):
                    f=i/19
                    s=end-7+f*8
                    edge=sign*(4.65+1.35*sin(pi*f))
                    line(s,sign*(1+abs(f-.54)*5),s,edge,metal,'#',.55+.45*f)
                    mark(s,edge,')' if sign>0 else '(',metal,1.45)
                line(end-3,0,end-3,sign*4.3,gold,'=')
            band(end-6,end,.78,steel);mark(end-3,0,'@',gold)
        elif k in ('mace','flail'):
            s,z=end-2,0
            if k=='flail':
                for i in range(10):
                    f=i/9
                    s=end-2-4.6*f+5*a*f;z=-6*f+.48*sin(t*2)*f
                    mark(s,z,'o' if i%2 else '8',steel)
            radius=3.65 if heavy else 2.7
            for j in range(-10,11):
                rad=radius*(1-(j/10)**2)**.5
                q=s+j*.12*radius
                line(q,z-rad,q,z+rad,metal,'#' if j%3 else '%',.8+j*.042)
            for i in range(8):
                q=i*pi/4
                mark(s+radius*1.24*cos(q),z+radius*sin(q),'*' if 'club' not in name else 'o',gold)
            mark(s,z,'@',gold)
        elif k=='pole':
            band(end-6,end,.98,metal,.75,True)
            if 'trident' in name or name=='trishula':
                for side in (-2,2):
                    line(end-6,0,end-5,side,gold)
                    line(end-5,side,end-1,side,metal)
                    mark(end-1,side,'^',steel)
            mark(end,0,'*',metal,1.44)
        else:
            if name=='staff':
                for i in range(22):
                    q=i*pi/11
                    mark(end-2+2.5*cos(q),2.3*sin(q),'o' if i%3==0 else '+',gold)
                for j in range(5):
                    line(end-3+j*.5,-1,end-3+j*.5,1,glow,'*',1+.36*sin(t*4))
                mark(end-2,0,'@',steel,1.5)
            else:band(end-5,end,.76,metal)
    elif k=='whip':
        end=19
        band(-3,5,.68,wood)
        prev=axis(5)
        for i in range(1,51):
            f=i/50
            u=5+13*sin(f*3)+4*f*a;z=-f*(9+2*a)+1.4*sin(6*f+t*2)*f
            q=axis(u,z)
            stroke(prev,q,gold if i%5==0 else hide)
            prev=q
        dot(*prev,'*',gold)
    elif k=='bow':
        # Mirrored right-edge crop. Camera motion and string animation have
        # separate curves so the silhouette settles before the return.
        lift=smooth(age/.27)*(1-smooth((age-.54)/.31))
        pull=smooth((age-.1)/.32)*(1-smooth((age-.49)/.07))
        x=w*(.808-.225*lift)+scale*(sway*1.5+.38*sin(1.6*t))
        y=h*(1.048-.368*lift)+scale*(bob+lower*7)
        end=h*(.808-.15*lift)*size/1.09
        def arc(f):
            bend=(.032+.058*lift+.029*pull)*f*f
            return (x+w*(bend-(.107-.051*lift)*f),y-end*f)
        top,bottom=arc(1),arc(-1)
        near=((top[0]+bottom[0])*.5+w*.203*pull,y+h*.206*pull)
        for sign in (-1,1):
            stroke(arc(sign),near,steel,None,.73+.29*pull)
            for i in range(56):
                f=sign*i/56
                u,v=arc(f);u1,v1=arc(f+sign/56)
                fat=max(1,round(scale*(1.75-abs(f))))
                trim=i in (6,7,10,35,36,50,51,55)
                stroke((u+fat,v),(u1+fat,v1),wood,'#',.7)
                stroke((u,v),(u1,v1),gold if trim else wood,'=' if trim else '#',1.25)
                stroke((u-fat,v),(u1-fat,v1),metal if trim else gold,None,1.05)
                if aura and i%7==2:dot(u,v,'*',glow,1.3+.45*sin(i+t*6))
            dot(*arc(sign),'o',gold,1.35)
        if .09<age<.52:
            joint=arc(.105)
            far=tuple(p+.16*(p-q) for p,q in zip(joint,near))
            stroke(far,near,wood,'-',.9)
            stroke((far[0],far[1]-1),(near[0],near[1]-1),metal,None,1.06)
            dot(far[0],far[1]-1,'<',steel,1.6)
        hand(x,y)
        if .08<age<.66:
            entry=smooth((age-.08)/.1)
            exit=smooth((age-.49)/.17)
            wrist_x=near[0] if age<.49 else x+w*(.322+.075*exit)
            wrist_y=near[1] if age<.49 else y+h*(.206+.21*exit)
            hand(wrist_x,wrist_y+(1-entry)*h*.19)
        if g.relic:
            for i,ch in enumerate('XoV*'):dot(*arc(.22+i*.065),ch,glow,1.65)
        return
    elif k=='cross':
        # A low, receding centre line. Project the far and near ends separately.
        x=w*(.554-.052*a)+scale*(sway*1.5+.4*sin(t*1.6))
        y=h*(.625-.108*a)+scale*bob
        span=scale*(25 if name=='hand cannon' else 34 if name=='triple crossbow' else 31)
        def project(f,z=0):
            return (x+scale*(25-20*a)*f+z*span*(1+.44*f),
                    y+scale*(17.8*f+z*(1.8-1.6*a)))
        if g.both:hand(*project(.56,-.14),-1)
        hand(*project(.78,.15))
        for sign in (-1,1):
            old=project(.19)
            for j in range(1,26):
                f=j/25
                q=project(.19-.15*sin(f*pi)+.24*f*f,sign*f)
                stroke((old[0],old[1]+1),(q[0],q[1]+1),wood,'#',.94)
                stroke(old,q,metal,'=' if j%6 else '#',1.13)
                if j in (8,20,24):dot(*q,'O',gold,1.35)
                if aura and j%5==1:dot(*q,'*',glow,1.4+.4*sin(j+t*7))
                old=q
            stroke(old,project(.72-.26*a),steel,'.')
            dot(*old,'@',gold,1.28)
        for j in range(1,56):
            f=j/48
            width=.072+.105*f
            stroke(project(f,-width),project(f,width),wood,'#',.73)
            for sign in (-1,1):
                dot(*project(f,sign*width),'\\' if a<.6 else '|',gold if j%13<3 else steel)
                dot(*project(f,sign*.048),'|',metal,.73)
            dot(*project(f),'+' if j%4 else 'o',glow if aura else gold,1.24)
        for z in (-.09,.09):dot(*project(.012,z),'Y',steel,1.4)
        if g.relic:
            for i,ch in enumerate('XoV*'):dot(*project(.36+.09*i),ch,gold,1.6)
        return
    elif k=='sling':
        end=11
        for side in (-1,1):
            old=axis(0)
            for i in range(1,22):
                f=i/21
                q=axis(end*f,side*2.45*sin(f*pi)+f*(1.6*sin(t*2)-3*a))
                stroke(old,q,gold if side<0 else hide)
                old=q
        for i in range(-2,3):stroke((old[0]-3*scale,old[1]+i*scale*.6),(old[0]+3*scale,old[1]+i*scale*.6),hide,'#')
        dot(*old,'@',steel)
    if aura or g.quality>=3:
        for i in range(12 if aura else 3):
            f=(i*.38197+t*(.63 if aura=='storm' else .34))%1
            s=4+(end-4)*f
            side=(-1 if i%2 else 1)
            z=side*(.55+1.65*f)
            if k=='whip':s=5+13*sin(f*3)+4*f*a;z=-9*f
            u,v=axis(s,z)
            if aura=='venom':v+=scale*5*f*f
            if aura=='fire':v-=scale*4*f;u+=sin(t*8+i)*scale
            if aura=='storm' and i%3==0:stroke((u,v),axis(s-2,z+side*1.2),glow,'~',1.4)
            dot(u,v,('*+.' if aura!='fire' else '^*:')[int(f*3)],glow,1.55-.68*f)
    if g.relic:
        for i,ch in enumerate('XoV*'):mark(5+i*1.65,0,ch,gold,1.3+.36*sin(t*5+i))
    hand(x,y)
