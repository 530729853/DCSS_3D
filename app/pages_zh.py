"""Full-screen console pages with shared translations across entry points."""
from functools import lru_cache
from pathlib import Path
import re
import menu_zh as menu

MAP_HELP="""本层地图  /  X
Esc 或空格    离开本层地图
方向键         移动光标
Shift + 方向键 大步移动光标（默认 7 格）
- / +          向上或向下滚动 20 格
. 回车 , ;     前往光标所在位置。光标在 @ 上时先定位上次的目的地。
[ / ]          查看上层或下层。选中已知楼梯时定位到另一端。
G              按分支和深度查看楼层
o              定位下一个自动探索目标

禁行区
e              设置禁行区、调整半径或删除
R 后按 1–8     指定禁行区半径
E              切换禁行区
Ctrl+E         清除本层所有禁行区

路标
w              在光标位置设置路标
W              切换本层路标

定位地形与物品
< / >          上行或下行楼梯
^              陷阱
反斜杠 / Tab   商店与传送门
I / O          向前或向后查找物品
_              祭坛"""
EXIT="""地牢出口
这道楼梯通向地牢外。无论是否带着佐特宝珠，离开都会结束本局。
站在这里按 < 离开。

「我们不会停止探索，所有探索的终点，
将是回到出发之处，第一次认识这个地方。」
——T.S. 艾略特《小吉丁》，《四个四重奏》，1943 年"""
RUNE=dict(zip('decaying barnacled serpentine gossamer silver abyssal slimy demonic glowing magical fiery dark bone obsidian icy iron golden'.split(),'腐朽 藤壶 蛇形 蛛丝 白银 深渊 黏滑 恶魔 发光 魔法 烈焰 黑暗 骨制 黑曜石 寒冰 铁制 黄金'.split()))
GEM=dict(zip('smoky earthy mossy azure jade milky-white shining shimmering ivory starry midnight prismatic sanguine'.split(),'烟色 大地 苔绿 蔚蓝 翡翠 乳白 闪耀 微光 象牙 星光 午夜 棱彩 血色'.split()))
PLACE={**menu.branches,'Pits of Slime':'史莱姆坑','Lair of Beasts':'野兽巢穴','Realm of Zot':'佐特领域','Tomb of the Ancients':'先祖陵墓','Iron City of Dis':'迪斯铁城'}
def treasure(s,tr):
    s=re.sub(r'(\d+) collected',r'已收集 \1',s)
    s=re.sub(r'([\d/]+)(?: turns?)? until shattered',r'距破碎 \1 回合',s)
    for k,v in [('Show Gems','显示宝石'),('Show Runes','显示符文'),('Ancient Gems','远古宝石'),('Gems','宝石'),('Orbs of Power','力量宝珠'),('Runes of Zot','佐特符文'),('The Orb of Zot','佐特宝珠'),('shattered','已破碎'),('collected','已收集')]:s=s.replace(k,v)
    s=re.sub(r'([\w-]+) rune of Zot',lambda m:RUNE.get(m[1],tr(m[1]))+'佐特符文',s)
    s=re.sub(r'([\w-]+) gem\b',lambda m:GEM.get(m[1],tr(m[1]))+'宝石',s)
    return re.sub(r'\((?:the )?([A-Za-z ]+)(?=[,)])',lambda m:'('+PLACE.get(m[1],tr(m[1])),s)

@lru_cache(None)
def bestiary():
    path=Path(__file__).resolve().parents[1]/'stone_soup-console-0.35/dat/descript/zh/monsters.txt'
    result={}
    if path.exists():
        for block in path.read_text('utf8').split('%%%%'):
            raw=[l.strip() for l in block.splitlines() if l.strip() and not l.startswith('#')]
            if len(raw)>1 and not raw[1].startswith('<'):result[raw[0].lower()]=''.join(raw[1:])
    return result

