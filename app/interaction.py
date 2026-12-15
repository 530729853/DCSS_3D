"""First-person menus. Crawl still owns all selections, prompts and costs."""
import re
import reference_pages as ref
import localize as zh
import item_zh,menu_zh
from dashboard import at,PALE,RAIL,HOT,GOLD,AQUA,PAPER,MUTED

SYSTEM={
'Esc':'返回游戏','S':'保存并退出','Q':'危险操作：永久放弃角色（不保存）',
'#':'导出并查看角色信息','~':'编辑宏','?':'帮助与手册','/':'查阅资料'}
MENU=re.compile(r'^(?:Wear or take off|Take off|Put on or remove|Remove|Inscribe|Read|Quaff|Evoke|Fire/throw/use|Throw|Wield|Wear|Put on|Drop|Equip|Unequip|Quiver|Adjust|Identify|Enchant|Brand|Use|Fire|Examine|Select) which\b',re.I)

def secondary(lines):
    return lines[0].strip().startswith(('Identify which','Enchant which','Brand which','Choose an item to acquire','Your spells (forget)'))

def confirming(lines):
    return any('(y/N)' in row for row in lines) and lines[0].strip().startswith('Choose an item to acquire')

def before_game(lines,previous):
    page=ref.heading(lines)
    allowed=('aptitudes','species_help','job_help','arena_log')
    if page in allowed:return page
    return previous if previous in allowed and any(x.strip() for x in lines) else ''

def classify(lines,previous,dead):
    first=lines[0].strip()
    if 'Health:' in lines[2]:return ''
    if first.startswith('Goodbye, '):return 'summary'
    if dead:return 'relics'
    if first.startswith('Dungeon Crawl Stone Soup') and any('Quit and abandon' in x for x in lines):return 'system'
    page=ref.heading(lines)
    if page:return page
    if first in ('The floor.','A floor.') or previous=='aim' and any('You are here.' in x for x in lines):return 'location'
    if previous in ('search','lookup','detail') and (any('prefixes:' in x or 'Description|' in x for x in lines) or first in menu_zh.spells):return 'detail'
    if previous in ('lookup','detail') and any('Max HP:' in x for x in lines):return 'detail'
    if first.startswith('Dungeon Crawl Help'):return 'manual'
    if previous in ('dump','travel_help','search_help','macro','lookup','search','aptitudes','species_help','job_help') and not MENU.match(first):
        return previous
    if previous=='manual' and not first.startswith('Dungeon Crawl Stone Soup'):return 'manual'
    if first.startswith('Shopping list:'):return 'shopping'
    if first.startswith('A staircase leading out of the dungeon.'):return 'location'
    if first.startswith(('Runes of Zot','Gems (')):return 'runes'
    if first.startswith('Choose an item to acquire'):return 'acquire'
    if MENU.match(first):return 'picker'
    if previous in ('picker','shopping','acquire','detail','relics','location','aim','castaim') and first:
        if any('prefixes:' in x or 'Description|' in x for x in lines) or first in menu_zh.spells:return 'detail'
        if previous in ('aim','castaim') and any('target' in x.lower() for x in lines):return 'target_help'
    return ''

TITLES={'picker':('选择操作','Choose an action'),'relics':('遗物  /  Esc 进入结算','Final inventory'),
        'manual':('帮助与手册','Help and manual'),
        'shopping':('购物清单','Shopping list'),'acquire':('获取物品','Acquire'),
        'location':('地形信息','Terrain'),'detail':('详情','Details'),'runes':('收集进度','Collection'),
        'summary':('本局战报','Run summary'),'system':('系统菜单  /  此处 S 保存，Q 放弃角色','Game menu  /  S saves, Q abandons'),
        'target_help':('瞄准帮助','Targeting help')}

TITLES.update(ref.TITLES)

