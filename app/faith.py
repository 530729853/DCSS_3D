"""DCSS 0.35 religion screens. Only mirror choices present in the engine."""
import json,re
from pathlib import Path
from menu_zh import gods

data=json.loads(Path(__file__).with_name('faith_zh.json').read_text('utf8'))
profiles=data['profiles']
powers=data['powers']
names={k.lower():v for k,v in gods.items()}
names.update({'the wu jian council':'武剑会','nemelex':'内梅莱克斯·佐贝','an unknown god':'未知神明'})
god_rx=r"(?i:\b(?:"+'|'.join(map(re.escape,sorted(names,key=len,reverse=True)))+r")\b)"
def name(s):
    return names.get(s.lower(),s)

def translate(text):
    text=text.replace(' here, spattered with blood','，上面溅着血迹').replace(', spattered with blood','，上面溅着血迹')
    text=text.replace('Press < or > to pray at altars.','站在祭坛上按 < 或 > 祈祷。')
    text=text.replace('You are not religious.','你尚未信奉神明。')
    text=text.replace('You kneel at the faded altar of an unknown god.','你在褪色的无名神祭坛前跪下。')
    if not re.search(god_rx,text):return text
    text=re.sub(r'Gozag does not accept service from beggars like you! The service fee for joining is currently (\d+) gold; you have (none|\d+)\.',
                lambda m:f'加入戈扎格的信仰需要 {m[1]} 枚金币。你只有 {m[2].replace("none","0")} 枚，暂时无法加入。',text)
    for pattern,label in (
        ('You kneel at the altar of {}\\.','你在{}的祭坛前跪下。'),
        ('You offer a prayer to {}\\.','你向{}献上祈祷。'),
        ('You (?:have )?become a worshipper of {}[.!]','你开始信奉{}。'),
        ('You join the worship of {}[.!]','你开始信奉{}。'),
        ('{} welcomes you back!','{}再次接纳了你！'),
        ('{} welcomes you!','{}接纳了你！'),
        ('{} accepts your kill\\.','{}认可了你的战果。'),
        ('{} accepts your (?:prayer|offering)\\.','{}接受了你的敬献。'),
        ('{} is pleased with you\\.','{}对你感到满意。'),
        ('{} does not accept worship from .+?\\!','{}不接受你的信奉。'),
        ('You (?:have )?abandon(?:ed)? {}[.!]','你放弃了对{}的信仰。'),
        ('{} places you under penance!','{}降下神罚！'),
        ('{} grants you a gift!','{}赐给你一份礼物！'),
        ('Are you sure you want to abandon {}\\?','确定放弃对{}的信仰吗？')):
        text=re.sub(pattern.replace('{}','('+god_rx+')'),lambda m:label.format(name(m[1])),text)
    return text

def favour(line):
    for term,label in (
        ('neutral towards','中立'),('noncommittal','尚未表态'),('displeased','不满'),('most pleased','非常满意'),
        ('greatly pleased','十分满意'),('pleased','满意'),('exalted','尊崇'),
        ('prized','格外器重'),('favourite','最受宠爱'),('favors','青睐'),
        ('favours','青睐'),('hostile','敌视'),('penance','正在受罚'),
        ('wrath','愤怒'),('rising star','备受期待'),('pleaded','已祈求宽恕')):
        if term in line:return label
    return ''

def grants(lines):
    # Costs and lock status are live. Some costs wrap to the following row.
    rows=[]
    for s,fg in lines:
        if rows and (s.startswith('(') or rows[-1][0].count('(')>rows[-1][0].count(')') or not rows[-1][0].endswith(('.',')'))):
            rows[-1][0]+=' '+s
        else:rows.append([s,fg])
    for s,fg in rows:
        key,_,cost=s.partition('(')
        label=powers.get(key.strip())
        if not label:continue
        cost=cost.rstrip(')')
        for a,b in [('Piety','虔诚'),('MP','魔力'),('HP','生命'),('Instant','瞬发'),('Injury','受伤'),('Drain','吸取'),('Exhaustion','疲惫'),('Torment','折磨'),('Torchlight','炬火'),('Gold','金币'),(', ','、')]:
            cost=cost.replace(a,b)
        cost=re.sub('虔诚(-+)',lambda m:'虔诚'+('·'*len(m[1])),cost)
        yield ('◇ ' if fg=='brightblack' else '◆ ')+label+('    '+cost if cost else '')

