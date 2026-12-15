"""Character-creation views driven by the live 90-column DCSS menus."""
import re,sys,english
from functools import lru_cache
import localize
from wcwidth import wcswidth,wcwidth
from dungeon_entrance import view,INK

GOLD='f6c278'; PALE='e0eff3'; MUTED='87a8be'; AQUA='79dacc'
PAPER='0c1929'; RAIL='14293d'; LINE='304b60'; HOT='214459'
MODES=['标准冒险','指定地图种子','新手教程','提示模式','地牢冲刺','游戏说明','竞技场','高分榜']
MODE_INFO=['深入地牢，寻找传说中的佐特宝珠。','输入种子，重访同一座地牢。','从移动、探索和战斗学起。','一边冒险，一边获得操作提示。','在紧凑的特殊地图中挑战极限。','翻阅第一人称操作与游戏规则。','观看怪物之间的对决。','回顾冒险记录与得分。']
INFO=dict(line.split('|') for line in """Gnoll|均衡成长，所有技能同步提升，不能单独专精。
Minotaur|擅长正面作战，受到近战攻击时能用角反击。
Merfolk|善使长柄武器，在水中更加灵活。
Gargoyle|石质身躯带来自然护甲和多种抗性，生命较少。
Mountain Dwarf|擅长重甲与锻造，穿甲施法受到的影响较小。
Draconian|鳞片代替身体护甲，成长后显现龙族血脉。
Troll|生命力旺盛，伤口愈合快，利爪适合徒手战斗。
Deep Elf|魔力充沛，精通多系法术，身体较脆弱。
Barachi|跳跃能越过障碍，日常移动较慢。
Human|天赋均衡，成长灵活，可自由选择发展方向。
Revenant|不死之躯，在近战与魔法之间切换。
Kobold|夜视范围较小，适合潜行和近身突袭。
Demonspawn|随等级提高逐渐显现独特的恶魔变异。
Djinni|以生命施法，升级时自动获得新的法术。
Oni|身形高大，生命充足，适合重型武器。
Spriggan|行动迅捷，闪避与潜行出众，装备受体型限制。
Tengu|擅长攻击魔法，成长后能在空中机动。
Coglin|双持武器作战，能组装专属装置。
Gale Centaur|擅长机动作战，利用速度拉开距离。
Vine Stalker|再生能力强，啃咬可汲取魔力。
Poltergeist|无形的幽灵，装备规则与活人不同。
Demigod|属性成长出色，但无法信奉神明。
Formicid|四臂能同时使用双手武器与盾牌，无法传送。
Naga|行动缓慢，能吐毒，成长后可以缠绕敌人。
Octopode|能同时佩戴八枚戒指，难以穿戴常规护甲。
Felid|灵巧的猫族，不能使用常规装备，拥有额外生命。
Mummy|不死之躯，无需呼吸，无法饮用药水。
Fighter|携带护甲、盾牌与力量药水，适合稳步推进。
Gladiator|身手灵活的近战斗士，擅长借投掷物控制敌人。
Monk|轻装近战，初次信奉神明时能获得额外虔诚。
Hunter|以远程攻击为主，适合在敌人近身前削弱它们。
Brigand|精于潜行与短刃，善用飞镖制造突袭机会。
Warper|以空间魔法改变敌我距离，再寻找近战机会。
Hexslinger|以咒术干扰敌人，配合远程攻击。
Enchanter|用咒术让敌人失去防备，伺机刺杀。
Reaver|结合近战和破坏性魔法的战斗法师。
Berserker|追随特洛戈，以狂暴换取短时间的战斗优势。
Cinder Acolyte|追随伊格尼斯，运用火焰的力量。
Chaos Knight|侍奉反复无常的佐姆，冒险充满变数。
Artificer|依靠魔法装置和唤起技能应对危机。
Wanderer|初始技能与行囊由命运决定。
Delver|从更深的地牢开始，需要寻找向上的道路。
Shapeshifter|利用变形护符改变身体，以徒手攻击为主。
Stalker|以变形和突袭寻找制敌机会。
Mystic|在变形与法术之间寻找配合。
Hedge Wizard|掌握多种入门法术，善于随机应变。
Conjurer|用直接伤害法术从远处击溃敌人。
Summoner|召唤盟友，借助数量和站位取得优势。
Necromancer|汲取生命，驾驭亡者的力量。
Forgewright|创造魔法构造物，让它们协助作战。
Fire Elementalist|用火焰制造爆炸与持续伤害。
Ice Elementalist|运用寒冰进行防御和区域控制。
Air Elementalist|以电击和风暴攻击敌人。
Earth Elementalist|利用岩石与大地的力量打击敌人。
Alchemist|善用毒素、炼金反应与范围控制。""".splitlines())

@lru_cache(maxsize=512)
def color(fg,bg):
    return '\033[0;38;2;'+';'.join(str(int(fg[i:i+2],16)) for i in (0,2,4))+';48;2;'+';'.join(str(int(bg[i:i+2],16)) for i in (0,2,4))+'m'