def stats(dash,game,cols,rows):
    dash.hits.clear()
    en=dash.english
    lines=list(item_zh.wrap(game.log_en if en else game.log))
    x=(cols-90)//2
    y=max(0,(rows-len(lines)-4)//2)
    out=[at(x,y,'  Combat statistics (@)' if en else '  移动与攻击  (@)',GOLD,RAIL,90),
         dash.button(x+74,y,16,'\x1b','Esc Back' if en else 'Esc 返回')]
    for j,line in enumerate(['',*lines,''],1):
        out.append(at(x,y+j,line,PALE,PAPER,90))
    return ''.join(out)+'\033[0m'

def list_panel(dash,lines,kind,cols,rows,focus):
    """Keep keys tied to native columns. Reserve one row each for heading and controls."""
    en=dash.english
    w=min(cols,110)
    x=(cols-w)//2
    root=lines[0].strip().startswith('Lookup information about')
    search=kind=='search'
    data=[(i,l.rstrip()) for i,l in enumerate(lines[1:],1) if l.strip() and not l.strip().startswith(('[Up|','[PgDn|','[Esc]'))]
    if len(data)>rows-2:return None
    h=min(rows,len(data)+4)
    y=(rows-h)//2
    pad=2 if h>=len(data)+3 else 1
    title=lines[0].strip() if en else ref.line(kind,lines[0].strip(),zh.translate)
    out=[at(x,y+i,'',PALE,PAPER,w) for i in range(h)]
    out.append(at(x,y,title,GOLD,RAIL,w-14))
    out.append(dash.button(x+w-14,y,14,'\x1b','Esc Back' if en else 'Esc 返回'))
    seen=set()
    for j,(idx,line) in enumerate(data,pad):
        line=line.lstrip()
        parts=list(re.finditer(r'(?:^| {2,})(\S) - ',line))
        if search:parts=parts[:1]
        if not parts:
            out.append(at(x,y+j,line if en else ref.line(kind,line.strip(),zh.translate),MUTED,PAPER,w))
            continue
        for i,m in enumerate(parts):
            key=m[1]
            start=m.start(1)
            end=parts[i+1].start(1) if i+1<len(parts) else w
            name=line[m.end():end].strip()
            if en:label=name
            elif root:label=ref.LOOKUP.get(key,zh.translate(name))
            elif search:label=ref.line(kind,name,zh.translate)
            elif name in ref.NAMES:label=ref.NAMES[name]
            elif name in menu_zh.spells:label=menu_zh.spells[name][0]
            elif name in menu_zh.branches:label=menu_zh.branches[name]
            elif name in menu_zh.gods:label=menu_zh.gods[name]
            else:label=zh.translate(name)
            if start>=w:continue
            span=min(w,end)-start
            out.append(at(x+start,y+j,key+' - '+label,AQUA,HOT if idx==focus or (x+start<=dash.pointer[0]<x+start+span and dash.pointer[1]==y+j) else PAPER,span))
            # DCSS repeats a..z after the 52nd choice. Select that cell by cursor.
            command=key
            if key in seen:
                command='\x1b[H'+'\x1b[B'*(j-pad)+'\x1b[C'*i+'\r'
            seen.add(key)
            dash.hits.append((x+start,y+j,span,command))
    actions=[]
    if search:actions=[('!', 'Mode' if en else '查看/前往'),('/', 'Sort' if en else '排序'),('=', 'Filter' if en else '筛选')]
    if any('[PgDn|' in row for row in lines):
        actions.extend([('\x1b[5~','PgUp' if en else '上页 PgUp'),('\x1b[6~','PgDn' if en else '下页 PgDn')])
    if actions:
        pitch=w//len(actions)
        for n,(k,label) in enumerate(actions):
            out.append(dash.button(x+n*pitch,y+h-1,pitch-1,k,label+(' ('+k+')' if len(k)==1 else '')))
    return ''.join(out)+'\033[0m'

def draw(dash,lines,kind,cols,rows,focus):
    en=dash.english
    dash.hits.clear()
    if kind=='search' or kind=='lookup' and lines[0].strip().startswith(('Lookup information about','Describe which?')):
        panel=list_panel(dash,lines,kind,cols,rows,focus)
        if panel is not None:return panel
    data={} if en or kind=='manual' else item_zh.detail_rows(lines,zh.translate) or {}
    if not en and kind=='manual' and lines[0].startswith('Movement:') and 'Game Saving' in lines[0]:
        data=dict.fromkeys(range(len(lines)),'')
        data.update(enumerate("""原版按键速查  /  第一人称按 F1 查看对应操作
移动和近战    数字键盘 789 / 456 / 123，或 yku / h.l / bjn。向敌人移动即可攻击。
等待和休息    . 等待一回合。5 休息到恢复、发现危险或满状态经过 100 回合。
探索与旅行    o 自动探索，G 跨层旅行，Ctrl-F 查找物品，Ctrl-W 设置路标。
长距离移动    / 后按方向键或 Shift 配合方向键。* 后按方向键原地攻击。
自动战斗      Tab 攻击最近敌人，必要时靠近。Shift-Tab 或 p 使用备投动作。
保存与退出    S 保存退出，Ctrl-S 直接保存退出。Ctrl-Q 放弃角色，进度将丢失。
人物信息      @ 状态，m 技能，% 角色概览，^ 信仰，A 能力与变异，E 经验。
物品信息      反斜杠查看物品知识，M 法术库，} 符文，[ 护甲，双引号首饰，$ 金币。
地牢交互      O 开门，C 关门，< 上楼，> 下楼，分号查看脚下或拾取部分物品。
查看与地图    x 查看目标，X 本层地图，X 后按 ? 查看地图帮助，Ctrl-X 列出可见对象。
其他操作      | 切换显示图层，Ctrl-O 地牢总览，Ctrl-A 切换自动拾取。
PgDn 下一页    F3 英文原文    Esc 返回""".splitlines()))
    guide=None if en else ref.guide(kind,lines,getattr(dash,"guide_section",0))
    if not en and not guide and kind in ('detail','lookup') and not data:
        data=ref.description(lines,zh.translate)
    if guide:lines=[guide.get(i,'') for i in range(32)]
    if kind=='arena_log' and not en:
        lines=list(lines)
        for i in range(1,len(lines)):
            if lines[i].startswith('_') and lines[i-1].rstrip().endswith(' of'):
                lines[i-1]=lines[i-1].rstrip()+' '+lines[i].lstrip('_')
                lines[i]=''
    asking=kind=='acquire' and confirming(lines)
    columns=kind=='manual' and lines[0].strip().startswith('Dungeon Crawl Help')
    body=[]
    for index,line in enumerate(lines):
        text=line.strip()
        key=''
        if not text and not data.get(index):continue
        if kind=='manual' and lines[0].strip().startswith('Dungeon Crawl Help'):
            left,right=line[:41].strip(),line[41:].strip()
            if not en:left,right=zh.translate(left),zh.translate(right)
            text=left+' '*max(1,42-item_zh.wcswidth(left))+right
        elif kind=='system' and ' - ' in text:
            key,action=text.split(' - ',1)
            label=action if en else SYSTEM.get(key,zh.translate(action))
            text=f'[{key}]  {label}'
            if key=='Esc':key='\x1b'
        else:
            if not asking and kind in ('picker','shopping','acquire','relics','forget','lookup','search') and (m:=re.match(r'^([a-zA-Z])\s+[-+*#$]\s+',text)):key=m[1]
            if not en:
                if guide:pass
                elif index in data and kind not in ('dump','arena_log','macro','aptitudes'):text=data[index]
                elif kind in ('lookup','search','dump','arena_log','macro','aptitudes'):text=ref.line(kind,text,zh.translate)
                elif key:text=text[:m.end()]+item_zh.item_name(text[m.end():],zh.translate)
                else:text=zh.translate(text)
        if not text:continue
        body.append((index,text,key))
    # Reserve the top and bottom rows for navigation on full-height screens.
    w=min(cols,100)
    x=(cols-w)//2
    h=min(rows,max(9,len(body)+4))
    y=(rows-h)//2
    out=[at(x,y+j,'',PALE,PAPER,w) for j in range(h)]
    out.append(at(x,y,'  '+TITLES[kind][int(en)],GOLD,RAIL,w))
    end=kind=='summary'
    close='\r' if end else '\x1b'
    label=('Lobby' if en else '返回大厅') if end else ('Esc Back' if en else 'Esc 返回')
    if kind=='relics' and not en:label='Esc 继续'
    out.append(dash.button(x+w-14,y,14,close,label))
    # Preserve all native rows on a full 32-line page.
    if len(body)>h-2 and not columns:
        body=[r for r in body if r[1].strip('-_ ')] or body
        if len(body)>h-2:
            # The engine pages in 32-line chunks. Keep every row by sharing short pairs.
            for n in range(len(body)-2,-1,-1):
                if len(body)<=h-2:break
                a,b=body[n:n+2]
                if not (a[2] or b[2]) and item_zh.wcswidth(a[1]+b[1])<w-8:
                    body[n:n+2]=[(a[0],a[1]+'    '+b[1],'')]
    # Keep the native heading and the Back target on the same line when full.
    if len(body)>=h and not columns and not body[0][2] and item_zh.wcswidth(body[0][1])<=w-15:
        out.append(at(x,y,body.pop(0)[1],GOLD,RAIL,w-14))
    pad=2 if len(body)<=h-3 else 1 if len(body)<h else 0
    for j,(index,text,key) in enumerate(body,pad):
        if columns:
            left,right=lines[index][:41].strip(),lines[index][41:].strip()
            for start,span,part,match in ((0,43,left,re.match(r'^(.)\:',left)),(43,w-43,right,re.match(r'^([A-N1-6*])(?:\.|\s)',right))):
                if not part:continue
                label=part if en else zh.translate(part)
                if match:out.append(dash.button(x+start,y+j,span-1,match[1],label))
                else:out.append(at(x+start,y+j,label,GOLD if index==0 else MUTED,PAPER,span))
            continue
        hot=bool(key and x<=dash.pointer[0]<x+w and dash.pointer[1]==y+j)
        if key:dash.hits.append((x,y+j,w,key))
        color='ff9174' if kind=='system' and key=='Q' else AQUA if key else PALE
        out.append(at(x,y+j,' '*min(3,(w-90)//2)+text,color,HOT if hot or index==focus else PAPER,w))
    if pad+len(body)<h:
        if asking:
            out.append(dash.button(x+2,y+h-1,38,'y','Confirm (Y)' if en else '确认获取 (Y)'))
            out.append(dash.button(x+42,y+h-1,38,'n','Cancel (N)' if en else '取消 (N)'))
        elif kind in ref.PAGED and not columns:
            for n,(k,label) in enumerate((('\x1b[5~','PgUp'),('\x1b[6~','PgDn'))):
                out.append(dash.button(x+1+n*23,y+h-1,22,k,('Previous ' if n==0 else 'Next ')+label if en else ('上一页 ' if n==0 else '下一页 ')+label))
        elif kind=='macro' and lines[0].strip().startswith('Editing '):
            for n,(key,cn,eng) in enumerate((('!','切换映射','Mode'),('?','帮助','Help'),('\r','编辑选中项','Edit'))):
                out.append(dash.button(x+1+n*26,y+h-1,25,key,eng if en else cn))
        elif kind=='detail' and any('Description|' in l for l in lines):
            out.append(dash.button(x+1,y+h-1,28,'!','Next (!)' if en else '切换详情 (!)'))
        elif end:out.append(dash.button(x,y+h-1,w,'\r','Return to lobby' if en else '任意键返回大厅'))
        else:
            actions=[('!','! Mode' if en else '! 切换模式'),('\t','Tab'),('?','? Help' if en else '? 说明'),('\r','Enter' if en else '回车确认')]
            footer=' '.join(lines[-3:]).lower()
            for n,(key,label) in enumerate((k,l) for k,l in actions if '['+{'&':'','\t':'tab','\r':'enter'}.get(k,k)+']' in footer):
                out.append(dash.button(x+1+n*17,y+h-1,16,key,label))
    return ''.join(out)+'\033[0m'
