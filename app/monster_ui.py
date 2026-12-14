"""Display-only controls for the current visible hostile actors."""
from dashboard import at, GOLD, PAPER, RAIL, HOT, AQUA, PALE, MUTED
from wcwidth import wcswidth
import entities as ent
import english

def location(g,p):
    dx,dy=p[0]-g.x,p[1]-g.y
    if getattr(g,'english',False):
        return ('S' if dy>0 else 'N' if dy<0 else '')+('E' if dx>0 else 'W' if dx<0 else '')+str(max(abs(dx),abs(dy)))
    direction=('东' if dx>0 else '西' if dx<0 else '')+('南' if dy>0 else '北' if dy<0 else '')
    return direction+str(max(abs(dx),abs(dy)))+'格'

def key(p):
    return f'mob:{p[0]},{p[1]}'

class Inspector:
    def __init__(self):
        self.selected=None
        self.page=0
        self.pages=[]

    def route(self,k,g):
        if self.selected is not None:
            if k in ('\x1b','\r','mob-close'):self.selected=None
            return True
        if k in ('mob-next','mob-prev'):
            self.page=(self.page+(1 if k=='mob-next' else -1))%max(1,len(self.pages))
            return True
        if k.startswith('mob:'):
            self.selected=next((p for p in g.mobs if key(p)==k),None)
            return True
        return False

    def roster(self,g,dash,x,y,width):
        self.pages=[]
        if not g.mobs:
            self.page=0
            return ''
        room=width-14
        used=0
        for p in sorted(g.mobs,key=lambda p:(max(abs(p[0]-g.x),abs(p[1]-g.y)),p)):
            name=ent.species[g.actors[p]][0] if dash.english else ent.actor_label(g.actors[p])
            suffix=' '+location(g,p)
            while wcswidth(name+suffix)>room-2:name=name[:-1]
            label=name+suffix
            size=wcswidth(label)+2
            if not self.pages or used+size>room:
                self.pages.append([])
                used=0
            self.pages[-1].append((p,label,size))
            used+=size+1
        self.page=min(self.page,len(self.pages)-1)
        out=at(x,y,'Foes' if dash.english else '敌人',GOLD,width=width)
        i=x+5
        for p,label,size in self.pages[self.page]:
            out+=dash.button(i,y,size,key(p),label)
            i+=size+1
        if len(self.pages)>1:
            out+=dash.button(x+width-8,y,3,'mob-prev','<')+dash.button(x+width-4,y,3,'mob-next','>')
        return out+'\033[0m'

    def bars(self,g,dash,left,top,cells):
        # The scene is delta-painted. Invalidate exactly the overlaid cells
        # so moving labels leave no trail on stationary walls.
        h,w=cells.shape
        out=[]
        for p,x,y,size in g.combat.bar_boxes(w,h):
            if p not in g.mobs:continue
            kind,hp=g.combat.vitals[p]
            if kind!=g.actors[p]:continue
            states=g.conditions.get(p,[])
            if not states or states[0] not in ent.wounds:continue
            injury=ent.wounds.index(states[0])
            fill=6-injury
            tone=('ed795f','ed795f','ff9856','ffa54a','ff604b','ff4050')[injury]
            digits=str(hp).center(size-9)
            cells[y,x:x+size]=0
            x+=left-1
            y+=top-1
            dash.hits.append((x,y,size,key(p)))
            hot=dash.hit()==key(p)
            out.extend([at(x,y,'[i]',GOLD if hot else AQUA,HOT if hot else PAPER),
                        at(x+3,y,' '*fill,tone,tone),
                        at(x+3+fill,y,' '*(6-fill),MUTED,'462f39'),
                        at(x+9,y,digits,PALE,HOT if hot else PAPER)])
        return ''.join(out)+'\033[0m'

    def card(self,g,dash,cols,rows):
        dash.hits.clear()
        p=self.selected
        x,y=(cols-64)//2,(rows-15)//2
        out=[at(x,y+j,'',bg=RAIL if j in (0,14) else PAPER,width=64) for j in range(15)]
        def line(row,text,tone=PALE):
            out.append(at(x+3,y+row,english.text(text) if dash.english else text,tone,width=58))
        name=ent.species[g.actors[p]][0] if dash.english else ent.actor_label(g.actors[p])
        line(1,name if dash.english else name+'    /    '+ent.species[g.actors[p]][0],GOLD)
        line(2,'─'*58,MUTED)
        threat,fire,cold,poison=g.resists[p]
        level=('轻微','较低','危险','极其危险')[threat]
        line(3,f'敌对    {location(g,p)}    位置 ({p[0]-1},{p[1]-1})    威胁  {level}')
        vitals=g.combat.vitals.get(p)
        hp=str(vitals[1]) if vitals and vitals[0]==g.actors[p] else '未知'
        states=g.conditions.get(p,[])
        if dash.english:states=[ent.status_en.get(s,s) for s in states]
        line(5,'剩余生命  '+hp+' HP     '+(states[0] if states else '伤势未知'),'ff997b')
        effects=list(dict.fromkeys(states[1:]))
        if p in g.asleep and '睡眠' not in effects:effects.append('睡眠')
        lines=['状态  ']
        for effect in effects or ['未见特殊状态']:
            if wcswidth(lines[-1]+effect)>55:lines.append('      ')
            lines[-1]+=effect+'   '
        for i,text in enumerate(lines[:2]):line(6+i,text,AQUA)
        ac,ev=g.defences[p]
        line(8,'护甲  '+('+'*ac or '—')+'      闪避  '+('+'*ev or '—'))
        grades=('weak','normal','+','++','+++') if dash.english else ('弱点','普通','+','++','+++')
        line(9,f'火焰  {grades[fire]}      寒冷  {grades[cold]}      毒素  {grades[poison]}')
        line(11,'血条按原版伤势分六档，数字为当前生命值。',MUTED)
        out.append(dash.button(x+22,y+13,20,'mob-close','关闭 (Esc)'))
        return ''.join(out)+'\033[0m'