PAGES={'seed':'指定地图种子','lessons':'新手教程','hints':'提示模式','sprint':'地牢冲刺',
       'manual':'游戏说明','arena':'竞技场','scores':'高分榜','results':'竞技场战报','welcome':'提示模式 · 出发前','lessonstart':'第一人称课堂'}
LESSONS=[
 ('移动与探索','用 w 前进，a / d 转向。观察小地图上的 *，找到楼梯。'),
 ('怪物与战斗','靠近敌人按空格攻击。学会等待、撤退和远程攻击。'),
 ('物品与背包','按 , 拾取，按 i 打开背包。点击物品查看用途并装备。'),
 ('魔法与施法','按 B 管理法术，切到法术库学习。按大写 Z 施法。'),
 ('神明与神力','按 I 查看信仰，按 B 进入特殊能力。留意虔诚与疲惫。')]
HINTS=[('山地矮人 · 狂战士','近战入门。空格攻击，按 B → 3 使用神赐能力。'),
 ('深精灵 · 咒法师','保持距离，按 B 查看法术，按大写 Z 施法。'),
 ('牛头人 · 猎人','善用远程攻击。按 f 瞄准，使用方向键移动目标。')]
SPRINT=[('红发索尼娅','逐室推进，留意门后的强敌。'),('门卡乌拉的紫罗兰要塞','探查水道与密室。'),
 ('十枚符文的挑战','收集符文，迎接连续挑战。'),('费达斯的疯狂冲刺','穿过植物丛生的险地。'),
 ('几何城堡冲刺','在逐层扩大的战场中生存。'),('雷霆穹顶','迎战一波又一波敌人。'),
 ('深坑','探索相互连通的战斗房间。'),('鲜血竞技场','在混战中寻找生路。'),('一线天','沿狭长的通道不断推进。')]
GUIDE=[
 ('视角与移动',['w / s 前进与后退，a / d 每次转向 45 度。','z / c 左右平移。转向后前进，即可斜走。','小地图上 @ 是你，前方空地以 * 标出。','朝门移动即可开门。站上楼梯后按 e，或用 < 和 >。']),
 ('战斗与恢复',['走向敌人或按空格攻击相邻目标。','用英文句号等待一回合。安全时按 5 休息。','按 f 进入远程瞄准，用方向键选目标，回车确认。','被包围时退向窄道。离开近身敌人可能受到借机攻击。']),
 ('装备与背包',['英文逗号拾取。小写 i 打开背包，数字 2 查看装备。','点击物品查看详情，再点底部操作。Esc 逐层返回。','需要喝药时在背包选择药水，再按详情所示的键。','第一人称下 q 是保存退出，请勿用它直接喝药。']),
 ('魔法与信仰',['B 打开魔法，1 已学法术，2 法术库，3 特殊能力。','法术库用 Tab 切换记忆和描述，留意失败率。','大写 Z 选择法术，方向键瞄准，空格确认，Esc 取消。','在神坛上按 > 祈祷。I → 4 查看信仰与虔诚。']),
 ('人物与成长',['大写 I 打开人物，查看生命、抗性和装备。','按 2 管理技能，3 查看天赋与变异，4 查看信仰。','升级时按大写 S / I / D，或点选力量、智力、敏捷。','优先训练当前最常使用的技能。']),
 ('地图与旅程',['X 打开本层地图，2 查看分支，3 查看视野内对象。','o 自动探索。遇到敌人或重要发现会停下。','L 查看消息历史，按 2 查看符文。','找到佐特宝珠，再带它返回地表。']),
 ('存档与显示',['第一人称按 Q 保存退出，回到开场可选存档继续。','F2 切换原版。原版用大写 S 保存，大写 Q 放弃角色。','F3 切换语言，F4 重新读取本层地形。','F5 / F6 调整字号，F7 恢复默认视图。' if sys.platform=="win32" else '使用终端快捷键缩放字体。','此版本使用独立巫师存档，冒险不计入原版高分榜。'])]
DUELS=[('西格蒙德 对 杰西卡','Sigmund v Jessica'),('兽人小队 对 哥布林群','3 orc v 6 goblin'),('九头蛇 对 食人魔','hydra v 3 ogre')]
def extra_page(rows):
    head=rows[0].strip()
    if 'choice of lessons:' in rows[2]:return 'lessons'
    if 'choice of maps:' in rows[2]:return 'sprint'
    if 'You can be:' in rows[2] and 'hints mode' in ''.join(rows):return 'hints'
    if head.startswith('Play a game with a custom seed'):return 'seed'
    if head.startswith('Dungeon Crawl Help'):return 'manual'
    if 'High Scores' in head:return 'scores'
    if head.startswith('Enter your choice of teams:'):return 'arena'
    if head.startswith('Arena results:'):return 'results'
    if head.startswith(('Welcome to Dungeon Crawl!','提示模式指南')):return 'welcome'
    if 'Health:' in rows[2] and '--more--' in rows[-1] and re.search(r'第 [1-5] 课 ·', ''.join(rows[21:])):return 'lessonstart'
    return ''