def dialog(rows,screen,en=False):
    if 'Health:' in rows[2]:return
    lines=[(i,s.strip()) for i,s in enumerate(rows) if s.strip()]
    if len(lines)<2:return
    j,footer=lines[-1]
    confirm=re.search(r'Are you sure you want to abandon (.+?)\?',footer)
    if not confirm and 'Overview|Powers|Wrath' not in footer:return
    title=lines[0][1]
    god=next((k for k in profiles if re.search(r'\b'+re.escape(k)+r'\b',title,re.I)),None)
    if not god:return
    role,intro,detail,wrath=profiles[god]
    if confirm and en:return 'Change religion',[footer],[[('Y','Convert (Y)'),('N','Cancel (N)')]]
    if confirm:
        return '改信确认',[f'确定要放弃对{name(confirm[1])}的信仰，改信{gods[god]}吗？','离开原信仰可能招致神罚。'],[[('Y','确认改信 (Y)'),('N','取消 (N)')]]
    tabs=['Overview','Powers','Wrath']+(['Extra'] if '|Extra' in footer else [])
    labels=['概述','神力','禁忌与神罚','武技']
    active=next((i for i,t in enumerate(tabs) if screen.buffer[j][rows[j].index(t)].fg=='brightwhite'),0)
    join='join religion' in footer
    if en:
        options=[('!'*((i-active)%len(tabs)) or None,t) for i,t in enumerate(tabs)]
        actions=[('!','Next (!)')]
        if join:actions.append(('\r','Join (J / Enter)'))
        actions.append(('\x1b','Back (Esc)'))
        body=[s for _,s in lines[1:-1]]
        if 'gold' in footer:body.insert(0,footer)
        return title,body,[options,actions]
    body=[intro]
    if active==0:
        for n,(i,s) in enumerate(lines):
            if s.startswith('Favour'):
                attitude=favour(s)
                if attitude:body.append('神明态度  ·  '+attitude)
            if s.startswith('Granted powers'):
                gifts=list(grants([(v,screen.buffer[r][len(rows[r])-len(rows[r].lstrip())].fg) for r,v in lines[n+1:-1]]))
                if gifts:
                    body+=['神赐能力    ◆ 已获得    ◇ 尚未获得',*gifts]
                elif god=='Gozag':body.append('可购买药剂效果、召来商店或贿赂分支。')
                elif god=='Xom':body.append('没有可主动调用的神力。')
                break
    elif active==1:body=[detail]
    elif active==2:body=[wrath]
    else:body=['突刺  ·  直接向敌人移动，造成额外伤害。','旋风击  ·  在与敌人相邻的两格间移动，轻击沿途的敌人。','蹬墙跳  ·  从能力菜单发动，耗时两回合，攻击落点附近的敌人。','使用这些武技脱离敌人时可避免借机攻击。']
    if fee:=re.search(r'(\d+) gold; you have (\d+)',footer):
        body.insert(0,f'信奉需支付 {fee[1]} 枚金币    持有 {fee[2]} 枚')
    options=[('!'*((i-active)%len(tabs)) or None,('【'+labels[i]+'】' if i==active else labels[i])) for i in range(len(tabs))]
    actions=[('!','切换页面 (!)')]
    if join:actions.append(('\r','信奉 (J / Enter)'))
    actions.append(('\x1b','返回 (Esc)'))
    return gods[god]+'  ·  '+role+'    /    '+labels[active],body,[options,actions]

