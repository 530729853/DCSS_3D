"""Portable console frontend for DCSS 0.35."""
import os,sys,time,ctypes,math,re
from session import ROOT,Game,profile,marker,map_hud,read_meters,c,e,w,MAGIC_GUIDE,TRAVEL_MS
import passage,faith,english,shop,interaction,portal_zh
from concurrent.futures import ThreadPoolExecutor
import localize,item_zh,event_zh,event_controls
from lobby import Lobby,page,save_identity
if os.name=='nt':
    import msvcrt
    from lobby_input import Input
else:
    import fcntl,termios,tty
    from lobby_input import LinuxInput as Input
from game_audio import GameAudio
from dashboard import Dashboard,at,draw_meters
from display_grid import Display,viewport
import plans as m
from render import scene
from monster_ui import Inspector
from wcwidth import wcwidth,wcswidth

def send(s):
    sys.stdout.write(s)
    sys.stdout.flush()

def trim(s,n):
    result=''
    for ch in s:
        size=wcwidth(ch)
        if size<0:continue
        if n<size:break
        result+=ch;n-=size
    return result

def readkey():
    if not msvcrt.kbhit():return ''
    k=msvcrt.getwch()
    if k not in ('\x00','\xe0'):return k
    return {';':'F1','<':'F2','=':'F3','>':'F4','?':'F5','@':'F6','A':'F7','B':'F8','H':'\x1b[A','P':'\x1b[B','K':'\x1b[D','M':'\x1b[C',
            'G':'\x1b[H','O':'\x1b[F','I':'\x1b[5~','Q':'\x1b[6~','S':'\x1b[3~'}.get(msvcrt.getwch(),'')

HELP='''地牢爬行：石头汤    /    操作指南                                     F1 返回

第一人称    w / s  前进、后退       a / d  转向       z / c  平移
            走向敌人即攻击，朝门移动即可开门。空格攻击相邻目标。
            o 自动探索，Tab 自动战斗（每按一次，接近敌人或攻击一次）。
            英文句号等待，e 使用脚下楼梯，< 和 > 直接上行或下行。
            I 人物   i 背包   B 魔法   X 地图   L 记录   , 拾取
            点击怪物头顶 [i]、血条或下方名字查看详情，Esc 返回。
            小写 x 移动光标，v 查看详情。f 射击，F 选投掷物，V 唤起。
            大写 Z 施法，方向键瞄准，空格确认。无有效目标时再按 Z 可强制施法。
            底栏菜单用标签或数字切换，Esc 返回。原版 F2 下按 I 看法术。
            Q 保存退出。瞄准中 Q 选择备投动作。系统菜单 ~ 中 S 保存，Q 放弃角色。

原版界面    F2 或反引号切换。方向、施法、装备等均用原版按键。
            小写 q 喝药，z 施法，w 持用，W 穿甲，大写 S 保存退出。
            注意大写 Q 在原版中是放弃角色。不要用它保存。
            F3 切换中文和英文。F4 在第一人称中重新读取地形。
            {zoom}

开场和建角可用鼠标左键选择，F3 切换语言。升级、陷阱等弹窗按原版键位操作，留意大小写。
独立巫师存档，不计分。切勿同时打开同一角色的两个实例。'''

def opening_guide(cols,rows,used,grid,zh):
    # Only use free rows below the menu, including when saves fill the list.
    if zh:
        keys='F5 缩小字体    F6 放大字体    F7 恢复 235×56' if grid else '使用当前终端的快捷键调整字号'
        detail='缩小字体能提高第一人称画面的分辨率，显示更多细节。'
        controls='W/S 前后    A/D 转向    Z/C 平移    F1 帮助    F2 原版    F3 中英'
        if rows<32:detail='进入迷宫前，请按 F5 缩小字体或放大窗口至 32 行。' if grid else '进入迷宫前，请将窗口放大至 32 行。'
    else:
        keys='F5 Smaller font    F6 Larger font    F7 Reset 235x56' if grid else 'Use your terminal font shortcuts'
        detail='Smaller text increases first-person resolution and detail.'
        controls='W/S Move    A/D Turn    Z/C Strafe    F1 Help    F2 Classic    F3 Language'
        if rows<32:detail='Resize to 32 rows before entering the dungeon.'
    lines=[('255;192;94','DCSS 3D    /    '+keys),('193;212;228',detail),('104;225;203',controls)]
    count=min(len(lines),rows-used)
    start=rows-count+1-int(rows-used>count+1)
    result=[]
    for j,(color,text) in enumerate(lines[:count]):
        x=(cols-90)//2+1
        pad=(90-wcswidth(text))//2
        result.append(f'\033[{start+j};{x}H\033[0;48;2;5;12;22;38;2;{color}m'+' '*pad+text+' '*(90-pad-wcswidth(text))+'\033[0m')
    return ''.join(result)

def raw(g,zh,cols,rows,manual,error,grid=None):
    out=['\033[0m\033[?25l\033[2J']
    left=(cols-90)//2+1;top=max(1,(rows-32)//2+1)
    with g.lock:
        screen=g.screen
        display=screen.display
        opening=any('Enter your name:' in line for line in display[:6])
        used=max((j+top for j,line in enumerate(display) if line.strip()),default=0)
        if rows<32 and (not opening or used>=rows):return ''
        mapview=map_hud(display)
        details=item_zh.detail_rows(display,localize.translate) if zh and not mapview else None
        wrapped={}
        if zh and mapview:
            # The original message pane wraps the same dialogue as the popup.
            for j,group in event_zh.groups(display[21:]):
                if len(group)<2:continue
                text=localize.message(' '.join(group),g.hero)
                if not re.search('[一-龥]',text):continue
                parts=list(item_zh.wrap(text))
                if len(parts)<=len(group):
                    for offset in range(len(group)):
                        wrapped[21+j+offset]=parts[offset] if offset<len(parts) else ''
        for j,s in enumerate(display[:rows]):
            if j in wrapped:
                out.append(f'\033[{top+j};{left}H\033[0m'+wrapped[j])
                continue
            if details and j in details:
                start=0 if details[j].startswith(' ') else len(s)-len(s.lstrip())
                style=localize.front.fmt(screen.buffer[j][min(start,89)])
                out.append(f'\033[{top+j};{left}H'+style+trim(details[j],90-start)+'\033[0m')
                continue
            if j>=21 and s.strip(' _').startswith(('ZVIEW','ZOBJ','ZVIT','> vz3(','ZFAIL','MAP0','MAP1','MAP2','MAP3','MAP4','MAP5','MAP6','DEF')):continue
            out.append(f'\033[{top+j};{left}H'+localize.row(screen.buffer[j],zh,37 if mapview and j<21 else 0,g.hero))
        cur=screen.cursor
        if opening and not error and used<rows:
            out.append(opening_guide(cols,rows,used,grid,zh))
        elif rows>32:
            status=error or ('原版按键  /  S 保存   F2 返回第一人称' if manual else 'DCSS 原版交互  /  按提示完成选择后返回第一人称')
            if details and ' - ' in display[0] and any('(i)nscribe' in s for s in display):status='物品详情   Esc 返回背包   F3 查看英文原文和搜索词'
            footer=status if details else status+'   F1 操作   F3 中英'
            if not zh:footer=(error or ('Classic controls   S Save   F2 First person' if manual else 'Follow the prompt to resume'))+'   F1 Help   F3 Language'
            out.append(f'\033[0m\033[{rows};1H\033[36m'+trim(footer,cols))
        if not cur.hidden:out.append(f'\033[{top+cur.y};{left+cur.x}H\033[?25h')
    return ''.join(out)

