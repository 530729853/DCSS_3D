"""Display-only help and reference pages for DCSS 0.35."""
import re

TITLES={
 'aptitudes':('技能资质表','Aptitudes'),'species_help':('种族指南','Species'),
 'job_help':('职业指南','Backgrounds'),'arena_log':('竞技场完整战报','Arena log'),
 'travel_help':('跨层旅行','Interlevel travel'),'search_help':('查找物品与地形','Search help'),
 'search':('搜索结果','Search results'),'lookup':('查阅资料','Lookup'),
 'dump':('角色记录','Character record'),'macro':('宏与按键设置','Macros'),
 'forget':('选择要遗忘的法术','Forget a spell')}
PAGED={'species_help','job_help','aptitudes','arena_log','travel_help','search_help','dump','manual'}
def heading(lines):
    first=lines[0].strip()
    if first=='TABLES OF APTITUDES':return 'aptitudes'
    if 'LIST OF CHARACTER SPECIES' in lines[1]:return 'species_help'
    if 'LIST OF CHARACTER BACKGROUNDS' in lines[1]:return 'job_help'
    if first=='Initialization log:' or any('arrows/pgup/pgdn to scroll' in s for s in lines):return 'arena_log'
    if first.startswith('Interlevel Travel ('):return 'travel_help'
    if first.startswith('Searching the stash-tracker'):return 'search_help'
    if '[toggle: !]' in first and 'match' in first:return 'search'
    if first.startswith(('Lookup information about','Describe which?')):return 'lookup'
    if first.startswith(('Editing macros.', 'Editing keymaps.', 'Input trigger key to edit or create a macro')):return 'macro'
    if 'character file.' in first and first.startswith(('Dungeon Crawl Stone Soup','Seeded DCSS')):return 'dump'
    if first.startswith('Your spells (forget)'):return 'forget'
    return ''

HELP={
'aptitudes':"""资质表示各个种族学习技能的快慢，后续表格列出具体数值。
建角时也可以参考种族介绍和推荐的种族职业组合。
--    无法学习
-5    极差
-4    很差，学习速度为标准的一半
-3    较差
-2    偏低
-1    略低
 0    标准
+1    略高
+2    较高
+3    很高
+4    优秀，学习速度为标准的两倍
+5    极佳

HP    升级时生命的成长比例，人类为 100%。
MP    魔力的固定修正值。
经验  影响升级所需经验，采用与技能资质相同的刻度，人类为 0。
意志  每级获得的魔法抵抗能力，人类为 +3。
按 PgDn 查看各族数值。表中保留原版缩写，便于对照。""",
'species_help':"""种族分为简单、进阶和高难三组。分组依据是上手时需要掌握的特殊机制。
熟悉游戏后，实际难度未必与分组一致。例如灯灵胜率较高，却有独特的施法规则。
每组内也按大致的上手难度排列，选择时可优先考虑自己喜欢的玩法。

种族名后的括号中是原版缩写。
第一人称按 A 查看天赋与变异，按 B → 3 查看可用的特殊能力。
体型和身体构造也会影响攻击方式、装备和移动。

人类适合作为比较基准。多数技能资质为 0，常规装备没有额外限制。
按 PgDn 阅读后续条目，F3 对照原文。""",
'job_help':"""职业决定开局技能和携带的物品。后续可以自由选择训练方向。
初次近战可试角斗士或狂战士，法术开局可试咒术师或游方法师。
同一个职业在不同种族手里表现不同，推荐组合会在建角时突出显示。
受体型和身体构造影响，一些组合的初始装备有所变化。

战士类职业
战士熟悉近身战斗，通常带着自选武器、鳞甲、盾牌和力量药水进入地牢。
角斗士在竞技场中接受过训练，擅长轻甲作战和投掷。
按 PgDn 阅读后续条目，F3 对照原文。""",
'branch':"""输入分支对应的字母，再选择要去的楼层。
Tab      重复上次跨层旅行
.        在当前分支选择楼层
< / >    前往最近的上行或下行楼梯
Ctrl-P   前往上级分支
*        查看已设置的路标
0–9      前往对应路标
_        查看已发现的祭坛""",
'depth':"""输入目标楼层的数字，按回车确认。
回车     前往默认楼层
0        前往当前分支入口
< / >    将默认楼层上调或下调一层
- 或 p   选择上级分支
$        选择在此分支到过的最深楼层
^        选择当前分支入口""",
'search_help':"""按 Ctrl-F，输入物品或地形的英文名或部分名称，回车搜索。
结果行开头的字母用于选择。方括号内标明所在楼层或随身携带。
在前往模式中，选择结果会开始自动寻路。
若只想阅读物品说明或查看商店内容，先按 ! 切换到查看模式。
/ 切换排序方式，= 切换是否隐藏重复及无用的物品。
可使用正则表达式。按 F3 查看完整英文语法说明。"""}

