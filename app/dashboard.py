"""In-game navigation. DCSS owns the menus, the current turn and all actions."""
import re
import english
from wcwidth import wcswidth
import localize as zh
import item_zh,menu_zh,event_zh
import paper_doll,training,traits,faith
from lobby import INK, PAPER, RAIL, HOT, AQUA, GOLD, MUTED, PALE, LINE, color
from session import marker

MAP_TRAVEL='地图寻路   左键选格或方向键移动光标'
MAP_GO='自动前往 (Enter)'

GROUPS={
    'I':('人物',[('穿戴','%'),('技能','m'),('天赋与变异','A'),('信仰','^'),('属性','%')]),
    'i':('背包',[('物品','i'),('装备管理','e'),('物品知识','\\')]),
    'B':('魔法',[('已学法术','I'),('法术库','M'),('特殊能力','a')]),
    'X':('地图',[('本层地图','X'),('地牢总览','\x0f'),('视野对象','\x18')]),
    'L':('记录',[('消息历史','\x10'),('符文','}')]),
}
INVENTORY=(('Gear','装备'),('Potions','药水'),('Scrolls','卷轴'),('Evocable Items','魔杖与杂物'))
def inventory_index(header):
    if 'switch category' not in header:return None
    title=header.strip().partition(':')[0]
    return next((i for i,(name,_) in enumerate(INVENTORY) if name==title),None)

DIRECT={cmd:(key,i) for key,(_,tabs) in GROUPS.items() for i,(_,cmd) in enumerate(tabs)
        if cmd not in ('a','e','I','}')}
EMPTY={'I':'尚未学会法术。可在法术库查看能学习的法术。',
       'M':'法术库暂时为空。找到法术书后再来看看。','a':'当前没有可用的特殊能力。',
       '^':'尚未信奉神明。站在祭坛上按 > 可查看神明、神力与禁忌。',
       'i':'背包里没有物品。','e':'没有可用的装备。','}':'尚未取得符文。','\x18':'视野内没有可列出的目标。'}
RES={'rFire':'火焰','rCold':'寒冷','rNeg':'负能量','rPois':'毒素','rElec':'电击','rCorr':'腐蚀',
     'SInv':'侦测隐形','Will':'意志','Stlth':'潜行','HPRegen':'生命恢复','MPRegen':'魔力恢复'}
SLOTS={'no offhand':'副手','no helmet':'头部','no cloak':'披风','no gloves':'手部','no boots':'足部','no amulet':'项链',
       'no ring':'戒指','no shield':'副手','no armour':'护甲','no body armour':'护甲','no weapon':'主手'}
CAPTIONS={
 'You have a pair of horns on your head.':'头上长着一对角。',
 'You reflexively headbutt those who attack you in melee.':'受到近战攻击时，你会本能地用角反击。',
 'Innate Abilities, Weirdness & Mutations':'种族天赋与身体变异',
 'Dungeon Overview and Level Annotations':'地牢分支与楼层标记',
 'You are not religious.':'尚未信奉神明。','Your library has no spells.':'法术库中还没有法术。',
 'no passive effects':'暂无被动效果','no status effects':'暂无状态效果',
 'No God':'无信仰','retaliatory headbutt':'头槌反击','horns 2':'角 2 级',
 'The percentage of incoming experience used to train each skill is in brown.':'训练比例表示每项技能分配到的经验。',
 'Skills enhanced by cross-training are in green.':'绿色等级表示受到相关技能的加成。',
}
def tr(text):
    text=text.strip()
    if text in CAPTIONS:return CAPTIONS[text]
    return zh.translate(text)

def at(x,y,text,fg=PALE,bg=PAPER,width=None):
    if width is not None:
        text=zh.clip(text,width)
        text+=' '*(width-wcswidth(text))
    return f'\033[{y+1};{x+1}H'+color(fg,bg)+text

def filled_cells(value,length):
    parts=re.match(r'(\d+)/(\d+)',value)
    if not parts:return 0
    current,maximum=map(int,parts.groups())
    if not current or not maximum:return 0
    if current>=maximum:return length
    return max(1,min(length-1,round(current*length/maximum)))