def page(rows):
    if 'really overwrite?' in rows[3]:return 'overwrite'
    if 'Enter your name:' in rows[3] and 'Choices:' in rows[5]:return 'home'
    if 'Please select your species.' in rows[0]:return 'species'
    if 'Please select your background.' in rows[0]:return 'job'
    if 'You have a choice of weapons.' in rows[2]:return 'gear'
    if 'What is your name today?' in rows[2]:return 'name'
    if 'Do you want to play this combination?' in rows[2]:return 'roll'
    return extra_page(rows)

def label(text):
    return localize.front.words.get(text,localize.translate(text))

def save_identity(display):
    # Crawl decorates nonstandard games, e.g. "[Tutorial] Ada, a level ...".
    # Square brackets aren't legal in a character name.
    match=re.fullmatch(r'\[([^\]]+)\]\s+(.+)',display)
    return (match[1],match[2]) if match else ('',display)

def save_label(display):
    mode,name=save_identity(display)
    tag={'Tutorial':'教程','Hints':'提示模式','Sprint':'地牢冲刺','Seeded':'指定种子','Descent':'下降模式'}.get(mode,mode)
    return f'【{tag}】{name}' if tag else name

# Hand-drawn terminal lettering for 地牢爬行：石头汤. Each cell holds two pixels.
TITLE_PIXELS="""
..#....#... .....#..... ....##........ ..#..###### ........... ......#.... .....######
..#....#... ......#.... .###...####### .#......... .########## ..##..#.... .#.......#.
..#..#.#... ########### .#.#.#.#..#..# #.......... ....#...... ...#..#.... ..#.....#..
####.#.#..# #.........# .#.#.#.#..#..# ...######## ....#...... ......#.... .......#...
..#..#.#.## ..#..#..... .#.#.#.#..#..# ..#.....#.. ...#....... .##...#.... #.....#....
..#..#.##.# ..########. .#.#.#.####### .##.....#.. ...######## ..#...#.... .#...######
..#.##.#..# .#...#..... .#.#.#.#...... #.#.....#.. ..##......# ......#.... .....#..#.#
..##.#.#.## .....#..... .#.#.#.#...... ..#.....#.. .#.#......# ########### ..#..#..#.#
..#..#.#... ########### .#.#.#.#...... ..#.....#.. #..#......# .....#.#... ..#.#..#..#
.###.#....# .....#..... .#.#.#.#.....# ..#.....#.. ...#......# ....#...#.. .#....#...#
#....###### .....#..... #..#....#####. ..#....##.. ...######## .###.....## #...##..##.
""".strip().splitlines()