AIM_HELP="""查看与瞄准
Esc 取消    方向键移动光标    r 回到自己    v 查看详情
Ctrl-X 列出可见对象。瞄准时只列出有效目标。
查看模式    . 或回车前往光标位置    g 拾取    e 设置或移除禁行区
+ / - 切换怪物    ^ 陷阱    _ 祭坛    < / > 楼梯    Tab 商店与传送门
瞄准模式    回车或空格确认    . 在目标处停止    p 上一个目标
@ 忽略射程并在目标处停止    ! 忽略射程且继续穿透    : 切换路径显示
Shift 加方向键向对应方向发射    Q 选择动作    ( / ) 切换可用动作

巫师模式的瞄准命令
Ctrl-C 切换射线路径    D 查看怪物调试信息    o 给予物品
F 切换敌友关系    Ctrl-H 完全恢复怪物生命    P 施加神明祝福
m 移动怪物或玩家    M 触发施法失败效果    s 令怪物喊叫或说话
S 将怪物设为召唤物    w 计算最短路径    " 查看传送门调试信息
~ 指定变形种类    , 将怪物生命降为 1    Ctrl-F 放置拟态怪
F3 查看英文原文    Esc 返回"""

def guide(kind,lines,section=0):
    if kind=='target_help' and lines[0].strip().startswith('Examine surroundings'):
        return dict(enumerate(AIM_HELP.splitlines()))
    if kind in ('species_help','job_help'):
        # Use the current creation roster. F3 still exposes the native manual.
        from lobby import INFO,label
        names=list(INFO)
        pivot=names.index('Fighter')
        names=names[:pivot] if kind=='species_help' else names[pivot:]
        if section:
            start=(section-1)*14
            rows=[f'中文速查    第 {section+1} / 3 页    F3 对照英文手册']
            for name in names[start:start+14]:
                rows.extend(['',label(name)+'    '+INFO[name]])
            return dict(enumerate(rows))
        return dict(enumerate((HELP[kind]+'\n\n中文速查    第 1 / 3 页').splitlines()))
    title=heading(lines)
    if title=='travel_help':title='branch' if 'choose a branch' in lines[0] else 'depth'
    if title not in HELP:return None
    return dict(enumerate(HELP[title].splitlines()))

