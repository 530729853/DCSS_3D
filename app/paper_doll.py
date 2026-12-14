"""Equipment slots from Crawl 0.35's character overview, including nonhuman layouts."""
import re,english
from dataclasses import dataclass
from wcwidth import wcswidth
import localize as zh
from lobby import GOLD,AQUA,MUTED,PALE,PAPER,RAIL,HOT

@dataclass(frozen=True)
class Slot:
    name:str
    state:str
    item:str=''
    letter:str=''

SLOTS={'helmet':'头部','cloak':'披风','gloves':'手套','boots':'足部','bardings':'马铠','barding':'马铠',
       'amulet':'项链','ring':'戒指','offhand':'副手','shield':'副手','weapon':'主手','armour':'身体',
       'body armour':'身体','gizmo':'装置','talisman':'护符','hat':'头部','body':'身体'}
NORMAL=['主手','副手','身体','头部','披风','手套','足部','项链','戒指','戒指']
COLORS={'已装备':AQUA,'空槽':'f2b867','占用':'b4a5d8','不可用':'8894a0','已融合':'bc9edb','受限':'af9ccd','其他':MUTED}

def parse(lines,worn=None,en=False):
    title=lines[0].split('Turns:')[0].split('(')[-1].lower()
    layout=NORMAL.copy()
    if 'octopode' in title:layout=['主手','副手','头部','项链']+['戒指']*8
    elif 'felid' in title:layout=['','项链','戒指','戒指']
    elif 'poltergeist' in title:layout=['主手','副手']+['护甲']*6+['项链','戒指','戒指']
    elif 'formicid' in title:layout=['主手','副手','身体','披风','手套','手套','足部','项链','戒指','戒指']
    elif 'troll' in title or 'spriggan' in title:layout=['主手','副手','身体','头部','披风','项链','戒指','戒指']
    elif 'coglin' in title:layout=layout[:7]+['装置']
    else:
        if any(x in title for x in ('naga','armataur','centaur')):layout[6]='马铠'
        if 'draconian' in title:layout.remove('身体')
        if 'tengu' in title:layout.remove('足部')
    slots=[]
    for j,row in enumerate(lines[5:24]):
        if re.match(r'^\s*[%@Aa]:',row):break
        raw=row[24:].strip()
        if not raw:continue
        label=layout[j] if j<len(layout) else '戒指'
        key=raw.lower().strip('()[] ')
        match=re.match(r'([a-zA-Z])\s+[-+)]\s+(.+)',raw)
        if match:
            letter,item=match.groups()
            if 'talisman' in item.lower() or 'bauble' in item.lower():label='护符'
            if 'ring of ' in item.lower():label='戒指'
            if 'amulet of ' in item.lower():label='项链'
            index,melded=(worn or {}).get(letter,(-1,False))
            if index>=0 and label!='护甲':
                known=['主手','副手','身体','头部','披风','手套','足部','项链','装置','护符'][index]
                if not (known=='足部' and label=='马铠'):label=known
            state='已融合' if melded or 'melded' in key else '已装备'
            item=re.sub(r'\s*\(melded\)','',item,flags=re.I)
            slots.append(Slot(label or '装备',state,item if en else zh.translate(item),letter))
        elif key.startswith('no ') or (j==0 and key.startswith('-')):
            name=SLOTS.get(key[3:],label) if key.startswith('no ') else '主手'
            slots.append(Slot('护甲' if label=='护甲' else name,'空槽'))
        elif 'occupied' in key:
            slots.append(Slot(SLOTS.get(key.split(' occupied')[0],label),'占用','已占用'))
        elif 'unavailable' in key or 'restricted' in key:
            slots.append(Slot(SLOTS.get(key.split()[0],label),'不可用' if 'unavailable' in key else '受限'))
        elif raw.startswith(('(','[','-')):
            slots.append(Slot(label or '装备','其他',raw if en else zh.translate(raw)))
    counts={}
    result=[]
    for s in slots:
        counts[s.name]=counts.get(s.name,0)+1
        name=s.name+str(counts[s.name]) if s.name in ('戒指','护甲') or sum(o.name==s.name for o in slots)>1 else s.name
        result.append(Slot(name,s.state,s.item,s.letter))
    return result

HERO=[
 ('头部',  '       .----.       '),
 ('头部',  '      /_====_\\      '),
 ('头部',  '      | o  o |      '),
 ('头部',  '       \\_--_/       '),
 ('披风',  '    .--/    \\--.    '),
 ('项链',  '   /##\\ \\<>/ /##\\   '),
 ('身体',  '  /|##|======|##|\\  '),
 ('身体',  '  ||  |\\####/|  ||  '),
 ('身体',  '  ||  |/####\\|  ||  '),
 ('手套',  '  {}  [==@@==]  {}  '),
 ('手套',  '  ()  /##/\\##\\  ()  '),
 ('身体',  '     /##/  \\##\\     '),
 ('足部',  '     |==|  |==|     '),
 ('足部',  '     |  |  |  |     '),
 ('足部',  '    /___|  |___\\    ')]