@lru_cache(maxsize=2)
def title_banner(spaced):
    gap='..' if spaced else '.'
    pixels=[]
    for i,line in enumerate(TITLE_PIXELS):
        glyphs=line.split()
        separator='##' if i in (3,4,7,8) else '..'
        pixels.append(gap.join(glyphs[:4]+[separator]+glyphs[4:]))
    width=len(pixels[0])
    height=len(pixels)
    tones=('fff6cc','ffecad','ffdc8d','ffcf72','f8bc5c','eda04c','dc8239','c87232')
    def pixel(x,y):
        if y<height and pixels[y][x]=='#':return tones[y*len(tones)//height]
        return PAPER
    return [[('▀',a,b) if a!=b else (' ',a,b)
             for x in range(width) for a,b in [(pixel(x,y),pixel(x,y+1))]]
            for y in range(0,height,2)]

class Lobby:
    english=False
    def __init__(self,music=None):
        self.music=music
        self.channel=0
        self.settings=False
        self.statement=False
        self.removed=''
        self.invalidate()
    def invalidate(self):
        self.pending=''
        self.selected_save=''
        self.save_names=set()
        self.warning=''
        self.old=None
        self.hits=[]
        self.pointer=(-1,-1)
        self.kind=''
        self.topic=0
    def point(self,x,y):
        self.pointer=(x,y)
        return next((key for a,b,c,d,key in self.hits if a<=x<b and c<=y<d),'')
    def put(self,x,y,text,fg=PALE,bg=PAPER,width=None):
        if self.english:text=english.text(text)
        if not 0<=y<self.h:return
        end=min(self.w,x+width if width is not None else self.w)
        if width is not None:
            self.cells[y][x:end]=[(' ',fg,bg)]*(end-x)
        for c in text:
            n=wcwidth(c)
            if n<1:continue
            if x+n>end:break
            self.cells[y][x]=(c,fg,bg)
            if n==2:self.cells[y][x+1]=('',fg,bg)
            x+=n
    def button(self,x,y,w,key,text,selected=False,dim=False,tall=False):
        h=2 if tall else 1
        self.hits.append((x,x+w,y,y+h,key))
        mx,my=self.pointer
        hot=x<=mx<x+w and y<=my<y+h
        fg,bg=(INK,GOLD) if selected else (PALE,HOT) if hot else (MUTED if dim else PALE,RAIL)
        self.put(x,y,(' > ' if selected or hot else '   ')+text,fg,bg,w)
        return hot
    def render(self,rows,styles,w,h,t):
        kind=page(rows) if rows else 'loading'
        if not kind:return ''
        if self.old is None or (self.kind,self.w,self.h)!=(kind,w,h):
            self.invalidate()
        self.kind=kind
        self.w,self.h=w,h
        self.hits=[]
        self.cells=[[(' ',PALE,PAPER)]*w for _ in range(h)]
        wide=w>=120 and h>=28
        panel=min(100,max(92 if kind=='home' else 78,int(w*.43))) if wide else w
        art=w-panel
        home=kind=='home' and not (self.statement or self.settings or self.pending)
        if art:
            for y,line in enumerate(view(art,h,t)):self.cells[y][:art]=line
            for y in range(h):self.put(art,y,'|',LINE,INK)
            if art>=42:self.put(3,1,'◇ 地牢入口  /  D:1',GOLD,INK)
        x=art+4
        width=panel-8
        # Reserve the title inside the menu while keeping a visible save row.
        offset=min(7,h-24) if home else 0
        height=min(h-offset,46)
        top=offset+(h-offset-height)//2
        if home:
            banner=english.banner() if self.english else title_banner(panel>=100)
            start=art+(panel-len(banner[0]))//2
            y0=max(0,top-6)
            for y,line in enumerate(banner,y0):
                self.cells[y][start:start+len(line)]=line
            subtitle='D U N G E O N   C R A W L   /   S T O N E   S O U P'
            self.put(x,y0+len(banner),('S T O N E    S O U P' if self.english else subtitle).center(width),AQUA)
            if top>=6:self.put(x,top+2,'─'*width,LINE)
        else:
            self.put(x,top,'地牢爬行：石头汤    /    3D  0.35',AQUA)
            self.put(x+width-14,top,'V 1.1   /   EN' if self.english else 'V 1.1   /   CN',MUTED)
            self.put(x,top+1,'-'*width,LINE)
        if not art and not home:
            # A small moving constellation even when the art pane is collapsed.
            track=width-51
            self.put(x+34,top,'.'+' '*(track-2)+'.',LINE)
            self.put(x+35+int(t*3)%(track-5),top,'-*-',GOLD)
        if kind=='loading':
            y=h//2
            self.put(x,y-2,'地牢爬行：石头汤',GOLD)
            self.put(x,y,'正在准备地牢与角色档案' + '.'*(int(t*3)%4),PALE)
            self.put(x,y+2,'-'*width,LINE)
            self.put(x+int(t*10)%(width-5),y+2,'-<*>-',AQUA)
            self.put(x,y+4,'首次启动需要建立缓存，请稍候。',MUTED)
            return self.flush()
        if kind in PAGES:
            self.extra(kind,rows,styles,x,top,width,height,'_' if int(t*2)%2 else ' ')
            return self.flush()
        label_text=(lambda s:s) if self.english else label
        save_text=(lambda s:s) if self.english else save_label
        title_text=(lambda s:s) if self.english else localize.title
        heading={'overwrite':'同名存档','home':'踏入地牢','species':'选择种族','job':'选择职业','gear':'选择初始武器','name':'为冒险者命名','roll':'随机角色'}[kind]
        self.put(x,top+3,heading+'   /   第一人称  V 1.1' if home else heading,GOLD)
        progress={'home':'冒险大厅','overwrite':'存档保护','species':'种族','job':'职业','gear':'初始装备','name':'命名','roll':'随机组合'}[kind]
        if self.english:progress=english.text(progress)
        self.put(x+width-wcswidth(progress),top+3,progress,MUTED)
        self.put(x,top+height-3,'-'*width,LINE)
        self.put(x,top+height-2,'F1 帮助    F3 中英切换    F5 / F6 字号    F7 恢复 235×56' if sys.platform=="win32" else 'F1 帮助    F3 中英切换    使用终端快捷键缩放字体',MUTED)
        self.put(x,top+height-1,'左键选择    方向键移动    回车确认    Esc 返回',AQUA)
        cursor='_' if int(t*2)%2 else ' '
        if kind=='overwrite':
            self.put(x,top+8,'已存在同名角色    '+rows[2].split('?',1)[-1].strip(),GOLD)
            self.put(x,top+10,'覆盖后将失去原来的冒险进度。',PALE)
            self.button(x,top+13,width,'n','[n] 返回修改名字',True)
            self.put(x,top+15,'只有确定要覆盖时，才按键盘上的大写 Y。','fa9573')
            self.put(x,top+height-1,'[n] 取消并返回命名    /    [Y] 确认覆盖',AQUA,PAPER,width)
        elif kind=='home':
            if self.statement:
                self.put(x,top+3,'声明',GOLD,width=width)
                self.button(x+width-20,top+3,20,'\x1b','返回大厅 (Esc)')
                motto='取之于开源，亦馈之于开源。'
                if self.english:motto=english.text(motto)
                self.put(x+(width-wcswidth(motto))//2,top+6,motto,GOLD)
                sections=[
                    ('关于本项目',[
                        '这是 GDS 基于《Dungeon Crawl Stone Soup》命令行版创作的非官方作品。',
                        '借着声音、动作与现代交互，邀你在终端里以第一人称视角，',
                        '走进那座记忆中的字符地牢。']),
                    ('开源许可',[
                        'GDS 自主开发的第一人称系统及原创美术、动画、音乐和音效',
                        '采用 MIT 许可证，允许使用、修改、分发及商用。',
                        '复制或分发全部或实质性部分时，请保留版权声明和许可声明。',
                        'DCSS 本体及受其约束的衍生部分遵循 GPL-2.0-or-later。',
                        '第三方资源和组件遵循各自的许可证。']),
                    ('致谢',[
                        '感谢 DCSS 历代开发者和社区贡献者。',
                        '你们长久以来的分享，让这座地牢有了新的入口。'])]
                row=top+8
                for section_title,lines in sections:
                    self.put(x,row,section_title,AQUA)
                    for line in lines:
                        row+=1
                        self.put(x,row,line,PALE,width=width)
                    row+=2 if height<34 else 3
                self.put(x,top+height-2,'Copyright © 2026 GDS',GOLD,width=width)
                self.put(x,top+height-1,'回车或 Esc 返回大厅',AQUA,width=width)
                return self.flush()
            if self.music and self.settings:
                self.put(x,top+3,'设置    /    声音',GOLD,width=width)
                for i,(channel_name,channel) in enumerate((('主界面音乐',self.music),('战斗配乐',self.music.combat))):
                    y=top+6+i*6
                    v=channel.volume
                    tag=f'sound:{i}:'
                    self.button(x,y,26,tag+'select',f'{channel_name}   {v}%',self.channel==i)
                    self.button(x+28,y,18,tag+'m','[M] '+('静音' if v else '恢复声音'))
                    self.button(x+48,y,22,tag+'r',f'[R] 默认 {channel.default}%')
                    y+=2
                    self.button(x,y,9,tag+'vol-','- 5%')
                    self.button(x+width-9,y,9,tag+'vol+','+ 5%')
                    span=width-22
                    for j in range(span+1):
                        px=x+10+j
                        lit=v and j*100<=v*span
                        self.put(px,y,'=' if lit else '-',GOLD if lit else MUTED)
                        self.hits.append((px,px+1,y,y+1,tag+'vol:'+str(round(j*100/span))))
                self.put(x,top+17,'战斗配乐含探索、战斗与事件音乐，音效独立播放。',MUTED)
                tip=('SSH 连接保持静音' if self.music.remote else '当前音频设备不可用' if not self.music.enabled
                     else '自动保存，仅调节本游戏的音乐。')
                self.put(x,top+19,tip if self.music.saved and self.music.combat.saved else '部分设置未能写入，修改仅本次有效。',MUTED)
                self.button(x,top+21,24,'\x1b','返回大厅 (Esc)')
                self.put(x,top+height-1,'上下选择    左右调节    M 静音    R 默认    回车或 Esc 返回',AQUA,width=width)
                return self.flush()
            if not self.pending:
                self.button(x+width-50,top+3,16,'F3','中文 (F3)' if self.english else 'English (F3)')
                self.button(x+width-33,top+3,16,'F8','声明 (F8)')
            if self.music and not self.pending:
                self.button(x+width-16,top+3,16,'F4','设置 (F4)')
            if self.pending:
                self.put(x,top+7,'删除角色存档    /    '+save_text(self.pending),'fa9573',width=width)
                self.put(x,top+10,'角色将从续玩列表移除，存档保留在「deleted_saves」文件夹。',PALE,width=width)
                if self.warning:self.put(x,top+17,self.warning,'fa9573',width=width)
                self.button(x,top+13,width,'n','取消，返回大厅 (Esc)',True)
                self.button(x,top+15,width,'Y','确认删除 (大写 Y)')
                self.put(x,top+height-1,'回车或 Esc 取消    /    大写 Y 确认删除',AQUA,PAPER,width)
                return self.flush()
            self.selected_save=''
            self.save_names=set()
            entries=[j for j in range(5,13) if rows[j][17:].strip()]
            saves=[]
            if 'Saved games:' in rows[14]:
                for j in range(14,32):
                    if not rows[j][17:].strip():break
                    saves.append(j)
            entries+=saves
            current=next((i for i,j in enumerate(entries) if styles[j][17][1]!='default'),0)
            def choose(i):
                n=i-current
                return ('\x1b[B' if n>0 else '\x1b[A')*abs(n)+'\r'
            name=rows[3].split(':',1)[1].strip()
            self.put(x,top+5,'姓名   '+(name+cursor if name else cursor+' 直接输入，或在建角后命名'),PALE,RAIL,width)
            step=2 if height>=38 else 1
            y=top+7
            focus=current
            for i,j in enumerate(entries[:8]):
                if self.button(x,y+i*step,width,choose(i),MODES[j-5],current==i,tall=step==2):focus=i
            y+=8*step
            self.put(x,y,MODE_INFO[focus] if focus<8 else '按回车继续冒险，或选择新游戏。',AQUA)
            y+=2
            notice='已删除 '+save_text(self.removed)+'，备份已保留。' if self.removed else ''
            self.put(x,y,self.warning or notice or '继续冒险    /    存档                         选中后按 Del 删除',GOLD,width=width)
            y+=1
            if not saves:self.put(x,y,'尚无存档，选择上方的标准冒险开始新旅程。',MUTED)
            cap=top+height-5-y
            first=min(max(0,current-8-cap+1),max(0,len(saves)-cap))
            for i,j in enumerate(saves[first:first+cap],8+first):
                raw=rows[j][17:].strip()
                m=re.match(r'(.+?), (?:a|an) level (\d+) (.+)',raw)
                desc=f'{save_text(m[1])}    ·    等级 {m[2]}    {label_text(m[3])}' if m else ('+  新游戏' if raw=='New Game' else raw)
                if m:
                    self.save_names.add(m[1])
                    if i==current:self.selected_save=m[1]
                    self.button(x,y,width-16,choose(i),desc,i==current)
                    self.button(x+width-15,y,15,'delete:'+m[1],'删除 (Del)')
                else:self.button(x,y,width,choose(i),desc,i==current)
                y+=1
            quick=next((r for r in rows if '[tab] quick-load last game:' in r),'')
            if quick and y<top+height-4:
                self.button(x,y,width,'\t','[Tab] 快速续玩    '+title_text(quick.split(':',1)[1].strip()))
            if h>=32:
                self.put(x,top+height-4,'缩小字体可提高第一人称分辨率。',MUTED)
            else:self.put(x,top+height-4,'按 F5 缩小字体，进入迷宫需要至少 32 行。' if sys.platform=="win32" else '请缩小终端字体，进入迷宫需要至少 32 行。',MUTED)
        else:
            who=rows[0].strip().split('. Please')[0].rstrip('.')
            who=re.sub(r'^(?:Welcome,? ?|You are (?:an? )?)','',who)
            who=who.replace('unnamed ','未命名  ')
            if ' the ' in who:who=title_text(who)
            elif not rows[0].startswith('Welcome, ') or who.startswith('未命名'):who=label_text(who)
            self.put(x,top+4,who or '未命名的冒险者',AQUA)
            if kind in ('name','roll'):
                y=top+height//2-2
                if kind=='name':
                    name=rows[2].split('?',1)[1].strip()
                    self.put(x,y-2,'请用键盘输入角色名',MUTED)
                    self.put(x,y,'  '+name+cursor,GOLD,RAIL,width)
                    if rows[3].strip():self.put(x,y+1,label_text(rows[3].strip()),GOLD,width=width)
                    buttons=[('*','随机姓名'),('\r','开始冒险'),('\x1b','返回开场')]
                else:
                    self.put(x,y,'使用这个种族和职业组合开始游戏吗？',PALE)
                    buttons=[('Y','接受组合'),('n','重新随机'),('q','返回')]
                for i,(key,text) in enumerate(buttons):
                    self.button(x+i*(width//3),y+3,width//3-1,key,text,i==1 if kind=='name' else i==0)
                for i,s in enumerate(rows[5:9]):
                    if s.strip():self.put(x,y+5+i,label_text(s.strip()),GOLD,width=width)
            else:
                self.choices(rows,styles,kind,x,top,width,height)
        return self.flush()

    def command(self,k):
        if self.kind=='home':
            if self.statement:
                if k in ('\r','\x1b','F8'):self.statement=False
                return ''
            if k=='F8' and not self.pending and not self.settings:
                self.statement=True
                return ''
            if self.music and not self.pending:
                if self.settings:
                    if k.startswith('sound:'):
                        _,index,k=k.split(':',2)
                        self.channel=int(index)
                    m=(self.music,self.music.combat)[self.channel]
                    if k in ('\r','\x1b','F4'):self.settings=False
                    elif k in ('\x1b[A','\x1b[B','\t'):self.channel=1-self.channel
                    elif k in ('vol-','-','\x1b[D'):m.adjust(m.volume-5)
                    elif k in ('vol+','+','=','\x1b[C'):m.adjust(m.volume+5)
                    elif k.lower()=='m':m.adjust(0 if m.volume else m.previous)
                    elif k.lower()=='r':m.adjust(m.default)
                    elif k.startswith('vol:'):m.adjust(int(k[4:]))
                    return ''
                if k=='F4':
                    self.settings=True
                    return ''
            if self.pending:
                if k=='Y':return 'archive:'+self.pending
                if k in ('n','N','\r','\x1b'):self.pending=self.warning=''
                return ''
            self.removed=''
            self.warning=''
            if k=='\x1b[3~' or k.startswith('delete:'):
                name=self.selected_save if k=='\x1b[3~' else k[7:]
                if name in self.save_names:self.pending=name
                else:self.warning='请先用方向键选中要删除的存档。'
                return ''
        if self.kind=='results' and k in (' ','\x1b'):return '\r'
        if self.kind=='manual':
            if k in ('\x1b[A','\x1b[D','\x1b[B','\x1b[C','\t'):
                self.topic=(self.topic+(-1 if k in ('\x1b[A','\x1b[D') else 1))%len(GUIDE)
                return ''
            if k in tuple('1234567'):
                self.topic=int(k)-1
                return ''
            if k not in ('F3','F1','\x1b','\x60','F2'):return ''
        return k

    def extra(self,kind,rows,styles,x,top,width,height,cursor):
        guide=english.GUIDE if self.english else GUIDE
        label_text=(lambda s:s) if self.english else label
        bottom=top+height-5
        self.put(x,top+3,PAGES[kind],GOLD)
        self.put(x+width-16,top+3,'第一人称  /  3D',MUTED)
        self.put(x,bottom+2,'─'*width,LINE)
        self.put(x,bottom+3,'F1 操作指南    F3 中英切换    F5 / F6 字号    F7 恢复' if sys.platform=="win32" else 'F1 操作指南    F3 中英切换    使用终端快捷键缩放字体',MUTED)
        self.put(x,bottom+4,'鼠标左键选择    Esc 返回',AQUA)
        def line(i,t,fg=PALE):self.put(x,top+i,t,fg,width=width)
        def btn(y,k,text,on=False):return self.button(x,y,width,k,text,on)
        def bar(y,options):
            span=width//len(options)
            for j,(k,t) in enumerate(options):self.button(x+j*span,y,span-1,k,t)
        if kind not in ('welcome','lessonstart','results'):self.button(x+width-15,bottom,15,'\x1b','返回 (Esc)')
        if kind in ('lessons','hints','sprint'):
            entries={'lessons':LESSONS,'hints':HINTS,'sprint':SPRINT}[kind]
            line(5,{'lessons':'选择一节课程    /    按字母开始，沿途会出现操作教学。','hints':'选择一位冒险者    /    在真实地牢中获得即时建议。','sprint':'选择挑战地图    /    选好地图后再创建角色。'}[kind],AQUA)
            step=min(4,(height-16)//len(entries))
            focus=chosen=0
            for j in range(len(entries)):
                if any(bg!='default' for fg,bg in styles[4+j][:8]):chosen=j
            focus=chosen
            for j,(name,brief) in enumerate(entries):
                key=chr(97+j)
                y=top+7+j*step
                if self.button(x,y,width,key,'  '+key+'    '+name,j==chosen,tall=step>=3):focus=j
                if step>=4:self.put(x+2,y+2,brief,MUTED,width=width-2)
            if step<4:self.put(x,bottom-3,entries[focus][1],AQUA,width=width)
            if kind!='lessons':self.button(x,bottom,20,'*','随机选择 (*)')
            if kind=='sprint':self.button(x+22,bottom,18,'%','种族资质 (%)')
            self.put(x,bottom+4,'左键或字母选择    ↑ ↓ 移动    Enter 确认    Esc 返回',AQUA,PAPER,width)
        elif kind=='manual':
            line(5,'选择主题或按数字翻页。F2 可进入原版完整手册。',AQUA)
            for i,(name,_) in enumerate(guide):
                self.button(x+i%3*(width//3),top+7+i//3*2,width//3-1,str(i+1),str(i+1)+'  '+name,i==self.topic)
            title,notes=guide[self.topic]
            line(14,title,GOLD)
            for i,t in enumerate(notes):line(16+i*(2 if height>=33 else 1),t)
            self.button(x,bottom,20,'\x1b[D','上一页 (←)')
            self.button(x+22,bottom,20,'\x1b[C','下一页 (→)')
        elif kind=='seed':
            value=rows[4][5:28].strip()
            focus=next((i for i,(j,a) in enumerate([(4,30),(4,42),(10,1),(11,52)],1) if styles[j][a][1]!='default'),0)
            def go(n):return '\t'*((n-focus)%5)
            line(6,'相同版本和种子会生成相同的初始布局、怪物与物品。')
            line(8,'输入数字，填 0 表示随机。按 Tab 可切换选项。',MUTED)
            btn(top+10,go(0) or '\t'*5,'  种子    '+value+(cursor if not focus else ''),not focus)
            bar(top+12,[(go(0)+'-','清空 (-)'),(go(0)+'d','今日种子 (d)'),(go(0)+'\x7f','退格 (Backspace)')])
            checked='[X]' in rows[10].upper()
            btn(top+15,go(3)+' \t\t',('  [已开启]' if checked else '  [已关闭]')+'    预先生成整座地牢',focus==3)
            line(17,'预生成会延长开局等待时间。',MUTED)
            btn(top+20,go(4)+'\r','下一步 · 创建角色 (Enter)',focus==4)
        elif kind=='arena':
            value=rows[2].strip()
            line(5,'选择预设对阵，或用英文输入两队，以 v 分隔。',AQUA)
            line(7,'例    3 orc v 6 goblin    /    三名兽人对六名哥布林',MUTED)
            line(9,'  '+next((n for n,key in DUELS if key==value),value)+cursor,GOLD)
            for j,(name,key) in enumerate(DUELS):
                btn(top+11+2*j,'\x7f'*len(value)+key,'  '+name,value==key)
            bar(top+18,[('\x7f','退格'),('\x7f'*max(1,len(value)),'清空'),('\r','开始对战 (Enter)')])
            if rows[1].strip():line(20,label_text(rows[1].strip()),GOLD)
        elif kind=='scores':
            line(5,'本机记录    /    第一人称巫师存档不参与原版排名。',AQUA)
            if 'No high scores' in rows[2]:
                line(10,'暂无高分记录',GOLD)
                line(12,'原版计分冒险结束后，成绩会列在这里。',MUTED)
            else:
                for j,r in enumerate(rows[2:height-11]):line(7+j,label_text(r.strip()))
        elif kind=='results':
            line(6,'对战结束',AQUA)
            for j,r in enumerate(rows[1:height-10]):
                s=r.strip().replace('Final score:','最终比分').replace('ties','平局').replace('tie]','平局]')
                if s.startswith('Hit any key'):continue
                if s:line(7+j,r.strip() if self.english else label(s.replace('Sigmund','西格蒙德').replace('Jessica','杰西卡')),GOLD if '最终比分' in s else PALE)
            bar(bottom,[('\x10','完整战报 (Ctrl-P)'),(' ','返回大厅 (空格)')])
            self.put(x,bottom+4,'Ctrl-P 查看完整战报，点击返回大厅或按空格、回车离开。',AQUA,PAPER,width)
        else:
            lines=[s.strip(' _') for s in (rows[21:] if kind=='lessonstart' else rows) if s.strip(' _') and '--more--' not in s and 'ZOBJ' not in s]
            y=top+6
            for text in lines:
                while text and y<bottom-1:
                    part=localize.clip(text,width-2)
                    self.put(x+1,y,part,PALE)
                    text=text[len(part):]
                    y+=1
                y+=1
            btn(bottom,' ','继续 (空格)',True)
            self.put(x,bottom+4,'进入迷宫后，按 F1 查看第一人称操作。',AQUA,PAPER,width)

    def choices(self,rows,styles,kind,x,top,width,height):
        label_text=(lambda s:s) if self.english else label
        step=2 if height>=41 else 1
        choice=hover=''
        actions=[]
        for j,line in enumerate(rows):
            for m in re.finditer(r'(?:^|(?<= ))(Space|Bksp|Tab|[a-zA-Z+*!#%?]) - (.+?)(?=  |$)',line):
                key,name=m.groups()
                if len(key)>1 or not key.isalpha():
                    real={'Space':' ','Bksp':'\x7f','Tab':'\t'}.get(key,key)
                    actions.append((real,{'Space':'空格','Bksp':'退格'}.get(key,key)+' '+label_text(name)))
                    continue
                y=top+6+(j-2)*step
                col=0 if m.start()<18 else 1 if m.start()<47 else 2
                pos=m.start()
                if kind=='gear':
                    apt=re.search(r'\((.+?) apt\)',line)
                    if apt:pos=apt.start()
                    text=f'{key}   {label_text(name)}'+('      资质 '+apt[1] if apt else '')
                    bx,bw=x,width
                else:
                    bx,bw=x+col*(width//3),width//3-1
                    text=key+'  '+label_text(name)
                fg,bg=styles[j][pos][:2]
                selected=bg!='default'
                if selected:choice=name
                if self.button(bx,y,bw,key,text,selected,fg=='brightblack',step==2):hover=name
        if kind!='gear':
            for j in range(2,14):
                for m in re.finditer(r'(?<!\S)(Simple|Intermediate|Advanced|Warrior-mage|Warrior|Zealot|Mage|Metamorph|Adventurer)(?=  |$)',rows[j]):
                    if styles[j][m.start()][0]!='brightblue':continue
                    col=0 if m.start()<18 else 1 if m.start()<47 else 2
                    self.put(x+col*(width//3),top+6+(j-2)*step,'  '+label_text(m[1]),GOLD)
        y=top+height-9
        note=({} if self.english else INFO).get(hover or choice,'浅色为推荐搭配，暗色也可按原版规则选择。' if kind!='gear' else '资质影响对应技能的成长速度，数值越高，学习越快。')
        self.put(x,y,localize.clip(note,width),AQUA)
        for i,(key,text) in enumerate(actions[:9]):
            if key=='\t':
                self.button(x+width//3,y+4,width-width//3-1,key,'Tab  沿用上次组合  '+text[4:])
            else:self.button(x+(i%3)*(width//3),y+2+i//3,width//3-1,key,text)

    def flush(self):
        out=['\033[0m\033[?25l\033[2J'] if self.old is None else []
        for y,line in enumerate(self.cells):
            prev=self.old[y] if self.old else None
            if prev==line:continue
            style=None;last=-2
            for x,(ch,fg,bg) in enumerate(line):
                if not ch or (prev and prev[x]==line[x]):continue
                if x!=last+1:out.append(f'\033[{y+1};{x+1}H')
                if style!=(fg,bg):out.append(color(fg,bg));style=(fg,bg)
                out.append(ch)
                last=x+wcwidth(ch)-1
        self.old=self.cells
        return ''.join(out)