LOOKUP=dict(zip('mskacifgblptunwre','怪物 法术 技能 能力 卡牌 物品 地形 神明 分支 云雾 被动效果 状态 变异 灾厄 武器附魔 护甲附魔 弹药附魔'.split()))
def line(kind,text,tr):
    if kind=='aptitudes':
        if text.startswith('The abbreviations'):return '资质表缩写对照'
        if text.startswith('General skills'):return '通用技能与经验               近战与远程                   施法与魔法'
        if text.startswith(('Arm Ddg','Fgt ','Spc ')) and ' - ' not in text:return ' '*17+text
        if ' - ' in text:
            return '    '.join(t[:t.index('-')+1]+' '+tr(t.split('-',1)[1].strip().replace('hit points','生命').replace('magic points','魔力')) if '-' in t else t for t in re.split(r'  +(?=[A-Za-z&]{2,3} +-)',text))
        if row:=re.match(r'(.+?)\s+((?:[+-]?\d+%?|--)(?:\s+(?:[+-]?\d+%?|--))+)$',text):
            from wcwidth import wcswidth
            name=tr(row[1])
            # Preserve the numeric columns of the original aptitude table.
            return name+' '*max(1,17-wcswidth(name))+row[2].split()[0].rjust(3)+row[2][len(row[2].split()[0]):]
    if kind=='lookup':
        if text.startswith('Esc - '):return 'Esc 返回系统菜单'
        if text.startswith('Lookup information'):return '选择要查阅的类别，再输入英文名称。'
        if text=='search by school.':return '输入 @ 前缀可按学派搜索。'
        if text.startswith('Describe which?'):return '请选择要查阅的条目' + ('    Ctrl-S 按名称排序' if 'CTRL-S' in text else '')
        if text.startswith('Describe what?'):return text.replace('Describe what?', '查询名称：')
        if 'partial names and regexps' in text:return '输入英文名称，支持部分匹配和正则表达式。'
        if 'displayed by that symbol' in text:return '也可输入怪物符号，列出使用该符号的怪物。'
        if text.startswith('Describe a monster'):return '输入怪物英文名，支持部分名称和正则表达式。'
    if kind=='search':
        if '[toggle: !]' in text:
            mode='查看详情' if 'view' in text else '前往目的地'
            return f'找到 {text.split()[0]} 项    当前模式：{mode}   / 排序   = 筛选'
        text=re.sub(r'\((\d+) further duplicates?\)',r'（另有 \1 件相同物品）',text)
        text=text.replace('(skeletalised by now)','（现已化为骷髅）')
        text=text.replace('[carried]','[随身]').replace('[shop]','[商店]')
    if kind=='macro':
        if text.startswith('Editing '):return '编辑按键映射' if 'keymaps' in text else '编辑宏'
        if text.startswith('Input trigger key'):return '按要绑定的按键，Esc 取消。'
        if 'keycode' in text:return '按 ~ 输入按键代码'
        if 'Create/edit macro' in text:return '~  按键创建或编辑宏'
        if 'to clear selected' in text:return '方向键选择，回车编辑，退格清除选中项，? 查看帮助'
        if text.startswith('[!]'):return '!  切换按键映射与宏'
    if kind=='dump':
        if 'character file.' in text:return '角色记录    DCSS 0.35'
        text=text.replace('Message History','消息历史').replace('Vanquished Creatures','击败的生物').replace('creatures vanquished.','个生物被击败。').replace('Game seed:','地图种子：').replace('(custom seed)','（自定义种子）').replace('Illustrated notes','图文记录').replace('Levels and vault maps discovered:','已发现楼层与特殊区域：').replace('Entered wizard mode.','进入巫师模式。').replace('Reached XP level','达到等级').replace('began the quest for the Orb.','开始寻找佐特宝珠。')
        if 'Turns:' in text and ' the ' in text:
            name,_,role=text.partition(' the ')
            return name+' · '+tr(role.replace('Trooper','士兵').replace('Turns:','回合：'))
        text=re.sub(r'You are on level (\d+) of the Dungeon\.',r'位于地牢第 \1 层。',text.replace('No God','无信仰'))
        text=re.sub(r'You have visited (\d+) branches? of the dungeon, and seen (\d+) of its levels\.',r'已探索 \1 个分支，共 \2 层。',text)
        text=re.sub(r'You have visited 1 branch of the dungeon, and seen (\d+) of its levels\.',r'已探索 1 个分支，共 \1 层。',text)
        text=re.sub(r'You have collected (\d+) gold pieces\.',r'累计收集 \1 枚金币。',text)
        text=text.replace(' levels left',' 可用等级').replace(' the Trooper',' · 士兵')
    if kind=='arena_log':
        text=text.lstrip('_')
        if 'to scroll.' in text:return 'Esc 返回，方向键或 PgUp / PgDn 翻阅战报。'
        for src,dst in [('Initialization log:','对战记录'),(' enters the arena!','进入竞技场！'),('Winner:','获胜者：'),('Contest finished','对战结束'),('Final score:','最终比分：'),(' ties',' 次平局'),(' points at ','指向'),(' and mumbles some strange words.','，低声念着古怪的咒语。'),(' mumbles something strange.','低声念着古怪的咒语。'),(' flickers and vanishes for a moment.','身影一闪，短暂消失了。'),(' from afar with ','，使用的武器是'),(' hits ','击中'),(' of draining','（吸能）')]:
            text=text.replace(src,dst)
    return tr(text)


from functools import lru_cache
from pathlib import Path