def draw_meters(put,x,y,pitch,hp,mp,gap=5,en=False):
    """Two equal tracks, reserving separate columns for labels and values."""
    meters=[('HP' if en else '生命',hp,'ef9072'),('MP' if en else '魔力',mp,'79caff')]
    digits=max(7,wcswidth(hp),wcswidth(mp))
    length=pitch-gap-8-digits
    for i,(name,v,fg) in enumerate(meters):
        start=x+i*pitch
        put(start,y,name,fg)
        filled=filled_cells(v,length)
        if filled:put(start+6,y,'',fg,fg,filled)
        if filled<length:put(start+6+filled,y,'',fg,RAIL,length-filled)
        put(start+6+length+2,y,' '*(digits-wcswidth(v))+v,fg)

class Dashboard:
    english=False
    def __init__(self):
        self.pointer=(-1,-1)
        self.frame=None
        self.hits=[]
        self.dirty=False
        self.reset()
    def reset(self):
        self.group=None
        self.tab=0
        self.empty=self.pending=self.root=False
        self.category=0
        self.native_category=None
        self.inv_offset=None
        self.history_offset=0
        self.map_lines={}
        self.first=''
        self.hits.clear()
    @property
    def command(self):
        return GROUPS[self.group][1][self.tab][1] if self.group in GROUPS else None
    def point(self,x,y):
        before=self.hit()
        self.pointer=(x,y)
        after=self.hit()
        # The native map cursor follows a click, never a hover.
        self.dirty|=(before!=after and not (before.startswith('map-cell:') and after.startswith('map-cell:')))
        return after
    def hit(self):
        mx,my=self.pointer
        for x,y,w,key in self.hits:
            if y!=my or not x<=mx<x+w:continue
            if key.startswith('map-row:'):
                if not self.map_lines[key][mx-x].strip():return ''
                return f'map-cell:{mx-x}:{key[8:]}'
            return key
        return ''

    def map_row(self,x,y,index,line):
        # Store the original row index even when the layout omits blank lines.
        if line.strip():
            key='map-row:'+str(index)
            self.map_lines[key]=line
            self.hits.append((x,y,len(line),key))

    def map_hint(self,x,y,width):
        label=at(x,y,english.text(MAP_TRAVEL) if self.english else MAP_TRAVEL,PALE,PAPER,37)
        hot=x+37<=self.pointer[0]<x+57 and self.pointer[1]==y
        go=self.button(x+37,y,20,'\r',MAP_GO,selected=not hot)
        return label+go+at(x+57,y,'  Esc Back   ? Help' if self.english else '  Esc 返回   ? 帮助',AQUA,PAPER,width-57)

    def button(self,x,y,w,key,text,selected=False):
        if self.english:text=english.text(text)
        self.hits.append((x,y,w,key))
        hot=x<=self.pointer[0]<x+w and self.pointer[1]==y
        fg,bg=(INK,GOLD) if selected else (PALE,HOT) if hot else (AQUA,RAIL)
        indent=2 if key.startswith('item:') else max(0,(w-wcswidth(text))//2)
        return at(x,y,' '*indent+text,fg,bg,w)
    def dock(self,x,y,width):
        self.hits.clear()
        buttons=[(k,v[0]) for k,v in GROUPS.items()]+[('Z','施法'),(',','拾取'),('F1','帮助')]

        out=[]
        pitch=min(width//len(buttons),19)
        for i,(key,name) in enumerate(buttons):
            if self.english:
                name=english.text(name)
                if name=='Magic' and pitch<7:name='Mag'
                if wcswidth(name)+len(key)+3>=pitch:
                    name={'Character':'Hero','Inventory':'Bag','Pick up':'Get'}.get(name,name)
            labels=(f'{name} ({key})',f'{name} {key}',f'{name}{key}',name,key)
            size=width-i*pitch if i==len(buttons)-1 else pitch-1
            size=min(19,size)
            label=next(t for t in labels if wcswidth(t)<=size)
            out.append(self.button(x+i*pitch,y,size,key,label))
        return ''.join(out)+'\033[0m'
    def open(self,group,tab):
        self.reset()
        self.group,self.tab=group,tab
        self.pending=True
        return self.command
    def observe(self,display):
        if self.group==',':
            if not display[0].strip().startswith('Pick up what?'):self.reset()
            return
        if not self.group:return
        if 'Health:' in display[2] and not marker(display):
            self.reset()
            return
        if self.pending:
            self.pending=False
            self.empty=bool(marker(display))
            self.first=display[0].strip()
            self.root=True
        elif marker(display):
            self.reset()
        else:
            # Never send tab actions through a detail screen or a prompt.
            first=display[0].strip()
            self.root=first==self.first or (self.group=='B' and menu_zh.is_list(first)) or (self.command=="X" and "Press ? for help" in first) or (self.command=='i' and inventory_index(first) is not None)
        if not self.empty:
            head=display[0].strip()
            if self.command=='e' and head.startswith(('Equip or unequip which','Unequip which','Wield or unwield which','Wear or take off which','Put on or remove which')):
                self.root=True
            if self.command=='\x18' and head.startswith('Visible ') and 'select to ' in head:
                self.root=True
            if self.command=='\\' and head.startswith(('Recognised items.', 'Items not yet recognised:')):
                self.root=True
        if self.command=='}' and display[0].strip().startswith(('Gems (','Runes of Zot')):
            self.root=True
        if self.command=='^' and any('Overview|Powers|Wrath' in row for row in display):
            self.root=True
        if self.command=='m':
            self.root=bool(training.menu(display[0])) and '[a-z]' not in display[21]
        if self.command=='i' and self.root and not self.empty:
            index=inventory_index(display[0])
            if index is not None and index!=self.native_category:
                self.category=self.native_category=index
                self.inv_offset=None

    def switch_category(self,target,game):
        # Native Tab skips empty categories, and letters are reused between
        # categories. Keep a separate visible tab when Crawl skips the target.
        if target==self.category:return
        self.inv_offset=None
        if self.empty:
            self.category=target
            return
        current=self.native_category
        if current is None:return
        count=len(INVENTORY)
        while current!=target:
            try:
                rows=game.wait(lambda r:inventory_index(r[0]) is not None,timeout=1,key='\t')
            except RuntimeError:
                self.category=current
                return
            nxt=inventory_index(rows[0])
            self.native_category=nxt
            if nxt==current or (nxt-current)%count>(target-current)%count:break
            current=nxt
        self.category=target

    def route(self,k,game):
        """Return (handled locally, engine command). Don't batch Esc + action."""
        if k.startswith('map-cell:'):
            if self.group!='X' or self.command!='X' or not self.root or self.empty:return True,''
            _,col,row=k.split(':')
            x,y=int(col),int(row)
            with game.lock:
                cur=game.screen.cursor
                if cur.hidden or not (0<=x<90 and 1<=y<32):return True,''
                if not game.screen.display[y][x].strip():return True,''
                dx,dy=x-cur.x,y-cur.y
            # Only map movement keys. Travel still requires an explicit confirmation.
            return True,('l' if dx>0 else 'h')*abs(dx)+('j' if dy>0 else 'k')*abs(dy)
        if not self.group:
            if k in GROUPS:return True,self.open(k,0)
            if k in DIRECT:return True,self.open(*DIRECT[k])
            return False,k
        target=None
        if self.group=='L' and self.tab==0:
            shift={'\x1b[5~':1,'\x1b[6~':-1,'\x1b[A':1,'\x1b[B':-1}.get(k)
            if shift:
                self.history_offset=max(0,self.history_offset+shift)
                return True,''
            if k not in ('\x1b','\t','1','2') and not k.startswith(('nav:','tab:')) and k not in GROUPS:return True,''
        if self.root:
            tabs=GROUPS[self.group][1]
            if self.command=='%' and k=='manage-gear':
                target=('i',1)
            if k.startswith('slot:'):return True,''
            if self.command=='i' and (self.empty or self.native_category is not None):
                if k.startswith('category:') or k in ('\t','\x1b[C','\x1b[D'):
                    index=int(k[9:]) if k.startswith('category:') else (self.category+(-1 if k=='\x1b[D' else 1))%len(INVENTORY)
                    self.switch_category(index,game)
                    return True,''
                if k.startswith('inv-offset:'):
                    self.inv_offset=int(k.split(':')[1])
                    return True,''
            if k in GROUPS and (self.empty or self.command in ('%', 'A', '^', '\x0f', '\x10', '}')):
                target=(k,0)
            elif k.startswith('nav:'):
                target=(k[4:],0)
            elif k.startswith('tab:'):
                target=(self.group,int(k[4:]))
            elif self.command!='m' and k in ('1','2','3','4','5') and int(k)<=len(tabs):
                target=(self.group,int(k)-1)
            elif k=='\t' and (self.empty or self.group not in ('i','X','B')):
                target=(self.group,(self.tab+1)%len(tabs))
        if target:
            if target==(self.group,self.tab):return True,''
            if self.command=='%' and target[0]=='I' and target[1] in (0,4):
                self.tab=target[1]
                return True,''
            if not self.empty:
                try:game.wait(marker,timeout=1.5,key='\x1b')
                except RuntimeError:
                    self.reset()
                    return True,''
            return True,self.open(*target)
        if self.empty:
            if k=='\x1b':self.reset()
            return True,''
        if k.startswith(('nav:','tab:','category:','inv-offset:','slot:','manage-gear')):return True,''
        if self.root and self.command=='i' and self.native_category is not None:
            if self.category!=self.native_category and k!='\x1b':return True,''
            self.inv_offset=None
        return False,k.removeprefix("item:")
    def draw(self,g,cols,rows,hover=False):
        frame=self.render(g,cols,rows)
        previous=self.frame
        self.frame=frame
        if hover and previous and previous!=frame:
            # Absolute-positioned runs allow repainting only changed lines on hover.
            split=r'(?=\x1b\[\d+;\d+H)'
            old=re.split(split,previous)
            new=re.split(split,frame)
            if len(old)==len(new):
                return ''.join(b for a,b in zip(old,new) if a!=b)+'\033[0m'
        return '' if hover and previous==frame else frame
    def render(self,g,cols,rows):
        self.hits.clear()
        w=min(cols,112)
        h=min(rows,42)
        x=(cols-w)//2;y=(rows-h)//2
        out=['\033[0m\033[?25l\033[2J']
        for j in range(h):out.append(at(x,y+j,'',PALE,PAPER,w))
        tr_text=(lambda s:s) if self.english else tr
        def put(a,b,s,fg=PALE,bg=PAPER,n=None):
            if self.english:s=english.text(s)
            out.append(at(x+a,y+b,s,fg,bg,min(w-a,n or w-a)))
        def button(a,b,n,key,text,selected=False):
            out.append(self.button(x+a,y+b,n,key,text,selected))
        if self.group==',':
            with g.lock:
                lines=g.screen.display
                used=[j for j,row in enumerate(lines) if row.strip() and j and not row.strip().startswith(('[Up','Letters toggle'))]
                if len(used)>h-6:return self.compact(g,g.screen,cols,rows)
                put(2,0,tr_text(lines[0]),GOLD)
                button(w-15,0,15,'\x1b','取消 (Esc)')
                put(2,2,'点击物品切换选择，或按对应字母。',AQUA)
                for j,index in enumerate(used,4):
                    row=lines[index].strip()
                    if re.match(r'[A-Za-z] [+\-#] ',row):
                        button(3,j,w-6,row[0],row[:4]+tr_text(row[4:]),row[2]!='-')
                    else:put(3,j,tr_text(row),MUTED)
                if any('[Enter]' in r for r in lines):
                    button(w-24,h-2,22,'\r','确认拾取 (Enter)',True)
            return ''.join(out)+'\033[0m'
        pitch=(w-15)//5
        if self.root:
            letters=not self.empty and self.command not in ('%', 'A', '^', '\x0f', '\x10', '}')
            for i,(key,(name,tabs)) in enumerate(GROUPS.items()):
                button(i*pitch,0,pitch-1,'nav:'+key,name if letters else f'{name} ({key})',key==self.group)
            tabs=GROUPS[self.group][1]
            step=min(19,(w-4)//len(tabs))
            for i,(name,_) in enumerate(tabs):
                button(2+i*step,2,step-1,'tab:'+str(i),name if self.command=='m' else f'{name} ({i+1})',i==self.tab)
        else:
            put(2,0,'物品详情' if self.group=='i' else GROUPS[self.group][0]+'  /  详情',GOLD)
        button(w-14,0,14,'\x1b','返回 (Esc)')
        put(1,3,'─'*(w-2),LINE)
        put(2,h-1,'数字切换标签   点击上方切换分类   Esc 返回   F3 英文' if self.root else 'Esc 返回   F3 查看英文原文',MUTED)
        if self.root and self.command=='X' and not self.empty:
            out.append(self.map_hint(x+2,y+h-1,w-4))
        elif self.root and letters:
            put(2,h-1,'数字切换标签   点击上方切换分类   字母按游戏原键位操作   Esc 返回',MUTED)
        with g.lock:
            screen=g.screen
            lines=screen.display
            head=lines[0].strip()
            if self.command=='\x10':
                # Never render the interpreter's scrollback, including in compact mode and English.
                history=[line for msg in g.history for line in item_zh.wrap(msg[int(self.english)],w-4)]
                if not history:history=['No messages yet.' if self.english else '暂时没有新消息。']
                count=h-7
                pages=(len(history)+count-1)//count
                self.history_offset=min(self.history_offset,pages-1)
                end=len(history)-count*self.history_offset
                for j,line in enumerate(history[max(0,end-count):end]):put(2,4+j,line)
                button(2,h-2,24,'\x1b[5~','Older (PgUp)' if self.english else '更早消息 (PgUp)')
                button(28,h-2,24,'\x1b[6~','Newer (PgDn)' if self.english else '更新消息 (PgDn)')
                put(55,h-2,f'{pages-self.history_offset} / {pages}',MUTED)
            elif self.root and self.command=='i' and (self.empty or self.native_category is not None):
                self.inventory(screen,lines,w,h,put,button)
            elif self.empty:
                put(5,9,GROUPS[self.group][1][self.tab][0],GOLD)
                put(5,11,EMPTY.get(self.command,('Nothing to display.' if self.english else g.log) or '暂无可显示的内容。'),MUTED)
            elif self.command=='^' and self.root and (info:=faith.dialog(lines,screen,self.english)):
                title,body,controls=info
                put(4,5,title,GOLD)
                for i,(key,label) in enumerate(controls[0]):
                    button(4+17*i,7,16,key or 'tab:3',label.strip('【】'),not key)
                button(w-17,7,14,'!','下一页 (!)')
                row=9
                for s in body:
                    color=MUTED if s.startswith('◇') else AQUA if s.startswith(('◆','神赐能力')) else PALE
                    while s:
                        part=zh.clip(s,w-10)
                        put(5,row,part,color)
                        s=s[len(part):]
                        row+=1
                    if row==10:row+=1
            elif self.command=='%' and self.root and 'Health:' in lines[1]:
                self.overview(lines,w,put,button,g,x,y,h)
            elif self.command=='m' and training.menu(head):
                training.draw(self,screen,lines,w,h,x,y,put,button)
            elif self.command=='A' and traits.draw(self,lines,w,h,x,y,put,button):
                pass
            else:
                details=None if self.english else item_zh.detail_rows(lines,zh.translate)
                available=h-5
                if self.root and self.command=='M':
                    button(w-18,2,17,'\t','切换模式 (Tab)')
                if self.root and self.command=='I':
                    button(w-18,2,17,'!','切换数据 (!)')
                if self.root and self.command=='a':
                    button(w-18,2,17,'?','使用/描述 (?)')
                if self.root and self.command=='\x18' and '[!]' in head:
                    button(w-18,2,17,'!','Examine / Go (!)' if self.english else ('查看详情 (!)' if 'to target' in head else '瞄准或前往 (!)'))
                if self.root and self.command=='e':
                    if '[!]' in ''.join(lines[-3:]):
                        button(w-36,2,17,'!','Mode (!)' if self.english else '切换类别 (!)')
                    button(w-18,2,17,'\t','穿脱 (Tab)')
                indexes=list(range(len(lines)))
                if len(indexes)>available:
                    blanks=[j for j in indexes if not (details or {}).get(j,lines[j]).strip()]
                    for j in reversed(blanks):
                        if len(indexes)<=available:break
                        indexes.remove(j)
                if len(indexes)>available:
                    # Keep all 32 original rows at the minimum terminal height.
                    return self.compact(g,screen,cols,rows)
                for j,index in enumerate(indexes):
                    row=lines[index].rstrip()
                    if not row and not (details or {}).get(index):continue
                    cy=y+4+j;cx=x+(w-90)//2
                    if self.command=='}' and '[!/^]' in row:
                        button((w-90)//2,4+j,90,'!',(details or {}).get(index,row.strip()))
                        continue
                    if self.command=='X' and self.root and index:
                        self.map_row(cx,cy,index,row)
                        out.append(f'\033[{cy+1};{cx+1}H'+zh.row(screen.buffer[index],False))
                        continue
                    choice=re.match(r'^\s*([a-zA-Z-]) [+\-*] ',row)
                    if choice and self.root and self.command in ('\x18','\\','e'):
                        text=(details or {}).get(index,tr_text(row.strip()))
                        button((w-90)//2,4+j,90,'item:'+choice[1],text,screen.buffer[index][1].bg=='brightblack')
                        continue
                    if self.command=='\x18' and not self.root and 'Description|' in row:
                        button((w-90)//2,4+j,90,'!',(details or {}).get(index,row.strip()))
                        continue
                    if details and index in details:
                        text=zh.clip(details[index],90)
                        if self.group=='B' and self.root and re.match(r'^\s*[A-Za-z] [*+\-] ',row):
                            self.hits.append((cx,cy,90,'item:'+row.strip()[0]))
                            hot=cx<=self.pointer[0]<cx+90 and self.pointer[1]==cy
                            out.append(at(cx,cy,text,PALE if hot else AQUA,HOT if hot else RAIL,90))
                            continue
                        out.append(at(cx,cy,text,GOLD if index==0 else PALE))
                        for m in re.finditer(r'\[(.)\] [^[]+',text) if self.group=='i' or text.startswith('[m]') else ():
                            self.hits.append((cx+wcswidth(text[:m.start()]),cy,wcswidth(m[0].rstrip()),m[1]))
                        continue
                    if self.root and self.command in ('i','e') and re.match(r'^\s*[a-zA-Z] [+\-*] ',row):
                        item=row.strip()
                        label=f'  ({item[0]})   '+tr_text(item[4:])
                        hot=cx<=self.pointer[0]<cx+90 and self.pointer[1]==cy
                        self.hits.append((cx,cy,90,'item:'+item[0]))
                        out.append(at(cx,cy,label,PALE if hot else AQUA,HOT if hot else RAIL,90))
                        continue
                    if row.strip() in CAPTIONS:
                        out.append(at(cx,cy,tr_text(row),AQUA))
                        continue
                    if self.command=='A' and self.root and row[5:].strip() in CAPTIONS:
                        out.append(at(cx,cy,row[:5]+tr_text(row[5:])))
                    else:
                        out.append(f'\033[{cy+1};{cx+1}H'+zh.row(screen.buffer[index],not self.english,hero=g.hero))
                    if self.english and not self.root and self.group=='i' and ('(=)adjust' in row or '(i)nscribe' in row):
                        for m in re.finditer(r'\(([a-zA-Z=])\)\w+',row):self.hits.append((cx+m.start(),cy,len(m[0]),m[1]))
                    if not self.root or self.command in ('X','\x0f','^'):continue
                    for m in re.finditer(r'(?<!\S)([A-Za-z-]) [+\-*] ',row):
                        start=cx+m.start()
                        length=min(37 if self.command=='m' else 89, cx+90-start)
                        self.hits.append((start,cy,length,"item:"+m[1]))
                        if self.hit()=="item:"+m[1]:out.append(at(start,cy,m[1],INK,GOLD))
                cur=screen.cursor
                if not cur.hidden and cur.y in indexes:
                    out.append(f'\033[{y+5+indexes.index(cur.y)};{x+(w-90)//2+cur.x+1}H\033[?25h')
        return ''.join(out)+'\033[0m'

    def inventory(self,screen,lines,w,h,put,button):
        tr_text=(lambda s:s) if self.english else tr
        pitch=(w-4)//len(INVENTORY)
        for i,(_,name) in enumerate(INVENTORY):
            button(2+i*pitch,4,pitch-1,'category:'+str(i),name,self.category==i)
        put(0,h-1,'  左右键或 Tab 切换分类    上下键选择    回车或字母查看    Esc 返回',MUTED)
        if self.empty or self.category!=self.native_category:
            text='暂无'+INVENTORY[self.category][1]
            put((w-wcswidth(text))//2,h//2,text,MUTED)
            return
        slots=re.search(r'(\d+/\d+) gear slots',lines[0])
        if slots:put(w-22,2,'装备栏位  '+slots[1],AQUA)
        used=[j for j,line in enumerate(lines) if j and line.strip()]
        capacity=h-7
        offset=min(self.inv_offset or 0,max(0,len(used)-capacity))
        if len(used)>capacity:
            if self.inv_offset is None:
                selected=next((i for i,j in enumerate(used) if screen.buffer[j][0].bg=='brightblack'),0)
                offset=max(0,selected-capacity+1)
            if offset:button(2,5,12,'inv-offset:0','上段')
            if offset+capacity<len(used):button(w-14,5,12,'inv-offset:'+str(len(used)-capacity),'下段')
        for y,j in enumerate(used[offset:offset+capacity],6):
            row=lines[j].strip()
            if re.match(r'^[A-Za-z] [+\-*#] ',row):
                button(2,y,w-4,'item:'+row[0],f'({row[0]})  '+tr_text(row[4:]),screen.buffer[j][0].bg=='brightblack')
            elif 'go to first with' in row:
                title,shortcut=row.split('(go to first with ',1)
                put(3,y,tr_text(title)+'    按 '+shortcut[:-1]+' 定位',AQUA)
            else:put(3,y,tr_text(row),MUTED)

    def compact(self,g,screen,cols,rows):
        self.hits.clear()
        x=(cols-90)//2
        out=['\033[0m\033[?25l\033[2J']
        details=None if self.english else item_zh.detail_rows(screen.display,zh.translate) or {}
        lines=screen.display
        if self.group==',' or self.root and self.command in ('\x18','\\','e','M','I','a'):
            # Keep the engine's letters and row identity, even when headings change.
            x=(cols-90)//2
            def btn(a,b,n,k,cn,en):
                out.append(self.button(x+a,b,n,k,en if self.english else cn))
            if self.group!=',':
                for i,(k,(name,_)) in enumerate(GROUPS.items()):
                    btn(12*i,0,11,'nav:'+k,name,english.text(name))
            else:btn(0,0,26,'\r','确认拾取 (Enter)','Pick up (Enter)')
            btn(75,0,15,'\x1b','返回 (Esc)','Back (Esc)')
            if self.command=='\x18':
                btn(60,0,15,'!','查看 (!)' if 'to target' in lines[0] else '前往 (!)','Toggle (!)')
            if self.command=='\\':btn(60,0,15,'-','切换已知 (-)','Known (-)')
            if self.command in ('e','M','I','a'):
                key={'e':'\t','M':'\t','I':'!','a':'?'}[self.command]
                btn(60,0,15,key,'切换模式','Mode')
            # The last two native rows may contain page instructions, never discard items.
            items=[i for i in range(1,32) if lines[i].strip() and not lines[i].strip().startswith(('[Up|','[PgDn|','Letters toggle','[Esc]'))]
            if len(items)>rows-2:
                items=[i for i in items if 'select all with' not in lines[i]]
            for j,index in enumerate(items,1):
                raw=lines[index].strip()
                text=(details or {}).get(index,raw if self.english else tr(raw))
                match=re.match(r'^([a-zA-Z-]) [+*#-] ',raw)
                if match:
                    out.append(self.button(x,j,90,'item:'+match[1],text,screen.buffer[index][1].bg=='brightblack'))
                else:out.append(at(x,j,text,MUTED,PAPER,90))
            if len(items)<rows-1:
                last=rows-1
                if self.group!=',':
                    for i,(name,_) in enumerate(GROUPS[self.group][1]):
                        btn(i*17,last,16,'tab:'+str(i),name,english.text(name))
                btn(55,last,17,'\x1b[5~','上页 (PgUp)','Prev (PgUp)')
                btn(73,last,17,'\x1b[6~','下页 (PgDn)','Next (PgDn)')
            return ''.join(out)+'\033[0m'
        for j in range(32):
            if j==0 and self.root and self.group=='X' and self.command=='X' and not self.empty:
                # In the 32-row layout preserve map cells and the cursor coordinates.
                coords=re.search(r'\(\d+, \d+\)',screen.display[0])
                out.append(at(x,j,coords[0] if coords else '',GOLD,PAPER,11))
                out.append(self.map_hint(x+11,j,79))
            elif self.root and self.group=='X' and self.command=='X' and j:
                self.map_row(x,j,j,lines[j])
                out.append(f'\033[{j+1};{x+1}H'+zh.row(screen.buffer[j],False))
            elif details and j in details:out.append(at(x,j,zh.clip(details[j],90)))
            else:out.append(f'\033[{j+1};{x+1}H'+zh.row(screen.buffer[j],not self.english and not (self.group!=',' and self.command=="X" and j),hero=g.hero))
        if rows>32:out.append(self.button(x,32,15,'\x1b','返回 (Esc)'))
        if not screen.cursor.hidden:
            out.append(f'\033[{screen.cursor.y+1};{x+screen.cursor.x+1}H\033[?25h')
        return ''.join(out)

    def overview(self,lines,w,put,button,g,x,y,h):
        def value(field):
            m=re.search(r'\b'+field+r':\s*(\S+)', ' '.join(lines[1:4]))
            return m[1] if m else '—'
        tr_text=(lambda s:s) if self.english else tr
        put(3,4,lines[0].split('Turns:')[0].strip() if self.english else zh.title(lines[0].split('Turns:')[0].strip()),GOLD)
        put(w-28,4,'等级 '+value('XL')+'    金币 '+value('Gold'),AQUA)
        draw_meters(put,3,6,w//2,value('Health'),value('Magic'),en=self.english)
        for i,(name,key) in enumerate([('力量','Str'),('智力','Int'),('敏捷','Dex'),('护甲','AC'),('闪避','EV'),('格挡','SH')]):
            put(3+i*((w-4)//6),8,name+' '+value(key),PALE,PAPER,(w-4)//6)
        if self.tab==0:
            paper_doll.draw(self,g,lines,x,y,w,h,put,button)
            return
        put(3,10,'抗性与恢复',AQUA)
        put(w//2,10,'当前装备    /    点击查看详情',AQUA)
        for j,row in enumerate(lines[5:16],11):
            key,_,n=row[:24].strip().partition(' ')
            put(3,j,key if self.english else RES.get(key,key),MUTED,PAPER,12)
            put(15,j,n.strip() if self.english else n.strip().replace('/turn','/回合'),PALE,PAPER,w//2-16)
            equip=row[24:].strip()
            if not equip:continue
            if re.match('[A-Za-z] - ',equip):
                button(w//2,j,w//2-3,"item:"+equip[0],equip[:4]+tr_text(equip[4:]))
            else:put(w//2+2,j,equip if self.english else SLOTS.get(equip.strip('()'),tr(equip))+'    —',MUTED)
        for j,row in enumerate(lines[17:21],23):
            code,_,content=row.partition(':')
            if not row.strip():continue
            name={'%':'被动','@':'状态','A':'天赋','a':'能力'}.get(code,code)
            put(3,j,row if self.english else name+'    '+'、'.join((traits.brief(v) if code=='A' else None) or tr(v) for v in content.split(',')),PALE)