CAT=[r'    /\_____/\    ',r'   /  o   o  \   ',r'  ( ==  Y  == )  ',r'   \____^____/   ',r'     /  @  \     ',r'    /       \  /|',r'   (  |   |  )/_/',r'    \_|___|_/    ']
OCTO=[r'    .-------.    ',r'   /  .---.  \   ',r'  |  (o) (o)  |  ',r'   \___ V ___/   ',r'    /| @@@ |\    ',r' .-/ /| | |\ \-. ',r'( ( ( | | | ) ) )',r' ) ) )| | |( ( ( ',r'(_/(_/(_)_)\_)\_)']

def figure(put,center,y,height,title,slots):
    worn={s.name.rstrip('123456789') for s in slots if s.state=='已装备'}
    other=CAT if 'Felid' in title else OCTO if 'Octopode' in title else None
    art=[('项链' if '@' in s else '',s) for s in other] if other else HERO
    top=y+(height-len(art))//2
    if not other:
        art=art.copy()
        if '头部' not in worn:
            art[:2]=[('',r'        ____        '),('',r'       /    \       ')]
        if 'Minotaur' in title:art[1]=('头部',r'    \_/      \_/    ')
    for j,(part,line) in enumerate(art):
        if not other and part not in worn:
            line=line.replace('#',' ').replace('=','-').replace('<>','  ')
        put(center-len(line)//2,top+j,line,AQUA if part in worn else '8095a5',PAPER,len(line))
    if not other:
        for side,label in [(-1,'主手'),(1,'副手')]:
            if label not in worn:continue
            rows=[' /',' |',' |','-+',' |'] if side<0 else [' ___ ','/===\\','| @ |',' \\_/ ']
            for j,s in enumerate(rows):put(center+side*10-len(s)//2,top+6+j,s,GOLD,PAPER,len(s))
    if height>=18:put(center-11,top+len(art),'  · ────────────── ·  ', '42596c',PAPER,22)


def draw(dash,g,lines,x,y,w,h,put,button):
    slots=parse(lines,getattr(g,'worn_slots',{}),getattr(dash,'english',False))
    # Use the actual number of slots: Octopodes have eight ring rows and
    # Poltergeists have interchangeable armour slots.
    left=[];right=[]
    pairs=[('头部','项链'),('身体','披风'),('主手','副手'),('手套','戒指1'),('足部','戒指2')]
    byname={s.name:s for s in slots}
    if '马铠' in byname:pairs[-1]=('马铠','戒指2')
    if all(a in byname and b in byname for a,b in pairs):
        left=[byname[a] for a,b in pairs]
        right=[byname[b] for a,b in pairs]
        extra=[s for s in slots if s not in left+right]
        left+=extra[::2];right+=extra[1::2]
    else:
        order=['头部','项链','身体','披风','主手','副手','手套','足部','马铠','装置']
        ordered=sorted(slots,key=lambda s:order.index(s.name) if s.name in order else len(order))
        left,right=ordered[::2],ordered[1::2]
    empty=[s.name for s in slots if s.state=='空槽']
    equipped=sum(s.state=='已装备' for s in slots)
    put(3,10,f'已穿戴 {equipped}    空槽 {len(empty)}',AQUA,PAPER,w-26)
    button(w-22,10,19,'manage-gear','穿脱装备')
    start=12
    available=h-start-3
    count=max(len(left),len(right),1)
    pitch=min(5,available//count)
    if pitch<3:
        start=11
        available=h-start-2
        pitch=max(2,available//count)
    width=(w-33)//2
    figure(put,w//2,start,available,lines[0],slots)
    focus=None
    for side,group in enumerate((left,right)):
        a=w-width-3 if side else 3
        for idx,slot in enumerate(group):
            b=start+(available-pitch*len(group))//2+idx*pitch
            height=4 if pitch>=5 else min(3,pitch)
            token='item:'+slot.letter if slot.letter else 'slot:'+slot.name
            hot=x+a<=dash.pointer[0]<x+a+width and y+b<=dash.pointer[1]<y+b+height
            if hot:focus=slot
            tone=COLORS[slot.state]
            border=GOLD if hot else '467a82' if slot.letter else '80613e' if slot.state=='空槽' else '394957'
            bg=HOT if hot else RAIL if slot.letter else '1d1e22' if slot.state=='空槽' else '111a25'
            label=' '+(english.text(slot.name) if getattr(dash,'english',False) else slot.name)+' '
            if slot.letter:label+=f'[{slot.letter}] '
            pad=width-3-wcswidth(label)
            put(a,b,'┌─'+label+'─'*pad+'┐',tone,bg,width)
            value=slot.item or ('＋  空槽' if slot.state=='空槽' else slot.state)
            if slot.state=='已融合':value='已融合 · '+value
            if wcswidth(value)>width-4:value=zh.clip(value,width-6)+'…'
            for j in range(1,height-1 if height>2 else 2):
                put(a,b+j,'│',border,bg,1)
                put(a+1,b+j,' '+(value if j==1 else ''),PALE if slot.state=='已装备' else tone,bg,width-2)
                put(a+width-1,b+j,'│',border,bg,1)
            if height>=3:put(a,b+height-1,'└'+'─'*(width-2)+'┘',border,bg,width)
            for j in range(height):dash.hits.append((x+a,y+b+j,width,token))
    info='点击已穿戴物品查看详情，选择「穿脱装备」更换。'
    if focus:info=focus.name+'  /  '+focus.state+('    '+focus.item if focus.item else '')
    elif not slots:info='未读到穿戴列表，按 5 查看原版概览。'
    put(3,h-2,info,GOLD if focus else MUTED,PAPER,w-6)
