"""Prompt-specific controls for the DCSS message pane."""
import re
import entities, event_zh

TERRAIN='Create which feature?'
COMMON=('floor','rock_wall','stone_wall','closed_door','open_door','shallow_water')
CANCEL=('\x1b','取消 (Esc)')
ENTER=('\r','确认 (Enter)')
YES=[('Y','确认 (Y)'),('N','取消 (N)')]
DEATH='Die?'
DEATH_CHOICES=[('Y','确认死亡 (Y)'),('N','原地复活 (N)')]

def native_prompt(rows,en=False):
    """Use the engine's actual choices, including optional Always, before text rules."""
    if 'Health:' in rows[2]:return None
    lines=[line.strip() for line in rows if line.strip()]
    if len(lines)<2:return None
    for i,s in enumerate(lines[1:-1],1):
        if re.fullmatch(r'Y\s*-\s*Yes',s) and re.fullmatch(r'N\s*-\s*No',lines[i+1]):
            prompt=' '.join(lines[:i])
            opts=YES.copy()
            if any(re.fullmatch(r'A\s*-\s*Always',line) for line in lines[i+2:]):
                opts.append(('A','始终忽略 (A)'))
            return [prompt],opts
    title=lines[0]
    if title.startswith('Your spells (cast)'):
        spells=[]
        for row in lines[1:]:
            m=re.match(r'^([a-zA-Z])\s+[+*-]\s+(.+?)(?:\s{2,}|$)',row)
            if not m:continue
            name=m[2] if en else event_zh.spell_names(m[2])
            stats=re.search(r'(\d+%)\s+(\d+)$',row)
            detail=f'    等级 {stats[2]}    失败率 {stats[1]}' if stats else ''
            if stats and en:detail=f'    Level {stats[2]}    Failure {stats[1]}'
            spells.append([(m[1],f'({m[1]})  {name}'+detail)])
        if spells:
            return ['点击法术或按对应字母选择。'],spells+[[('!','切换数据 (!)'),CANCEL]]
    if title.startswith(('Where to?', 'Which item class', 'Which rune ', 'Which field ', 'Which summon type ', 'Which form ', 'Edit which duration (ESC', 'Change which field', 'Make which kind of shop', 'What kind of item would you like to get acquirement')):
        # PromptMenu uses "x - label" in a full menu and "(x) label" in the HUD.
        keys=[]
        items=[]
        def entry(m):
            keys.append(m[1])
            return '['+m[1]+'] '
        for line in lines[1:]:
            items.append(re.sub(r'(?<!\S)(\S)\s+-\s+',entry,line))
        if keys:
            actions=[[CANCEL]]
            if title.startswith('Where to?'):
                actions=special([title],title)[2]
                if 'Tab' in title and 'Tab/Enter' not in title:actions.insert(0,[('\t','上次目的地 (Tab)')])
            return items+[title],letter_rows(keys)+actions
    return None

def death_prompt(rows):
    # Check the live prompt, not earlier messages or the replay screen.
    if 'Health:' not in rows[2]:return False
    tail=next((s.strip(' _') for s in reversed(rows[21:]) if s.strip(' _')),'')
    return tail==DEATH

def pause_kind(rows):
    # Only match a live footer, never quoted text in the message history.
    tail=next((s.strip(' _') for s in reversed(rows) if s.strip(' _')),'')
    if tail.startswith('--more--'):return 'more'
    if rows[0].startswith('Goodbye, ') and any('your morgue file' in s for s in rows):return 'summary'
    prompt=re.fullmatch(r'(?:Hit|Press) any key to (exit|continue)[. …!]*',tail,re.I)
    if prompt:return prompt[1].lower()
    if rows[0].strip()=='Arena results:' and tail.startswith('Hit any key to continue, ctrl-p'):return 'arena'
    return ''

def pause_key(kind,key):
    if not key or key.startswith('wheel-'):return ''
    if kind=='arena' and key=='\x10':return key
    if kind=='more':return ' ' if key in (' ','\r','\n') else key
    # Crawl ignores Space on some "any key" pages. Enter consistently closes them.
    return '\r' if kind else key

def feature(key):
    return entities.label(key)
def active(rows):
    lines=[]
    for row in rows[21:]:
        s=row.strip().lstrip('_')
        if 'ZVIEW' in s or s.startswith('ZOBJ'):lines.clear()
        elif s and not re.match(r'(MAP\d|DEF.\|)',s):lines.append(s)
    return lines