MONSTER_TEXT={
    'It can fly.':'它能飞行。','It can see invisible.':'它能看见隐形生物。',
    'It is insubstantial and immune to ensnarement.':'它没有实体，不会被网困住。',
    'It is immune to torment; and resistant to drowning.':'它免疫折磨，且不易溺水。',
    'It is resistant to drowning.':'它不易溺水。','It can travel through water.':'它能涉水而行。',
    'It is cold-blooded and may be slowed by cold attacks.':'它是冷血动物，受寒冷攻击时可能减速。',
    'It possesses the following natural abilities:':'天生能力如下',
    'He can open doors.':'他能开门。','She can open doors.':'她能开门。',
}
def monster_line(s,tr):
    if s in MONSTER_TEXT:return MONSTER_TEXT[s]
    s=re.sub(r'\b(?:He|She) has about (\d+%) to hit you\.',r'对你的命中率约为 \1。',s)
    for a,b in [('After Damaging Hits','造成伤害后的效果'),('Poison (max ','中毒（最高 '),('Diminish Spells','削弱法术'),('Undead','亡灵'),('rF:','火抗：'),('rC:','冰抗：'),('rPois:','毒抗：'),('rElec:','电抗：'),('rNeg:','负能抗性：'),(' inf',' 免疫')]:
        s=s.replace(a,b)
    if '中毒（' in s:s=s.replace(')','）')
    for k,v in [('Max HP','生命上限'),('Will:','意志：'),('AC:','护甲：'),('EV:','闪避：'),('Threat:','威胁：'),('Class:','类别：'),('Size:','体型：'),('Int:','智力：'),('Minor','轻微'),('Easy','较低'),('Tough','危险'),('Nasty','极其危险'),('Natural','自然生物'),('Animal','动物'),('Human','人类'),('Mindless','无心智'),('Tiny','微型'),('Small','小型'),('Medium','中型'),('Large','大型'),('none','无'),('Speed:','速度：'),('normally travels faster than you','通常移动得比你快'),('normally travels slower than you','通常移动得比你慢'),('normally moves faster than you','通常移动得比你快'),('Attack','攻击'),('Max Damage','伤害上限'),('Bite','撕咬'),('Claw','爪击'),('Hit','打击'),('Constrict','缠绕'),('Sting','蜇刺'),(' (while incapacitated)','（目标无法行动时）'),('headbutt','头槌'),('Description','描述'),('Statuses','状态'),('Quote','引文')]:
        s=s.replace(k,v)
    s=re.sub(r'You have about (\d+%) to hit with your (.+?) and (\d+%) to hit with your (.+?)\.',r'你的\2命中率约 \1，\4命中率约 \3。',s)
    s=re.sub(r'You have about (\d+%) to hit with your (.+?)\.',r'你的\2命中率约 \1。',s)
    s=re.sub(r'It has about (\d+%) to hit you\.',r'它对你的命中率约 \1。',s)
    s=re.sub(r'It has a (\d+%) chance to notice you each turn\.',r'它每回合有 \1 的概率察觉你。',s)
    s=s.replace('It can open doors.','它能开门。').replace('off-hand punch','副手拳击').replace('hands','双手').replace('kick and 副手拳击','踢击和副手拳击')
    return '    '.join(tr(part) for part in re.split(r'\s{2,}',s))

def monster(lines,tr):
    out={0:tr(lines[0])}
    name=re.sub(r'^(an? |the )?(?:invisible )?','',lines[0].lower().rstrip('.'))
    start=next((i for i,s in enumerate(lines) if 'Max HP:' in s),0)
    desc=bestiary().get(name) or bestiary().get(name.partition(',')[0])
    if name=='bes kemwar':desc='一种在此界若隐若现的毛蛆精怪。各地区的变种能引发不同的不适，地牢中的变种会削弱你的法术威力。'
    if start>1 and desc:out.update(menu.fill(1,start,desc))
    text=' '.join(lines)
    footer=next((i for i,s in enumerate(lines) if 'Description|' in s),len(lines))
    for i,s in enumerate(lines):
        if s.startswith('To read a description, press the key listed above.'):
            out.update(menu.fill(i,min(i+3,footer),'按对应字母查看说明。AdB 表示投 A 枚 B 面骰的伤害总和，百分比表示突破意志的概率，括号内数字表示射程。处于射程内时显示为红色。'))
    if 'Asleep:' in lines and 'unable to move' in text:
        i=lines.index('Asleep:')
        j=next((j for j in range(i+1,footer) if lines[j].endswith(':')),footer)
        out.update(menu.fill(i,j,'睡眠：无法移动、行动、格挡或闪避。敌对行动会惊醒它。包括其他怪物在内的近战攻击会造成更多伤害。你的近战伤害大幅提高，短刃尤其有效。'))
    if 'HAMLET' in text and 'a rat?' in text:
        out.update(menu.fill(1,footer,'「怎么！一只耗子？我赌一块金币，它死了，死了！」——莎士比亚《哈姆雷特》第三幕第四场'))
    if 'Always ready to take advantage' in text:
        out.update(menu.fill(1,footer,'「胡狼从不放过机会。它跟在四处觅食的大型食肉动物身后，希望从猎物中分得一杯羹。」——约翰·乔治·伍德《哺乳动物自然史图鉴》'))
    for i,s in enumerate(lines):
        if i in out or not s:continue
        if s.startswith('You have about') and not s.endswith('.') and i+1<footer:
            out.update(menu.fill(i,i+2,monster_line(s+' '+lines[i+1],tr)))
        elif s.startswith('It is currently invisible'):
            out.update(menu.fill(i,min(i+2,footer),'你现在看不到它。这里是最后一次看到它的位置，当前位置未知。'))
        else:out[i]=monster_line(s,tr)
    return out