NAMES={'the Shining One':'闪耀者','Acidic fog':'酸雾','Alcoholic mist':'酒雾','Antimagic Gaze':'反魔法凝视',
       'Bolt of Antimagic':'反魔法射线','Bolt of Devastation':'毁灭射线','Bolt of Cold':'寒冰射线',
       'Forgecraft':'锻造','Conjurations':'咒法','Hexes':'妖术','Maces & flails':'钉锤与连枷',
       'Spellcasting':'施法','Shields':'盾牌','Ranged weapons':'远程武器','Invocations':'祈祷'}
NAMES.update(zip('Degeneration|Exile|Pain|Torment|Velocity|Vitriol|Wild Magic|Wrath|The Cloud|The Dance|The Elements|The Elixir|The Illusion|The Orb|The Pentagram|The Rangers|The Storm|The Swarm|The Swine|The Tomb|The Wraith'.split('|'),
                 '退化 放逐 痛苦 折磨 迅捷 强酸 狂野魔法 愤怒 云雾 舞蹈 元素 灵药 幻象 宝珠 五芒星 游侠 风暴 虫群 猪群 陵墓 幽灵'.split()))

@lru_cache(maxsize=1)
def descriptions():
    db=Path(__file__).resolve().parents[1]/'stone_soup-console-0.35/dat/descript/zh'
    result={}
    for name in ('skills','branches','clouds','cards'):
        for block in (db/(name+'.txt')).read_text('utf8').split('%%%%'):
            parts=[s.strip() for s in block.splitlines() if s.strip() and not s.startswith('#')]
            if len(parts)>1 and not any('<' in s or '{{' in s for s in parts[1:]):
                result[parts[0].lower()]=''.join(parts[1:])
    return result

def description(lines,tr):
    from menu_zh import fill,branches
    head=lines[0].strip()
    if not head or not (lines[1].strip() or lines[2].strip()):return {}
    text={
        'Air Magic':'风系魔法能以疾风和雷电直接伤害敌人，也能借风加速移动或干扰周围的施法。提升风系技能会提高相关法术的成功率和威力。涉及多个学派时，计算采用这些学派的平均技能等级。',
        'Ice Cave':'冰洞由坚冰构成，四处回荡着野兽的嚎叫。数百年的融化与冻结，使洞壁上的精美雕刻和雕像变得模糊扭曲。',
        'Acidic fog':'强酸形成的雾气会灼伤并腐蚀其中的生物。具有腐蚀抗性即可免疫。',
        'Alcoholic mist':'浓烈的酒雾，穿行其中就可能喝醉。',
        'Black smoke':'一团黑烟。除非患有哮喘，否则没有危害。多格烟雾会遮挡视线，单格不会。'
    }.get(head) or descriptions().get(head.lower()) or descriptions().get(head.lower()+' cloud')
    if not text or any('_____' in row for row in lines):return {}
    stop=next((i for i,s in enumerate(lines) if s.strip().startswith(('The entrance to this branch','This branch','[!]', 'Clouds of this kind'))),len(lines))
    data={0:branches.get(head,NAMES.get(head,tr(head)))}
    data.update(fill(1,stop,text))
    for i in range(stop,len(lines)):
        s=lines[i].strip()
        if s.startswith('Clouds of this kind'):
            end=next((j for j in range(i,len(lines)) if lines[j].endswith('.')),i)+1
            data.update(fill(i,end,'冒险者制造的此类云雾在离开视野后会迅速消散。'))
        elif s.startswith('[!]'):data[i]='[!] 描述与引文'
        elif m:=re.match(r'This branch is (\d+) levels deep',s):data[i]=f'此分支共 {m[1]} 层。'
        elif m:=re.search(r'between levels (\d+) and (\d+) of the Dungeon',s):data[i]=f'入口位于地牢第 {m[1]} 至 {m[2]} 层。'
        elif s.startswith('This branch contains the entrances'):
            end=next((j for j in range(i,len(lines)) if lines[j].endswith('.')),i)+1
            dest=' '.join(lines[i:end]).partition('entrances to ')[2].rstrip('.')
            dest=dest.replace('Ecumenical Temple','Temple').replace('Lair of Beasts','Lair')
            data.update(fill(i,end,'可前往：'+'、'.join(branches.get(v,v) for v in re.split(r'(?:, | and |, and )(?:the )?',dest.removeprefix('the ')))))
    return data