def building(rows):
    if 'Health:' not in rows[2]:return None
    lines=active(rows)
    if not lines or 'move target' not in lines[-1] or not any('place feature and continue' in s for s in lines):return None
    m=re.search(r"Building '([^']+)'",' '.join(lines))
    return m[1] if m else None

def buttons(dash,x,y,width,choices):
    from dashboard import at,MUTED,RAIL
    from wcwidth import wcswidth
    pitch=width//len(choices)
    return ''.join((dash.button(x+i*pitch,y,pitch-1,k,text) if k else at(x+i*pitch,y,text.center(pitch-1+len(text)-wcswidth(text)),MUTED,RAIL,pitch-1)) for i,(k,text) in enumerate(choices))+'\033[0m'
def placement(g,dash,cols,rows,key):
    # Keep DCSS's own targeting cursor and map, replacing only the message area.
    x=(cols-90)//2
    y=(rows-32)//2+21
    from dashboard import at, AQUA
    with g.lock:cx,cy=g.screen.cursor.x,g.screen.cursor.y
    out=[at(x,y+j,'',width=90) for j in range(11)]
    out+= [at(x+2,y+1,'Place '+key+'  /  Move the cursor with arrows.' if dash.english else '放置地形  /  '+feature(key)+'    方向键移动地图光标，选好位置后放置。',AQUA),
           buttons(dash,x+2,y+3,86,[('\x1b[D','左 (←)'),('\x1b[A','上 (↑)'),('\x1b[B','下 (↓)'),('\x1b[C','右 (→)')]),
           buttons(dash,x+2,y+5,86,[('.','放置并继续 (.)'),('\r','放置并退出 (Enter)'),('\x1b','退出 (Esc)'),('?','帮助 (?)')]),
           f'\033[0m\033[{(rows-32)//2+cy+1};{x+cx+1}H\033[?25h']
    return ''.join(out)

def rows_of(options,n=3):
    return [options[i:i+n] for i in range(0,len(options),n)]

def targeting(lines):
    if not lines or lines[-1].startswith('--more--') or lines[-1]==DEATH:return ''
    # An explicit confirmation takes precedence over older targeting hints.
    if re.search(r'^(Really |Are you sure|Do you )|(?:anyway|Continue)\?',lines[-1]):return ''
    text=' '.join(lines)
    if 'place feature and continue' in text:return 'build'
    if 'v - describe' in text and '. - travel' in text:return 'look'
    if re.search(r'Aim:|Press:.*target|choose your target|Move the cursor|Shift-Dir - straight line|Q - select action',text,re.I):
        return 'aim'
    return ''

def target_bar(game,dash,cols,rows,kind,lines):
    # Keep the map, target cursor and native text intact.
    with game.lock:
        cx,cy=game.screen.cursor.x,game.screen.cursor.y
        used=max((i for i,r in enumerate(game.screen.display) if r.strip()),default=20)
    left=(cols-90)//2
    top=(rows-32)//2
    actions=[('?','帮助 (?)'),CANCEL]
    if kind=='look':actions=[('v','查看 (v)'),('.','前往 (.)')]+actions
    else:
        if any('Q - select action' in s for s in lines):actions.insert(0,('Q','选择动作 (Q)'))
        actions.insert(0,('\r','确认目标 (Enter)'))
    out=''
    if getattr(game,'mobs',None):
        pos=game.x+cx-16,game.y+cy-10
        if pos in game.mobs:
            from dashboard import at,GOLD
            # The raw renderer hides the ZVIEW line, even at minimum height.
            slot=next((i for i,s in enumerate(game.screen.display) if i>=21 and 'ZVIEW' in s),None)
            if top+used<rows-3:slot=rows-3-top
            if slot is not None:out+=at(left,top+slot,game.monster_info(pos),GOLD,width=90)
    if top+used<rows-2:
        out+=buttons(dash,left,rows-2,90,[('y','左上'),('k','上'),('u','右上'),('h','左'),('l','右'),('b','左下'),('j','下'),('n','右下')])
    if top+used<rows-1:out+=buttons(dash,left,rows-1,90,actions)
    return out+f'\033[{top+cy+1};{left+cx+1}H\033[?25h'

def choices(keys):
    return [(key,f'{text} ({key})') for key,text in keys]

def letter_rows(keys):
    # Compact keys leave space for the live list, which contains the names.
    return rows_of([(key,'['+key+']') for key in dict.fromkeys(keys)],10)