def fixed(lines,text):
    rows=text.splitlines()
    return {i:rows[i] if i<len(rows) else '' for i in range(len(lines))}

def translate(lines,tr):
    lines=[s.strip() for s in lines]
    head=lines[0]
    if head.startswith('Level Map ('):return fixed(lines,MAP_HELP)
    if head=='A staircase leading out of the dungeon.':
        return fixed(lines,EXIT+('\n你正站在这里。' if 'You are here.' in lines else ''))
    if head.startswith(('Runes of Zot','Gems (')):
        return {i:treasure(s,tr) for i,s in enumerate(lines) if s}
    if head.startswith('Visible ') and 'select to ' in head:
        out={0:'视野对象    '+('选择目标或前往目的地，按 ! 切到查看' if 'select to target' in head else '选择对象查看详情，按 ! 切到瞄准或寻路')}
        for i,s in enumerate(lines[1:],1):
            if s:out[i]=tr(s.replace(' (remembered)','（上次所见）').replace(', wielding ','，持有'))
        return out
    if any('Max HP:' in s for s in lines) or any('Description|' in s for s in lines) and head not in menu.branches:return monster(lines,tr)
    if head.startswith('Shopping list:'):
        out={}
        for i,s in enumerate(lines):
            if not s:continue
            s=re.sub(r'Shopping list: (\d+) items?, total cost (\d+) gold pieces?',r'购物清单    \1 件商品    总价 \2 金币',s)
            s=re.sub(r'You have (\d+) gold pieces?',r'持有 \1 金币',s)
            s=s.replace('travel|examine|delete items','前往｜查看｜删除').replace('choose item','选择商品')
            if m:=re.match(r'^([a-zA-Z] - \[.+?\])\s+(\d+) gold\s+(.+)',s):
                from item_zh import item_name
                out[i]=m[1]+'   '+m[2]+' 金币   '+item_name(m[3],tr)
            else:out[i]=tr(s)
        return out
    if head.startswith('Goodbye, '):
        out={0:head[9:].rstrip('.')+' 的冒险结束了'}
        for i,s in enumerate(lines[1:],1):
            if not s:continue
            if 'morgue file' in s:out[i]='完整战报保存在本角色的 morgue 目录中。'
            elif 'Best Crawlers' in s:out[i]='历次最佳成绩'
            elif 'The game lasted' in s:out[i]=re.sub(r'The game lasted (.+?) \((\d+) turns?\)\.',r'本局用时 \1，共 \2 回合。',s)
            else:
                months='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
                s=re.sub(r'Began as (.+?) on (.+)',r'初始角色 \1　开局日期 \2',s)
                s=re.sub(r'(?: on )?('+'|'.join(months)+r') (\d+), (\d+)\.?',lambda m:f' {m[3]}年{months.index(m[1])+1}月{m[2]}日',s)
                s=re.sub(r'on level (\d+) of (?:the )?(.+?)(?= \d{4}年|\.|$)',r'在\2第 \1 层',s)
                out[i]=tr(s.replace('Slain by ','死于 ').replace('Killed by ','死于 ').replace('HPs','生命').replace('*WIZ*','（巫师模式）'))
        return out