def hud_meters(g,x,y,pitch):
    out=[]
    flash=hasattr(g,'spell_fx') and g.spell_fx.flash(time.monotonic())
    def put(col,row,text,fg,bg='050c16',n=None):
        if flash and col>=x+pitch:
            fg='fff0ad'
            bg='a13947' if n else '56202f'
        out.append(at(col,row,text,fg,bg,n))
    hp,mp=getattr(g,'visible_meters',None) or (g.hptext,g.mptext)
    draw_meters(put,x,y,pitch,hp,mp,gap=3,en=getattr(g,'english',False))
    return ''.join(out)+'\033[48;2;5;12;22m'

def shortcut_row(x,y,room,keys,accent):
    out=[]
    gap=2 if room>=64 else 1
    pad='' if room<60 else ' '
    separator='' if room<50 else ' '
    for key,label in keys:
        cap=pad+key+pad
        text=separator+label
        size=wcswidth(cap+text)
        if size>room:continue
        out.append(at(x,y,cap,'091725',accent))
        out.append(at(x+wcswidth(cap),y,text,'f3f8ff','050c16'))
        x+=size+gap
        room-=size+gap
    return ''.join(out)

def panel(g,width,height,top,left,hint_zoom):
    en=getattr(g,'english',False)
    x,y,d=g.x,g.y,g.direction
    e.reveal(x,y)
    span=min(37,width-53)
    out=['\033[48;2;5;12;22m']
    def put(j,i,s,color='193;212;228'):
        out.append(f'\033[{top+height+j};{left+i}H\033[38;2;{color}m'+s)
    for j in range(8):put(j,0,' '*width)
    def line(j,s,color='193;212;228'):
        text=english.text(s) if en else s
        n=width-span-4
        if wcswidth(text)>n:
            tail=('… [L]' if j==2 else '…')
            text=trim(text,n-wcswidth(tail))+tail
        put(j,1,text,color)
    gold='255;192;94';mint='104;225;203';dim='124;154;174'
    head=('东','东南','南','西南','西','西北','北','东北')[d]
    room=width-span-4
    pitch=min(54,room//2)
    if en:
        head=('E','SE','S','SW','W','NW','N','NE')[d]
        region=w.LONG[g.world.index].replace('_',' ').title() if 0<=g.world.index<len(w.LONG) else g.world.branch
        line(0,f'{g.world.branch}  /  {region}   {head}  ({x-1},{y-1})',gold)
    else:line(0,f'{g.world.branch}  /  {m.place.name}   {w.PLACES[g.world.styles[y,x]].name}   {head}  ({x-1},{y-1})',gold)
    out.append(hud_meters(g,left,top+height,pitch))
    travelling=getattr(g,'travel_clock','')
    meta=f'时间 {travelling or g.clock}   {g.title}'
    if en:meta=f'Time {travelling or g.clock}   {g.title_en}'
    inline=room-2*pitch>=wcswidth(meta)
    if inline:put(1,1+2*pitch,meta,mint)
    if en:line(2,'Travelling. Press any key to stop.' if travelling else g.log_en or 'Walk into doors to open them or enemies to attack.')
    else:line(2,'自动行进中，按任意键停止。' if travelling else g.log or '朝门移动可开门，朝敌人移动可攻击。')
    line(3,g.describe(),'246;145;108' if g.mobs else dim)
    u,v=e.DIRECTIONS[d]
    here=e.LEVEL[y][x]
    hint={'<':'脚下有上行楼梯或出口   < 上行','>':'脚下有下行楼梯   > 下行','O':'脚下有传送入口   > 进入','&':'脚下有祭坛'}.get(here)
    if g.coach:
        if (x+u,y+v) in g.mobs:hint='正前方有敌人，空格攻击，s 后退。留意借机攻击。'
        elif (x,y) in g.loot:hint='脚下有物品，按英文逗号拾取，按 i 查看背包。'
        elif e.CLOSED[y+v,x+u]:hint='面朝门按 w 开门，再按一次通过。'
        elif g.feature!='exit_dungeon' and hint:hint+='   e 使用'
        else:hint=g.coach
    if travelling:
        out.append(shortcut_row(left,top+height+5,room,[('Esc','Stop travel' if en else '停止自动行进')],'ffac67'))
    else:
        if hint or e.CLOSED[y+v,x+u]:line(4,hint or '前方是门，w 开门',gold)
        else:
            moves=[('w/s','前后'),('a/d','转身'),('z/c','平移'),('空格','攻击'),('Z','施法')]
            if en:moves=[('w/s','Move'),('a/d','Turn'),('z/c','Strafe'),('Space','Attack'),('Z','Cast')]
            out.append(shortcut_row(left,top+height+3,room,moves,'83dacf'))
        keys=[('o','自动探索'),('Tab','自动战斗'),('X','地图寻路')]
        keys.extend([('F1','帮助'),('F2','原版'),('e','楼梯'),('.','等待'),('Q','保存退出')])
        if en:keys=[('o','Auto-explore'),('Tab','Auto-fight'),('X','Travel'),('F1','Help'),('F2','Classic'),('e','Stairs'),('.','Wait'),('Q','Save & quit')]
        out.append(shortcut_row(left,top+height+5,room,keys,'ffd078'))
        extra=f'{hint_zoom}   {width}×{height}'
        if room>=100+wcswidth(extra):put(6,room-wcswidth(extra)+1,extra,dim)
    focus=g.focus()
    if focus and not inline and wcswidth(focus+'   '+meta)>room:
        meta=travelling or str(g.clock)
    line(7,(focus or 'DCSS 0.35   /   独立巫师存档 · 不计分') if inline else (focus+'   '+meta if focus else meta),dim)
    for j in range(8):
        for i in range(span):
            u,v=x+i-span//2,y+j-4
            if (u,v) not in e.SEEN:continue
            ch=e.LEVEL[v][u]
            color=dim if ch=='#' else ('50;81;100' if ch=='.' else mint)
            if ch in "+'":ch='+' if e.CLOSED[v,u] else '/';color=gold
            if ch in '≈§∩':ch={'≈':'~','§':'~','∩':'$'}[ch]
            if (u,v) in g.loot:ch=g.loot[u,v];color=gold
            if (u,v) in g.plants:ch=g.plants[u,v];color='126;189;94'
            if (u,v) in g.mobs:ch=g.mobs[u,v];color='255;90;61'
            if (u,v)==(x,y):ch='@';color=gold
            elif (u-x,v-y)==e.DIRECTIONS[d] and ch=='.':ch='*';color=gold
            put(j,width-span+i,ch,color)
    return ''.join(out)

def event_lines(display):
    # Only the in-game message pane. Leave full-screen menus and targeting intact.
    if event_controls.death_prompt(display):return event_controls.active(display)
    if 'Health:' not in display[2]:return []
    if not map_hud(display) and event_controls.pause_kind(display) not in ('more','continue'):return []
    lines=event_controls.active(display)
    if event_controls.targeting(lines):return []
    return lines

def popup(lines,zh,width,height,top,left,dash=None,guide='',review=False,offset=0,native=None,religion=None):
    more=lines[-1].startswith('--more--')
    body=lines[:-1] if more else lines
    if religion:
        title,body,controls=religion
    elif lines[-1]==event_controls.DEATH:
        title='死亡确认' if zh else 'Confirm death'
        if zh:
            body=body[:-1]+['你受到了致命伤。确认死亡将结束本局，无法继续此角色。',
                            '按大写 Y 确认死亡，或按大写 N 在原地复活。']
            controls=[event_controls.DEATH_CHOICES]
        else:
            body=body[:-1]+['Die and end this run, or revive here?']
            controls=[[('Y','Die (Y)'),('N','Revive (N)')]]
    elif more and 'You die...' in body:
        title='角色死亡' if zh else 'You die...'
        body=[s for s in body if s!=event_controls.DEATH]
        controls=[[(' ','继续 (空格)' if zh else 'Continue (Space)')]]
    elif review:
        title='教程回顾'
        controls=[[('\r','返回大厅 (任意键)')]]
    elif guide=='notice' or (more and portal_zh.notice(body)):
        timed=portal_zh.notice(body)
        title=('限时入口' if zh else 'Timed entrance') if timed else ('地牢消息' if zh else 'Dungeon messages')
        controls=[[(' ','继续 (空格)' if zh else 'Continue (Space)')]]
        if timed:body=[' '.join(body)]
        else:body=event_zh.joined(body)
        if zh:body=[localize.translate(s) for s in body]
    elif guide:
        title=guide
        controls=[[(' ','继续 (空格)')]]
    elif native:
        if isinstance(native[0],tuple):
            title,_,controls=event_controls.controls(body,False)
            if len(native)>2 or len(controls)!=1 or [k for k,_ in controls[0]]!=['Y','N']:
                title='确认操作'
                controls=[native]
        else:
            title='旅行目的地' if body[-1].startswith('Where to?') else '选择物品类别' if body[-1].startswith('Which item class') else '请选择'
            if body[0]=='点击法术或按对应字母选择。':title='施放法术'
            controls=native
    else:
        title,translated,controls=event_controls.controls(event_zh.joined(body),more,not zh)
        if zh:body=translated
        if more and any('kneel at the altar' in s or 'welcomes you' in s for s in body):
            title='祭坛祈祷'
            if any('welcomes you' in s for s in body):
                title='信奉神明'
                body=[s for s in body if not s.startswith('You kneel at the altar')]
    if not zh:
        title=english.text(title)
        body=english.paragraphs(body)
    def message_text(s):
        if religion or guide or review or not zh or title=='限时入口':return s
        if s=='Die?':return '是否确认死亡？'
        if s=='You die...':return '你死了。'
        if s=='Are you sure you want to leave the Dungeon?':return '确定要离开地牢吗？'
        if s.startswith('Increase (S)trength'):return '请选择要提升的属性。'
        if s=='Uppercase letters only, please.':return '请使用大写字母。按住 Shift 再按对应字母。'
        if s=='Your experience leads to an increase in your attributes!':return ''
        if s=='Are you sure you want to leave the Dungeon? This will make you lose the game!':
            return '确定离开地牢吗？现在离开会输掉本局游戏。'
        if s.startswith('Really walk onto ') and 'trap?' in s:
            trap=s.split('onto ',1)[1].removeprefix('that ').rstrip('?')
            name=localize.translate(trap)
            return f'确定要踏入「{name}」吗？'
        if level:=re.fullmatch(r'You have reached level (\d+)!',s):return f'你已升至 {level[1]} 级！'
        if title=='选择建造地形':return s
        return localize.translate(s)
    span=min(70,width-12)
    content=[]
    for line in body:
        s=message_text(line)
        while s:
            part=trim(s,span)
            if len(part)<len(s) and part.rfind(' ')>len(part)//2:part=part[:part.rfind(' ')]
            content.append(part)
            s=s[len(part):].lstrip()
    # Reserve space for the last row (confirm/cancel) on every page.
    limit=max(2,(height-12)//2)
    if len(controls)>limit:
        count=limit-2
        pages=math.ceil((len(controls)-1)/count)
        start=(offset%pages)*count
        controls=controls[:-1][start:start+count]+[controls[-1]]
        controls+=[[('prev:options','上一页'),(None,f'{offset%pages+1} / {pages}'),('next:options','下一页')]]
    capacity=max(1,height-6-2*len(controls))
    if len(content)>capacity:
        count=max(1,capacity-2)
        pages=math.ceil(len(content)/count)
        index=(getattr(dash,'text_offset',-1)%pages)
        content=content[index*count:(index+1)*count]
        controls=[[('prev:text','上段'),(None,f'{index+1} / {pages}'),('next:text','下段')]]+controls
    if not zh:
        controls=[[(key,english.text(label)) for key,label in row] for row in controls]
    gold='242;192;111';mint='112;224;206';white='224;232;240'
    title=trim(title,span)
    border='+'+'-'*(span+4)+'+'
    box=[(border,gold),(title,gold),('',white),*((s,white) for s in content),('',white),*[('',mint)]*(2*len(controls)-1),(border,gold)]
    x=left+(width-len(border))//2
    y=top+(height-len(box))//2
    out=['\033[0;48;2;10;21;33m']
    for j,(s,color) in enumerate(box):
        if s!=border:
            pad=span+4-wcswidth(s)
            indent=2 if religion and s!=title else pad//2
            s='|'+' '*indent+s+' '*(pad-indent)+'|'
        out.append(f'\033[{y+j};{x}H\033[38;2;{color}m'+s)
    for i,choices in enumerate(controls):
        out.append(event_controls.buttons(dash or Dashboard(),x+2,y+len(box)-3-2*(len(controls)-1-i),span,choices))
    return ''.join(out)+'\033[0m'

def cast_aim(game,dash,width,height,left,top,now):
    """Point the preview at Crawl's cursor without changing the walking pose."""
    with game.lock:
        screen=game.screen
        cx,cy=screen.cursor.x,screen.cursor.y
        lines=event_controls.active(screen.display)
        inset=[]
        for j in range(1,20):
            inset.append(f'\033[{top+j};{left+width-21}H\033[0;36m|')
            for i in range(7,26):
                cell=screen.buffer[j][i]
                if (i,j)==(cx,cy):inset.append('\033[0;30;103mX')
                elif (i,j)==(16,10):inset.append('\033[0;96m@')
                else:inset.append(localize.front.fmt(cell)+cell.data)
            inset.append('\033[0;36m|')
    x,y,d=game.state
    dx,dy=cx-16,cy-10
    angle=math.atan2(dy,dx)*4/math.pi if dx or dy else d
    chars,rgb=scene((x,y,angle),width,height,now)
    _,view=e.paint(chars,rgb,None,True,top,left)
    info=next((s for s in reversed(lines) if s.startswith('Aiming: ')),'')
    if game.spell_fx.pending:game.spell_fx.aim(info,dx,dy)
    spell=event_zh.spell_names(info[8:].split(' (')[0])
    source=next((s for s in reversed(lines) if s.startswith(('Fire:','Throw:','Hit:','Blink to where','Aiming:'))),'')
    looking=event_controls.targeting(lines)=='look'
    match=re.search(r'(\d+)% to hit',' '.join(lines))
    chance=re.search(r'chance to affect: (\d+%)',' '.join(lines))
    accuracy='    命中率 '+match[1]+'%' if match else ''
    pos=x+dx,y+dy
    target=event_controls.entities.actor_label(game.actors[pos]) if pos in game.actors else ('自己' if not dx and not dy else '地格')
    en=getattr(game,'english',False)
    if en:
        spell=info[8:].split(' (')[0]
        target=game.actor_name(game.actors[pos]) if pos in game.actors else ('self' if not dx and not dy else 'tile')
        accuracy='    Hit '+match[1]+'%' if match else ''
    if chance:accuracy+=('    Effect ' if en else '    生效概率 ')+chance[1]
    if looking:spell='Inspect' if en else '查看'
    elif source.startswith('Blink to where'):spell='Blink' if en else '闪现落点'
    elif source and not source.startswith('Aiming:'):
        action,_,name=source.partition(':')
        spell=source if en else {'Fire':'射击','Throw':'投掷','Hit':'近战'}[action]+' '+localize.translate(name)
    elif info and not en:
        name=info[8:].split(' (')[0]
        spell={'Throw Flame':'投掷火焰','Charm':'魅惑','Thunderbolt':'雷霆','Phantom Mirror':'幻影镜'}.get(name,localize.translate(spell))
    from dashboard import at,GOLD,AQUA
    out=['\033[?25l',view,*inset,at(left+width-22,top-1,'  @ You    X Target' if en else '  @ 自己    X 目标',AQUA,width=21)]
    if dx or dy:
        out.append(f'\033[{top+round(.425*height)};{left+width//2-2}H\033[0;93m[ + ]')
    base=top+height-1
    for j in range(8):out.append(at(left-1,base+j,'',width=width))
    out.append(at(left+1,base,f'Aim   {spell}    Target  {target}    Range {max(abs(dx),abs(dy))}'+accuracy if en else '瞄准    '+spell+'    目标  '+target+f'    距离 {max(abs(dx),abs(dy))} 格'+accuracy,GOLD,width=width-4))
    detail=game.monster_info(pos) if pos in game.mobs else '方向键移动目标，右上角显示瞄准范围和落点。确认后恢复原先朝向。'
    out.append(at(left+1,base+1,english.text(detail) if en else detail,AQUA,width=width-4))
    out.append(event_controls.buttons(dash,left+1,base+3,width-4,[('y','左上'),('k','上'),('u','右上'),('h','左'),('l','右'),('b','左下'),('j','下'),('n','右下')]))
    actions=[('v','Inspect (v)' if en else '查看 (v)'),('.','Travel (.)' if en else '前往 (.)')] if looking else [('\r','Confirm (Space)' if en else '确认目标 (空格)')]
    if any('Q - select action' in s for s in lines):actions.append(('Q','Action (Q)' if en else '选择动作 (Q)'))
    actions.append(('\x1b','Cancel (Esc)' if en else '取消 (Esc)'))
    out.append(event_controls.buttons(dash,left+1,base+5,width-4,actions))
    pitch=min(54,(width-4)//2)
    out.append(hud_meters(game,left-1+width//2-pitch,base+7,pitch))
    return ''.join(out)+'\033[0m'

def play(game,grid=None,mouse=None,removed=''):
    music=GameAudio()
    try:
        return play_loop(game,grid,mouse,removed,music)
    finally:
        music.stop()

def play_loop(game,grid,mouse,removed,music):
    lobby=Lobby(music)
    if mouse:mouse.sound=music.cue
    lobby.removed=removed
    dash=Dashboard()
    inspector=Inspector()
    opening=None
    guide=''
    guide_lines=[]
    return_home=False
    pause=''
    review=False
    finished=False
    surface_shown=False
    stair_key=""
    dying=False
    target_kind=''
    casting=''
    meter_flash=False
    native=None
    religion=None
    option_page=0
    animate=0
    manual=helping=dead=False
    saved_menu=None
    overlay=''
    stats_open=False
    focus=None
    zoom='使用当前终端的字号快捷键，字体越小，画面分辨率越高。'
    hint='终端调字号'
    if grid:
        zoom='F5 缩小字体   F6 放大字体   F7 恢复 235×56'
        hint='F5- F6+ F7复原'
        if grid.terminal:zoom+='   （Ctrl - / + 调字号）'
    zh=not english.read(game.work)
    def language():
        game.english=dash.english=lobby.english=not zh
        return (zoom,hint) if zh else (('F5 Zoom out   F6 Zoom in   F7 Reset 235×56','F5- F6+ F7 Reset') if grid else ('Use your terminal shortcuts to zoom.','Terminal zoom'))
    current_zoom,current_hint=language()
    last=origin=size=None
    began=-1.;duration=.2
    build=None
    mode='loading';error=''
    painted=-1;redraw=True;blocked=False
    next_frame=0
    sent_at=0
    preset=True
    def switch_language():
        nonlocal zh,current_zoom,current_hint,redraw,last,painted
        zh=not zh
        current_zoom,current_hint=language()
        if not english.save(game.work,not zh):
            lobby.warning='语言设置仅本次有效。' if zh else 'Language changed for this session only.'
        dash.hits.clear()
        dash.frame=None
        redraw=True
        last=None
        if mode=='event' and (native or religion):painted=-1

    def resize_message():
        return '\033[H'+('请将终端放大至至少 90 列 × 32 行。' if zh else 'Resize the terminal to at least 90 columns by 32 rows.')+'\033[2;1H'+current_zoom

    def display_key():
        nonlocal size,preset
        target=lobby if lobby.kind and not helping else dash
        key=mouse.read(target) if mouse and (mouse.active or os.name!='nt') else readkey()
        if key=='F8' and (target is not lobby or lobby.kind!='home'):return ''
        if key in ('wheel-up','wheel-down'):
            if pause:return ''
            if mode=='view' and not dash.group:return ''
            key='\x1b[A' if key=='wheel-up' else '\x1b[B'
        if grid and key in ('F5','F6','F7'):
            preset=key=='F7'
            if preset:grid.fit_view(reset=True)
            else:grid.change(key)
            size=None
            return ''
        return key

    while game.pty.isalive():
        now=time.monotonic()
        dims=os.get_terminal_size()
        if dims!=size:
            size=dims;redraw=True;last=None;lobby.invalidate()
            send('\033[0m\033[?25l\033[2J')
        cols,rows=dims
        if cols<90 or rows<28 or (rows<32 and game.state and not helping):
            display_key()
            send(resize_message())
            time.sleep(.15);continue
        if helping:
            lobby.invalidate()
            if redraw:
                dash.hits.clear()
                send('\033[0m\033[2J\033[H'+(HELP if zh else english.HELP).format(zoom=current_zoom).replace('\n','\r\n')+dash.button(1,22,18,'F1','返回 (F1)')+'\033[0m');redraw=False
            k=display_key()
            if k=='F3':switch_language()
            elif k:helping=False;redraw=True;last=None
            time.sleep(.02);continue
        if game.seq!=painted and now-game.changed>.035 and now-sent_at>.035:
            with game.lock:
                display=game.screen.display
                painted=game.seq
                focus=next((i for i in range(1,32) if game.screen.buffer[i][1].bg=='brightblack'),None)
                shop_focus=None
                if display[0].strip().startswith('Welcome to '):
                    shop_focus=next((i for i in range(1,30) if game.screen.buffer[i][1].bg=='brightblack'),None)
                option_page=0
                dash.text_offset=-1
                target_kind=''
                pause=event_controls.pause_kind(display)
                native=event_controls.native_prompt(display,not zh) if game.state and not manual and not error else None
                religion=faith.dialog(display,game.screen,not zh) if game.state and not manual and not error else None
                if religion and dash.group=='I' and dash.command=='^':
                    # The character tab owns its navigation, even when switching
                    # between native pages of the same deity.
                    religion=None
                elif religion:
                    dash.reset()
                    dash.text_offset=0
                dying=bool(game.state and not manual and not error and
                           (event_controls.death_prompt(display) or native and native[0]==[event_controls.DEATH]))
                if pause=='more' and 'You die...' in ' '.join(event_controls.active(display)):dead=True
                if dying:
                    game.visible_meters=None
                    dash.reset()
                    guide=''
                    if not game.hptext.startswith('0/'):game.combat.hurt=now
                    hp=re.search(r'Health:\s*-?\d+/(\d+)',display[2])
                    game.hptext='0/'+(hp[1] if hp else game.hptext.split('/')[-1])
                    game.log_en='Fatal injury. Choose whether to end this run.'
                    game.log='你受到了致命伤，请选择是否结束本局。'
                elif pause=='more' and 'You die...' in ' '.join(event_controls.active(display)):
                    music.passage('death')
                    game.log_en='You die...'
                    game.log='角色已死亡。'
                review=bool(game.state and not manual and pause=='exit' and
                            (re.match(r'第 [1-5] 课回顾',display[0].strip()) or
                             game.teaching['tutorial death'] in ''.join(display)))
                opening=None
                kind=page(display) if not game.state else ''
                music.update(kind)
                if kind=='home':game.coach=guide=''
                if kind in ('welcome','lessonstart'):
                    intro=''.join(display[21:])
                    game.coach=next((t for i,t in enumerate((
                        'a/d 转向   w/s 前后   z/c 平移   * 朝向',
                        '空格近战   f 瞄准   . 等待   5 休息',
                        '英文逗号拾取   i 背包   I 查看人物',
                        MAGIC_GUIDE,
                        '> 神坛   I → 4 信仰   B → 3 能力'),1) if f'第 {i} 课' in intro),
                        'w/s 前后   a/d 转向   i 背包   B 魔法')
                if kind:
                    styles=[[(game.screen.buffer[j][i].fg,game.screen.buffer[j][i].bg) for i in range(90)] for j in range(32)]
                    if os.name!='nt':
                        # ncurses explicitly paints black where ConPTY uses default.
                        styles=[[(fg,'default' if bg=='black' else bg) for fg,bg in row] for row in styles]
                    opening=(display,styles)
            if game.state and not surface_shown and passage.escaped(display):
                surface_shown=True
                music.passage('exit')
                passage.show('exit',cols,rows,send)
                last=None
                lobby.invalidate()
            # On resume Crawl may pause before the first ready() and before
            # drawing @. Buffer only passive messages, never answer a choice.
            if (not game.state and not kind and pause=='more' and 'Health:' in display[2]
                    and not manual and not error and guide in ('','notice')):
                pending=[s for s in event_controls.active(display) if not s.startswith('--more--')]
                if pending and 'You die...' not in pending:
                    guide='notice'
                    guide_lines.extend(pending)
                    mode='loading'
                    game.pty.write(' ')
                    sent_at=time.monotonic()
                    continue
            if guide and not game.state and pause=='more' and not kind and 'Health:' in display[2] and not manual and not error:
                # Some starts have a second page before ready() can supply the scene.
                for msg in event_controls.active(display):
                    if not msg.startswith(('--more--','Welcome, ','Press ? for ')) and msg not in guide_lines:
                        guide_lines.append(localize.translate(msg) if zh else msg)
                mode='loading'
                game.pty.write(' ')
                sent_at=time.monotonic()
                continue
            if kind in ('lessonstart','welcome') and not manual and not error:
                # Only dismiss the known introductory pause. Render its content
                # locally once ready() has provided the actual 3D scene.
                if kind=='lessonstart':
                    guide='新手教程'
                    guide_lines=event_controls.active(display)
                    if guide_lines and guide_lines[-1]=='--more--':guide_lines.pop()
                else:
                    guide='提示模式'
                    guide_lines=[s for s in game.teaching['welcome'].splitlines()[1:] if s]
                opening=None
                mode='loading'
                if rows<32:
                    send(resize_message())
                    painted=-1
                    time.sleep(.1)
                    continue
                game.pty.write(' ')
                sent_at=time.monotonic()
                continue
            if not manual and display[0].strip().startswith('Pick up what?'):
                dash.reset()
                dash.group=','
                dash.first=display[0].strip()
            if dash.group=='i' and interaction.secondary(display):
                # Use the same picker as the direct read command, including confirmations.
                dash.reset()
            if dash.group:
                dash.observe(display)
            build=None
            mark=marker(display)
            # Wait for the initial ready() marker before accepting input on a partial HUD.
            if not game.state and not mark and not manual and not error and not pause and not kind and map_hud(display) and now-game.changed<.75:
                painted=-1
                time.sleep(.015)
                continue
            if manual or error:game.spell_fx.pending=False
            if casting and not mark and 'Health:' in display[2]:
                prompt=' '.join(event_controls.active(display))
                if re.search(r'miscast|fail to cast|spell fizzles|not enough|enough magic|resists\b|is unaffected|is immune|misses\b|blocks\b|no damage',prompt,re.I):
                    game.spell_fx.notice=prompt
            if mark or manual or error:casting=''
            if casting=='start' and 'Health:' in display[2]:
                prompt=' '.join(event_controls.active(display))
                if prompt.endswith('Confirm with . or Enter, or press ? or * to list all spells.') or prompt.endswith('Cast which spell? (? or * to list)'):
                    casting='choose'
                    game.pty.write('?')
                    sent_at=time.monotonic()
                    continue
            prior=game.state
            travelling=game.travel_clock
            # With no new messages the old ready marker stays visible for many turns.
            if ((not mark or int(mark[1])==game.stamp) and not manual and not error and not native and not pause and not dying
                    and not casting and not event_controls.targeting(event_controls.active(display))
                    and game.travel_frame(display)):
                if mode!='view':last=None
                mode='view'
                if prior!=game.state:
                    origin=prior;began=now;duration=TRAVEL_MS/1000
                    music.director.step(game)
            elif mark and not manual and not error:
                prior=game.state
                old=game.world
                transition=passage.change(old.branch if old else None,mark[2],getattr(game,'feature',''),stair_key)
                stair_key=''
                if not transition and (game.reload or old and old.branch!=mark[2]):
                    send('\033[0m\033[2J\033[HLoading '+mark[2]+' ...' if not zh else '\033[0m\033[2J\033[H正在读取 '+mark[2]+' 的地形和局部建筑…')
                try:
                    if transition or int(mark[1])!=game.stamp or game.reload:
                        if transition:
                            # Only the worker interacts with Crawl. The foreground
                            # renders independent geometry while the map loads.
                            if transition=='enter' and game.camera_files.get(game.save or game.work/'saves'/(mark[4]+'.cs')):
                                music.game=True
                                music.scene=('',0,0)
                            else:music.passage(transition,getattr(game,'feature',''))
                            with ThreadPoolExecutor(max_workers=1) as pool:
                                ready=pool.submit(game.synchronize,display)
                                passage.show(transition,cols,rows,send)
                                if not ready.done():send('\033[HLoading '+mark[2]+' ...' if not zh else '\033[H正在读取 '+mark[2]+' …')
                                ready.result()
                            lobby.invalidate()
                            last=prior=None
                        else:game.synchronize(display)
                        if travelling and old.branch==game.world.branch:
                            delta=game.x-prior[0],game.y-prior[1]
                            if delta in e.DIRECTIONS:
                                game.direction=e.DIRECTIONS.index(delta)
                                game.state=game.x,game.y,game.direction
                        music.sync(game)
                        if guide=='notice':
                            original=' '.join(guide_lines)
                            if not any(original in en for _,en in game.history):
                                game.history.append((localize.translate(original),original))
                        elif game.tips:
                            guide='探索指引'
                            guide_lines=game.tips
                        if guide and old is None:game.log_en='L Message history   F1 Controls';game.log='按 L 回看消息，按 F1 查看第一人称操作。'
                    painted=game.seq
                    now=time.monotonic()
                    if old is game.world and prior and max(abs(prior[0]-game.x),abs(prior[1]-game.y))<=1:
                        origin=prior;began=now;duration=.14 if game.combat.swing>=now-.05 else .21
                        if travelling:duration=TRAVEL_MS/1000
                    else:
                        origin=game.state;began=-1.;last=None
                    if mode!='view':last=None
                    mode='event' if guide else 'view'
                    overlay=''
                    if guide:lines=guide_lines
                    if stats_open and not manual and not error and not guide:
                        mode='stats'
                    stats_open=False
                    if rows<32:continue
                except (RuntimeError,ValueError,KeyError,IndexError,AttributeError) as ex:
                    manual=True;mode='raw';error=('同步暂停，F2 重试。' if zh else 'Sync paused. F2 to retry. ')+str(ex).splitlines()[0][:36]
                    game.reload=True
            else:
                if game.state and not manual:game.travel_clock=''
                lines=event_lines(display) if game.state and not manual and not error else []
                if native:lines=native[0]
                if religion:lines=religion[1]
                if review:
                    lines=[s.strip() for s in display if s.strip()][:-1]
                if pause in ('exit','summary'):dash.reset()
                if game.state and not error:
                    if not manual and 'Health:' in display[2]:
                        target_kind=event_controls.targeting(event_controls.active(display))
                    placement=event_controls.building(display)
                    if placement:
                        # Defer the refresh until the native targeting screen closes.
                        game.reload=True
                        if not manual:build=placement
                if any('Select layers to display:' in line for line in display[21:]) and not manual and not error:
                    lines=event_controls.active(display)
                    target_kind=''
                store=shop.page(display,mode) if game.state and not manual and not error else None
                kind=''
                if not manual and not error and not dash.group and not store and not opening:
                    if game.state:kind=interaction.classify(display,overlay or mode,dead)
                    else:kind=interaction.before_game(display,overlay)
                if kind!=overlay:dash.guide_section=0
                overlay=kind
                mode=store or ('overlay' if kind and not lines else 'event' if lines else 'raw')
                if mode=='event' and game.state and not dying and 'Health:' in display[2]:
                    game.visible_meters=read_meters(display,game.hptext,game.mptext)
                if target_kind in ('aim','look') and not lines and not manual and not error:
                    mode='castaim' if casting else 'aim'
                last=None
            redraw=True
        custom=mode=='raw' and opening and not manual and not error
        loading=mode=='loading' or (mode=='raw' and not game.state and not any(r.strip() for r in display))
        music.observe(dash)
        in_game=game.state and not manual and not error and (mode in ('view','event','shop','shop_detail','shop_spell','overlay','aim','castaim','stats') or dash.group or build or target_kind)
        if not custom:
            if mouse:
                if in_game or pause or mode=='overlay':mouse.enable()
                else:mouse.close()
            if not loading:lobby.invalidate()
        hover=dash.dirty and not redraw
        if dash.dirty:
            dash.dirty=False
            redraw=True
        if loading:
            if redraw or now>=animate:
                send(lobby.render(None,None,cols,rows,now))
                redraw=False
                animate=now+.125
            time.sleep(.015)
            continue
        elif custom:
            if os.name!='nt':music.update(lobby.kind or kind)
            if mouse:mouse.enable()
            if redraw or now>=animate:
                frame=lobby.render(*opening,cols,rows,now)
                if frame:send(frame)
                redraw=False
                animate=now+.125
        elif mode in ('shop','shop_detail','shop_spell','overlay','stats'):
            if redraw:
                w0,h0=viewport(cols,rows,preset)
                left,top=(cols-w0)//2+1,(rows-h0-8)//2+1
                if game.state:
                    a,b=scene(game.state,w0,h0+8,now)
                    _,out=e.paint(a,b,None,True,top,left)
                else:out='\033[0m\033[2J'
                if mode=='stats':card=interaction.stats(dash,game,cols,rows)
                elif mode=='overlay':card=interaction.draw(dash,display,overlay,cols,rows,focus)
                else:card=shop.draw(dash,display,cols,rows,mode!='shop',shop_focus)
                send('\033[?25l'+out+card)
                redraw=False
                last=None
        elif dash.group and not manual and not error and mode!='event':
            if redraw:
                send(dash.draw(game,cols,rows,hover))
                redraw=False
                last=None
        elif mode in ('castaim','aim'):
            if redraw:
                dash.hits.clear()
                w0,h0=viewport(cols,rows,preset)
                left,top=(cols-w0)//2+1,(rows-h0-8)//2+1
                send(cast_aim(game,dash,w0,h0,left,top,now))
                redraw=False
        elif mode=='raw' and manual and saved_menu and saved_menu[0].command=='\x10' and display[0].strip()==saved_menu[1] and not map_hud(display):
            if redraw:
                history=saved_menu[0]
                history.english=not zh
                send(history.draw(game,cols,rows))
                redraw=False
        elif mode=='raw':
            if redraw:
                dash.hits.clear()
                frame=raw(game,zh,cols,rows,manual,error,grid)
                if frame and pause in ('exit','summary','continue'):
                    label='返回大厅 (任意键)' if pause in ('exit','summary') else '继续 (任意键)'
                    frame+=event_controls.buttons(dash,(cols-90)//2,rows-1,90,[('\r',label)])
                if frame and build:frame+=event_controls.placement(game,dash,cols,rows,build)
                elif frame and target_kind in ('aim','look'):
                    frame+=event_controls.target_bar(game,dash,cols,rows,target_kind,event_controls.active(display))
                blocked=not frame
                send(frame or '\033[0m\033[?25l\033[2J'+resize_message())
                redraw=False
            if blocked:
                display_key()
                time.sleep(.03)
                continue
        elif mode=='event' and (redraw or (dying and now>=next_frame and next_frame<=game.combat.hurt+.42)):
            dash.hits.clear()
            w0,h0=viewport(cols,rows,preset)
            left,top=(cols-w0)//2+1,(rows-h0-8)//2+1
            a,b=scene(game.state,w0,h0,now)
            _,out=e.paint(a,b,None,True,top,left)
            send('\033[?25l'+out+panel(game,w0,h0,top,left,current_hint)+popup(lines,zh,w0,h0,top,left,dash,guide,review,option_page,native[1] if native else None,religion))
            next_frame=now+.04
            redraw=False
        elif mode=='view' and (redraw or now>=next_frame):
            if inspector.selected not in game.mobs:inspector.selected=None
            w0,h0=viewport(cols,rows,preset)
            left,top=(cols-w0)//2+1,(rows-h0-8)//2+1
            u=min(1.,max(0.,(now-began)/duration))
            pose=game.state if u>=1 else e.camera(origin,game.state,u)
            pose=game.spell_fx.pose(pose,now)
            a,b=scene(pose,w0,h0,now,math.sin(math.pi*u) if origin[:2]!=game.state[:2] else 0.)
            last,out=e.paint(a,b,last,True,top,left)
            flash=game.spell_fx.flash(now)
            if flash!=meter_flash and not redraw:
                out+=hud_meters(game,left,top+h0,min(54,(w0-min(37,w0-53)-4)//2))
            meter_flash=flash
            if redraw:
                out+=panel(game,w0,h0,top,left,current_hint)
                room=w0-min(37,w0-53)-2
                out+=dash.dock(left,top+h0+4,room)
                out+=inspector.roster(game,dash,left,top+h0+2,room)
            else:
                dash.hits[:]=[hit for hit in dash.hits if hit[1]>=top+h0-1]
            out+=inspector.bars(game,dash,left,top,last)
            if inspector.selected is not None:out+=inspector.card(game,dash,cols,rows)
            send('\033[?25l'+out)
            bow_motion=game.gear.kind=='bow' and now-game.combat.swing<.85
            next_frame=now+(.032 if u<1 or bow_motion or game.combat.moving(now) or game.spell_fx.moving(now) else .085)
            redraw=False
        if mode=='loading' or game.seq!=painted or time.monotonic()-sent_at<.055:
            time.sleep(.008);continue
        k=display_key()
        if not k:time.sleep(.005);continue
        if k=='F3':
            switch_language()
            continue
        if mode=='overlay' and zh and overlay in ('species_help','job_help'):
            if k in ('\x1b[5~','\x1b[A','\x1b[6~','\x1b[B',' '):
                delta=-1 if k in ('\x1b[5~','\x1b[A') else 1
                dash.guide_section=max(0,min(2,dash.guide_section+delta))
                redraw=True
                continue
        if mode=='overlay' and overlay=='acquire' and interaction.confirming(display):
            if k not in ('y','Y','n','N','\x1b','\r'):continue
            k='y' if k in ('y','Y') else 'n'
        if mode=='stats':
            mode='view';last=None;redraw=True
            if k in ('\x1b','\r',' ','@'):continue
        if mode=='view' and game.travel_clock:
            # Ctrl-R only redraws if Crawl stops just before delivery.
            game.pty.write('\x12')
            sent_at=time.monotonic()
            continue
        if mode=='view' and not dash.group and inspector.route(k,game):
            redraw=True
            if inspector.selected is None:last=None
            continue
        if mode in ('castaim','aim') and k==' ' and target_kind!='look':k='\r'
        if mode=='view' and not dash.group and k=='?':k='F1'
        if mode=='event' and k in ('prev:options','next:options','prev:text','next:text'):
            music.cue('翻页')
            delta=1 if k.startswith('next:') else -1
            if k.endswith(':text'):dash.text_offset+=delta
            else:option_page+=delta
            redraw=True
            continue
        if dying:
            # Never forward movement, Escape or repeated attacks to the native
            # yes/no prompt. Escape would accept the wizard's default revival.
            if k in ('Y','N'):
                game.pty.write(k)
                sent_at=time.monotonic()
            continue
        if custom or dash.group or mode in ('event','castaim','aim','shop','shop_detail','shop_spell','overlay'):
            if k=='\r':music.cue('确认')
            elif k=='\x1b':music.cue('取消')
            elif k in ('\x1b[5~','\x1b[6~'):music.cue('翻页')
        if pause and not guide:
            if pause=='more' and game.state:
                music.director.pending+=' '+' '.join(event_controls.active(display))
            k=event_controls.pause_key(pause,k)
            if pause in ('exit','summary') and game.state:finished=True
            if pause=='arena' and k=='\r':return_home=True
        if custom:
            k=lobby.command(k)
            if k.startswith('archive:') and lobby.pending and lobby.kind=='home':
                tag,character=save_identity(lobby.pending)
                try:
                    archived=game.archive_save(character,tag)
                    if not archived:lobby.warning='找不到对应的存档文件。请取消后重新检查角色。'
                except OSError:
                    archived=False
                    lobby.warning='无法移动存档，请检查文件占用或写入权限后重试。'
                if archived:
                    game.removed=lobby.pending
                    game.pty.write('\x1b')
                    game.reader.join(4)
                    if not game.pty.isalive():return True
                    raise RuntimeError('存档已移至deleted_saves，请重新打开游戏刷新大厅。')
                redraw=True
                continue
            if not k:
                redraw=True
                continue
            return_home=(lobby.kind in ('arena','results','seed','hints','lessons','sprint') and k=='\x1b') or (lobby.kind=='results' and k in (' ','\r'))
            if lobby.kind=='seed' and k=='\x1b':
                # The seed editor consumes the first Escape. ConPTY merges adjacent escapes.
                game.pty.write(k)
                time.sleep(.45)
                with game.lock:
                    if page(game.screen.display)!='seed':continue
        if custom and lobby.kind=='overwrite' and k not in ('Y','n','N','\x1b','F1'):
            continue
        if k=='F1':helping=True;redraw=True;continue
        if guide and mode=='event':
            if k in (' ','\r','\x1b'):
                guide=''
                mode='view'
                dash.hits.clear()
                last=None;redraw=True
            continue
        if k in ('F2','\x60'):
            if not manual:
                saved_menu=(dash,display[0].strip(),overlay) if dash.group or overlay else None
                dash=Dashboard()
                dash.english=not zh
            elif saved_menu:
                previous,heading,old_overlay=saved_menu
                if display[0].strip()==heading and not map_hud(display):
                    dash=previous
                    dash.english=not zh
                    overlay=old_overlay
                saved_menu=None
            manual=not manual;error='';painted=-1;last=None
            continue
        if k=='F4':
            if mode=='view':game.reload=True;painted=-1
            continue
        if mode=='view' or (dash.group and mode=='raw'):
            handled,cmd=dash.route(k,game)
            k=cmd
            if handled:
                dash.hits.clear()
                if cmd:
                    game.pty.write(cmd)
                    sent_at=time.monotonic()
                else:
                    if not dash.group:painted=-1
                    redraw=True
                    last=None
                continue
        if religion and mode=='event':
            if k=='J':k='\r'
            if k=='\x1b' and religion[0] in ('改信确认','Change religion'):k='N'
            if k not in {key for row in religion[2] for key,_ in row}:continue
            game.pty.write(k)
            sent_at=time.monotonic()
            continue
        if mode=='event' and len(k)>1 and not k.startswith('\x1b'):
            # A preset only fills an empty input. Enter is a separate user action.
            if not lines or lines[-1]!=event_controls.TERRAIN or k not in event_controls.entities.features:continue
        if mode=='view':
            if k=='\x1b':continue
            if k in ('q','Q','S'):
                game.save_exit()
                if game.pty.isalive():manual=True;painted=-1
                continue
            k={'\x1b[A':'w','\x1b[B':'s','\x1b[D':'a','\x1b[C':'d'}.get(k,k)
            if k in ('a','d','w','s','z','c') and time.monotonic()-began<duration:continue
            stats_open=k=='@'
            before=game.state
            if k=='Z':
                casting='start'
                game.spell_fx.begin(game)
            else:
                game.spell_fx.pending=False
                game.spell_fx.start=-100.
            music.director.action=k
            k=game.key_for(k)
            if not k and music.director.action==' ':music.cue('操作失败')
            if k in ("<",">"):stair_key=k
            if not k:
                origin=before;began=time.monotonic();duration=.16;redraw=True
                continue
        if casting:game.spell_fx.select(display,k)
        game.pty.write(k)
        sent_at=time.monotonic()

    return finished or (return_home and not game.state)

def main():
    if not sys.stdin.isatty() or not sys.stdout.isatty():raise SystemExit('请在终端中启动')
    slot,source,name=profile(sys.argv[1] if len(sys.argv)>1 else '')
    if os.name!='nt':
        old=termios.tcgetattr(0)
        try:
            tty.setcbreak(0)
            return run(slot,source,name,None,None)
        finally:
            termios.tcsetattr(0,termios.TCSADRAIN,old)
    handle=ctypes.c_void_p(msvcrt.get_osfhandle(sys.stdout.fileno()))
    api=ctypes.WinDLL('kernel32',use_last_error=True)
    old=ctypes.c_ulong()
    if not api.GetConsoleMode(handle,ctypes.byref(old)) or not api.SetConsoleMode(handle,old.value|5):
        raise ctypes.WinError(ctypes.get_last_error())
    try:run(slot,source,name,api,handle)
    finally:api.SetConsoleMode(handle,old.value)

def run(slot,source,name,api,handle):
    work=ROOT/'game'/slot
    work.mkdir(exist_ok=True,parents=True)
    with (work/'session.lock').open('a+b') as lock:
        lock.seek(0)
        try:
            if api:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            else:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:raise SystemExit('此存档正在使用，请返回已打开的窗口。')
        grid=Display(api,handle) if api else None
        if grid and not (grid.default or grid.terminal):grid=None
        send('\033[?1049h\033[?25l\033[?7l\033[2J\033[H'+('Loading DCSS...' if english.read(work) else '正在加载 DCSS…'))
        game=None
        mouse=Input(api,handle,send)
        try:
            if grid:grid.fit_view()
            removed=''
            while True:
                game=Game(work,source,name)
                again=play(game,grid,mouse,removed)
                removed=getattr(game,'removed','')
                game.remember_camera()
                if not again:break
                source=name=None
                mouse.close()
        finally:
            mouse.close()
            if game and game.pty.isalive():
                with game.lock:ready=marker(game.screen.display)
                if ready:game.save_exit()
            if grid and grid.changed:grid.change('F7')
            send('\033[0m\033[?7h\033[?25h\033[?1049l')
            if game and not api:game.pty.close()
if __name__=='__main__':main()