def special(body,prompt,en=False):
    text=' '.join(body)
    if prompt==DEATH:return '死亡确认',body,[DEATH_CHOICES]
    if prompt.startswith('Adjust (g)ear'):
        return '调整快捷键',['选择要重新分配字母的类别。'],rows_of(choices([
            ('g','装备'),('s','法术'),('a','能力'),('p','药水'),('r','卷轴'),('v','唤起物')]))+[[CANCEL]]
    if 'What are your orders?' in text and 'Anything else - Cancel' in prompt:
        commands=[('t','喊叫'),('a','指定目标'),('r','撤退'),('s','停止攻击'),('g','原地警戒'),('f','跟随我')]
        shown=[(k,v) for k,v in commands if re.search(r'\b'+k+r' - ',text)]
        return '同伴命令',['选择要发出的指令。'],rows_of(choices(shown))+[[CANCEL]]
    if re.search(r'a\) male, b\) female, or c\) neither',text):
        return '先祖身份',body, [choices([('a','男性'),('b','女性'),('c','无性别')]),[CANCEL]]
    if 'This altar belongs to' in text and 'enter to convert' in text:
        names=re.findall(r'\(([a-z])\)\s+([^,]+?)(?=,| or \(|$)',text.split("but you can't")[0])
        import localize
        options=choices([(k,name.strip() if en else localize.translate(name.strip())) for k,name in names])
        return '褪色神坛',['选择神明查看说明。按回车将随机信奉其中一位。'],rows_of(options)+[[('\r','确认信奉 (Enter)'),CANCEL]]
    if 'To do this, you must remove one of the following items:' in text:
        pairs=re.findall(r'([<>^1-8]) or ([a-zA-Z])\s*[-+)]',text)
        opts=[(k,'卸下 ('+k+' / '+slot+')') for k,slot in pairs]
        return '选择卸下的装备',body,rows_of(opts)+[[('?','物品菜单 (?)'),CANCEL]]
    if prompt.startswith(('Purchase which blessing?','Fund which merchant?')):
        keys=re.findall(r'\[([a-z])\]\s*(?:-\s*)?\d+\s+gold',text)
        if keys:
            return '选择赐福' if prompt.startswith('Purchase') else '资助商店',body,rows_of(choices([(k,'选择') for k in keys]))
    if 'Where to?' in text or prompt.startswith('Annotate which branch?'):
        keys=re.findall(r'\(([^()\s])\)\s+',text.split('Where to?')[0])
        controls=[]
        for token,k,name in [('Tab/Enter','\r','上次目的地 (Enter)'),('* - list','*','切换列表 (*)'),('_ - list','_','分支列表 (_)'),('! - show','!','分支列表 (!)'),('(. -','.','当前楼层 (.)'),('? - help','?','帮助 (?)')]:
            if token in text:controls.append((k,name))
        return '旅行目的地' if 'Where to?' in text else '楼层标注',body,letter_rows(keys)+rows_of(controls+[CANCEL])
    if prompt.startswith(('Assign waypoint','Delete which waypoint')):
        opts=[CANCEL]
        if 'D - delete' in prompt:opts.insert(0,('D','删除 (D)'))
        if '* - delete' in prompt:opts.insert(0,('*','删除全部 (*)'))
        return '设置路标',body,letter_rows('0123456789')+[opts]
    if prompt.startswith('Which item class'):
        keys=re.findall(r'\((.)\)\s+',text)
        return '选择物品类别',body,letter_rows(keys)+[[CANCEL]]
    if prompt.startswith(('Which rune','Which field','Which summon type','Which form','Which card','Edit which duration (ESC')):
        keys=re.findall(r'\[([A-Za-z0-9])\]',text)
        if keys:return '按对应字母选择',body,letter_rows(keys)+[[CANCEL]]
    if prompt.startswith('Adjust to which letter'):
        return '重新分配快捷键',body,letter_rows('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')+[[CANCEL]]
    if prompt.startswith('Make the monster (S)hout'):
        return '怪物行为',body,[choices([('S','喊叫'),('T','说话')])+[CANCEL]]
    if prompt.startswith('(A)ttack or (D)efence'):
        return '模拟方式',body,[choices([('A','进攻'),('D','防御')])+[CANCEL]]
    if prompt.startswith('(C)reate, create (T)emporary'):
        return '幽灵文件',body,[choices([('C','创建'),('T','临时创建'),('L','载入')]),[CANCEL]]
    if 'Confirm with . or Enter' in text and 'list all spells' in text:
        return '施放法术',body,[[('\r','施放 (Enter)'),('.','施放 (.)')],[('?','法术列表 (?)'),('*','法术列表 (*)'),CANCEL]]
    if re.search(r'\? or \*|\* or \?',prompt):
        return '选择操作',body,[[('?','查看列表 (?)'),('*','查看列表 (*)'),CANCEL]]
    if prompt.startswith(('Which direction','What direction','In which direction','Retreat in which direction')):
        return '选择方向',body,[[('y','左上 (y)'),('k','上 (k)'),('u','右上 (u)')],[('h','左 (h)'),CANCEL,('l','右 (l)')],[('b','左下 (b)'),('j','下 (j)'),('n','右下 (n)')]]
    if prompt.startswith(('Pick up how many','Drop how many','How many','How much gold','Enter new gold','Enter new gift','Enter new piety','Enter new experience','Enter a skill target','Enter a base skill target','What level of','What summon longevity','Number of repetitions','New value?','To what level?','Set Abyss speed','Set all skills')):
        keys='123456' if 'longevity' in prompt else '0123456789'
        opts=[ENTER,('\x7f','退格 (Backspace)'),CANCEL]
        if '; or enter for all' in prompt and prompt.endswith('?'):opts.insert(0,(';','全部 (;)'))
        if '? - help' in prompt:opts.insert(0,('?','帮助 (?)'))
        return '输入数字',body,letter_rows(keys)+[opts]
    if re.search(r'(?:confirm with "|type .* to confirm)',prompt,re.I):
        return '输入确认文字',body,[[ENTER,('\x7f','退格 (Backspace)'),CANCEL]]
    if prompt.startswith(('Remember ','What species would','What action should Xom','What monsters to dismiss','What type of ','Miscast which','Cast which spell by name','Edit which duration (name)','Which dump file','Fake item as gift','Enter monster name','Enter name of item')):
        opts=[ENTER,('\x7f','退格 (Backspace)'),CANCEL]
        if '? for help' in prompt:opts.insert(0,('?','帮助 (?)'))
        return '输入文字',body,[opts]
    if 'Could not pick up ' in text and 'Ignore ' in prompt:
        # The engine only enables Always for one non-artefact. Its initial
        # question omits this detail, but the validation prompt lists it.
        return '自动拾取',body,[[('Y','本次忽略 (Y)'),('N','停止探索 (N)'),('?','可用选项 (?)')]]
    if (prompt=='Are you sure?' or 'are you sure you want to hurt' in prompt
            or 'Do you want to delete it?' in ' '.join(body[-2:]) or prompt.startswith((
                'Try making this Trove ','Switch Trove to ','Make this portal take ','Run diagnostic on ',
                'This trove needs ','This trove requires ','Show it the item','Give it the item'))):
        return '确认操作',body,[YES]
    if prompt.startswith(('Really ','Are you sure','Do you ')) or prompt.endswith('Continue anyway?'):return None
    if re.search(r'Continue(?: anyway)?\?| anyway\?|are you sure\?|really [^?]+\?|re-use\?|still triple draw\?|stack them anyway\?',prompt,re.I) or prompt.startswith(('Save game and ','Keep ','Still begin ','Spend multiple turns ','Replace your current stack?','Force level to be mappable?','Are you done?','Put travel exclusion','Shopping list:')):
        return '确认操作',body,[YES]

def controls(body,more,en=False):
    if any('Select layers to display:' in s for s in body):
        keys='mpicwha'
        labels=('Monsters','Player','Items','Clouds','Weapons','HP','All') if en else ('怪物','玩家','物品','云雾','武器','生命','全部')
        return ('Layers' if en else '显示图层'),body,rows_of([(k,k+' '+v) for k,v in zip(keys,labels)],4)+[[CANCEL]]
    if more:return '事件',body,[[(' ','继续 (空格)')]]
    prompt=body[-1] if body else ''
    if pause_kind([prompt]) in ('exit','continue'):
        return '事件',body[:-1],[[('\r','继续 (任意键)')]]
    if prompt.startswith(TERRAIN):
        value=prompt[len(TERRAIN):].strip()
        info=['点击下方地形填入名称，或输入英文地形名。','地形名  '+(value or '…')+' ▏']
        keys=COMMON
        matches=re.search(r"possible matches are: (.+)",' '.join(body[:-1]))
        if matches:
            options=[s for s in re.findall(r'[a-z_]+',matches[1]) if s in entities.features]
            if options:
                keys=options
                info[0]='找到多个匹配项，请点击选择或输入完整名称。'
        if value:
            info[0]='已匹配「'+feature(value)+'」。按回车确认，退格修改。' if value in entities.features else '继续输入名称，回车提交，退格修改，Esc 取消。'
        rows=[[(k if not value else None,k if en else feature(k)) for k in keys[i:i+3]] for i in range(0,len(keys),3)]
        rows.append([ENTER if value else (None,'确认 (Enter)'),('\x7f' if value else None,'退格 (Backspace)'),CANCEL])
        return '选择建造地形',info,rows
    if '[Y]es, [N]o, or [A]lways' in ' '.join(body[-3:]) and ('Ignore ' in prompt or '[A]lways' in prompt):
        return '确认操作',body,[YES+[('A','始终允许 (A)')]]
    if '[Y]es or [N]o' in prompt:return '确认操作',body,[YES]
    if '[Y]es or [n]o' in prompt:return '确认操作',body,[[('Y','确认 (Y)'),('n','取消 (n)')]]
    if prompt.startswith(('Uppercase letters only','Please answer','Please respond')) and len(body)>1:
        prompt=body[-2]
    if 'Increase (S)trength' in prompt or 'Increase (s)trength' in prompt:
        keys='SID' if 'Increase (S)' in prompt else 'sid'
        return '提升属性',body,[choices(zip(keys,['力量','智力','敏捷']))]
    extra=special(body,prompt,en)
    if extra:return extra
    if event_zh.LEARN.search(prompt):return ('记忆法术' if prompt.startswith('Memorise ') else '遗忘法术'),body,[YES]
    if 'leave the Dungeon?' in prompt:return '离开地牢',body,[[('Y','确认离开 (Y)'),('N','留下 (N)')]]
    if 'trap' in prompt.lower() and '?' in prompt and prompt.startswith(('Really ','Do you ','Are you ')):
        return '陷阱警告',body,[YES]
    if prompt.endswith('Continue anyway?'):return '风险提示',body,[[('Y','继续 (Y)'),('N','取消 (N)')]]
    if (re.match(r'^(Really |Are you sure |Do you (?:really |want |wish )|Would you like |Enter next level anyway)',prompt) and '?' in prompt) or re.search(r'[\[(]y/n[\])]',prompt,re.I):
        return '确认操作',body,[YES]
    if prompt.startswith('Enter Wizard Command'):return '巫师指令',body,[[('?','指令列表 (?)'),CANCEL]]
    if prompt.startswith(('Adjust which item','Adjust which ability','Adjust which spell','What do you want to remember','Bind which item','Which field','Which form','Which summon type','Which rune','Which card','Which item class')):
        keys=re.findall(r'(?:^|\s)([a-zA-Z])\s+-\s+', ' '.join(body[:-1]))
        if keys:return '按对应字母选择',body,letter_rows(keys)+[[CANCEL]]
        return '按对应字母选择',body,[[CANCEL,('F2','原版界面 (F2)')]]
    if prompt.startswith(('Enter ','Inscribe with what','Replace inscription','Search for what','Select what (regex)','Which monster by name','Which skill (by name)','What is your name','Create what kind','Cast which spell?','Memorise which spell?')):
        numeric=prompt.startswith(('How many ','Enter new experience','Enter new gold','Enter a skill target','Enter a base skill target','What level of'))
        return ('输入数字' if numeric else '输入文字'),body,[[ENTER,('\x7f','退格 (Backspace)'),CANCEL]]
    if re.search(r'(\? or \*|\* or \?|\? for (?:a )?(?:list|menu)|\? - (?:inventory|help))',prompt,re.I):
        return '选择操作',body,[[('?','查看选项 (?)'),CANCEL]]
    if re.search(r'press (?:enter|return)',prompt,re.I):return '事件',body,[[ENTER]]
    if re.search(r'press (?:space|any key)',prompt,re.I):return '事件',body,[[(' ','继续 (空格)')]]
    title='兽人祭司的招募' if any('convert to Beogh' in s for s in body) else '角色升级' if any('You have reached level' in s for s in body) else '事件'
    return title,body,[[('F1','操作帮助 (F1)'),('F2','原版界面 (F2)'),('\x1b','返回 (Esc)')]]

