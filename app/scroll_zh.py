"""DCSS 0.35 scroll messages. Read names from the same catalogue as the inventory."""
import re
import entities

NAMES={n:entities.label(n) for n in entities.items if n.startswith('scroll of ')}
KINDS='|'.join(re.escape(n.removeprefix('scroll of ')) for n in NAMES)
LABEL=re.compile(r"\b([Ss]crolls? labelled )([A-Z]+(?: [A-Z]+)*)(?![A-Za-z])")
NAME=r'scroll (?:of (?:'+KINDS+r')|labelled [\ue000-\uf8ff])'
READ=re.compile(r'\bAs you (read|thunderously recite) the ('+NAME+r'), it (crumbles to dust|dissolves into smoke)\.',re.I)
REVEAL=re.compile(r'\b(It was|It is|This is) (?:a|an) (scroll of (?:'+KINDS+r'))([.!])',re.I)
COUNT=re.compile(r'\b(\d+) scrolls? of ('+KINDS+r')\b',re.I)
UNKNOWN=re.compile(r'(?<![A-Za-z0-9])(?:(\d+) |(?:a|the) )?scrolls? labelled ([\ue000-\uf8ff])',re.I)

TEXT=dict(line.split('|',1) for line in """You assume a fearsome visage.|你的面容变得狰狞可怖。
You hear a loud clanging noise!|你听见一声刺耳的金属撞击声！
You hear the flapping of tiny wings.|你听见细小的翅膀扑扇的声音。
Somewhere, a butterfly flaps its wings.|不知何处，一只蝴蝶扇动了翅膀。
Wisps of shadow whirl around you...|缕缕暗影在你身边盘旋……
The shadows disperse without effect.|暗影散去，什么也没发生。
You hear a cheerful croaking...|你听见欢快的蛙鸣……
You hear a very distant croak, but nothing seems to happen.|远处传来一声蛙鸣，但似乎什么也没发生。
The creatures around you are filled with an inner flame!|你周围的生物体内燃起了烈焰！
The air around you briefly surges with heat, but it dissipates.|一股热浪在你身边涌起，转瞬即逝。
The air fills with toxic fumes!|空气中弥漫着毒雾！
There's no open space to fill with poison.|周围没有能让毒雾扩散的空地。
A profound silence engulfs you.|一片死寂笼罩了你。
You feel your silence will last longer.|你感觉寂静还会持续更久。
Your hearing returns.|你恢复了听觉。
A wave of despondency washes over your surroundings.|一阵沮丧的情绪笼罩了周围。
Your willpower is stripped away!|你的意志力被削弱了！
You feel your willpower return.|你感觉意志力恢复了。
You feel forgetful for a moment.|有那么一瞬间，你感觉记忆有些模糊。
You have no spells to forget.|你没有可以遗忘的法术。
This spell is not in your library!|你的法术库里没有这个法术！
A flurry of pebbles and grit begins flying from you!|碎石和沙砾开始从你身边飞射而出！
A final flurry of detritus flies from you.|最后一阵碎屑从你身边飞出。
You are rapidly tossing pebbles at your foes.|你正不断向敌人投掷石子。
tiny gold coin|小金币
orange crystal pebble|橙色水晶石子
fossilised glass eye|石化的玻璃眼珠
glittering crystal|闪亮的水晶
You feel a surge of unholy energy.|你感到一股邪恶的能量涌过全身。
Your body is wracked with pain!|剧痛席卷了你的全身！
Something is bathed in an unholy light!|有什么东西沐浴在邪光中！
partially shields you from torment!|为你抵挡了部分折磨！
shields you from torment!|保护你免受折磨！
convulses!|痛苦地抽搐起来！
You feel aware of your surroundings.|周围的地形浮现在你的脑海中。
You feel momentarily disoriented.|你一时失去了方向感。
This place cannot be mapped!|这里的地形无法绘制成地图！
You blink.|你闪现到了另一处。
You can't blink into that!|无法闪现到那个位置！
There's something in the way.|有东西挡住了去路。
You can't see that place.|你看不到那个位置。
Press: ? - help, Dir - move target|按 ? 查看帮助，用方向键移动目标
Dir - move target|方向键移动目标
Your body shudders with the violent release of wild energies!|狂暴的能量骤然释放，你全身剧烈颤抖！
stops retreating.|停止了后退。
looks frightened!|显得十分惊恐！
Blink to where?|要闪现到哪里？
Are you sure you want to cancel this blink?|确定取消这次闪现吗？
You can't repeat controlled blinks.|无法重复执行定向闪现。
You feel a strange sense of stasis.|你感觉自己仿佛被定在了原地。
Your stasis prevents you from teleporting.|静滞效果阻止了你传送。
Long-range teleportation is disallowed in Dungeon Sprint.|地牢冲刺模式禁止远距离传送。
A magic seal in the Gauntlet prevents long-range teleports.|试炼场的魔法封印阻止了远距离传送。
You feel strangely stable.|你感到周围的空间重新稳定下来。
You feel strangely unstable.|你感到周围的空间开始变得不稳定。
You feel space start to destabilise around you!|你感觉周围的空间开始动荡！
You feel a distressing malevolence running through your instability!|你感到一股令人不安的恶意渗入了动荡的空间！
You feel the Orb interfering with your translocation!|你感到宝珠正在干扰你的空间移动！
You feel the Orb delaying your translocation!|你感到宝珠正在延缓你的传送！
You feel the power of the Abyss delaying your translocation!|你感到深渊的力量正在延缓你的传送！
You feel the power of the Abyss delaying your translocation and deflecting it away from its rune!|深渊的力量延缓了传送，还让你的落点偏离了深渊符文！
Your surroundings flicker for a moment.|周围的景象闪烁了一下。
Your surroundings seem slightly different.|周围的景象似乎略有变化。
Your surroundings suddenly seem different.|周围的景象突然变了。
Oops! There was something there already!|糟了！那个位置已经被占据了！
That would be overly suicidal.|那样做无异于自杀。
That would be pointless.|那样做毫无意义。
There's nothing there!|那里什么也没有！
You can read scrolls again.|你又能阅读卷轴了。
You cannot see clearly; the smoke and ash is too thick!|烟尘太浓，你看不清卷轴！
You are too berserk!|你正处于狂暴状态，无法这样做！
You refuse to depend on such disposable conveniences.|你拒绝依赖这种用过即弃的便利物品。
You don't have control over your spell memory.|你无法主动控制自己的法术记忆。
There's no point in enhancing weapons you can't use!|你无法使用武器，强化也没有意义！
There's no point in enchanting armour you can't use!|你无法穿戴护甲，强化也没有意义！
There is nothing left to identify.|已经没有需要鉴定的物品了。
You have no need of identification.|你不需要鉴定物品。
You cannot coerce anything to answer your summons.|你无法强迫任何生物回应召唤。
The air is too still for clouds to form.|空气过于沉寂，无法形成云雾。
You cannot read scrolls while unable to breathe!|你无法呼吸，不能诵读卷轴！
You cannot read scrolls while silenced!|你正处于沉默状态，无法诵读卷轴！
You don't currently have any unidentified items.|你现在没有未鉴定的物品。
You aren't carrying any armour which can be enchanted further.|你没带可以继续强化的护甲。
You aren't carrying any weapons that can be branded.|你没带可以赋性的武器。
You aren't carrying any weapons that can be enchanted.|你没带可以强化的武器。
You can't even see any enemies this would affect.|视野内没有会受到影响的敌人。
You have identified the last scroll.|你已经鉴定了所有种类的卷轴。
You have identified the last potion.|你已经鉴定了所有种类的药水。
The energy of discovery flows from your fingertips!|探索未知的力量从你的指尖涌出！
Anything you acquired here would fall and be lost!|在这里获取的物品都会坠落并丢失！
Choose an item to acquire.|选择要获取的物品。
select item for acquirement|选择要获取的物品
examine items|查看物品
examine item|查看物品
Read which scroll?|要阅读哪张卷轴？
Read which item?|要阅读哪件物品？
Identify which item?|要鉴定哪件物品？
Brand which weapon?|要给哪件武器赋性？
Enchant which weapon?|要强化哪件武器？
Enchant which item?|要强化哪件物品？
Really abort (and waste the scroll)?|确定要中止吗？这张卷轴会被浪费。
This item has been removed, sorry!|此物品已从游戏中移除。
Read a buggy scroll, please report this.|这张卷轴出现异常，请报告此问题。
glows red for a moment.|短暂地泛起了红光。
glows red for a while.|泛起红光，持续了一阵。
glows green for a moment.|短暂地泛起了绿光。
glows green for a while.|泛起绿光，持续了一阵。
glow green for a moment.|短暂地泛起了绿光。
glow green for a while.|泛起绿光，持续了一阵。
becomes incredibly heavy!|变得无比沉重！
projects an invisible shield of force!|投射出一面无形的力场盾！
is engulfed in flames!|被烈焰包裹！
is covered with a thin layer of ice!|覆上了一层薄冰！
craves living souls!|渴求着生者的灵魂！
thirsts for the lives of mortals!|渴望吞噬凡人的生命！
drips with poison.|滴下毒液。
crackles with electricity.|闪烁着噼啪作响的电弧。
erupts in a glittering mayhem of colour.|迸发出纷乱绚丽的光彩。
oozes corrosive slime.|渗出腐蚀性的黏液。
acquires a faint afterimage.|浮现出淡淡的残影。
quivers with indignation.|因愤慨而颤动。
thrums with vital power.|涌动着旺盛的生命力。
erupts in a tangle of vines.|冒出一团交缠的藤蔓。
becomes viciously sharp.|变得锋利无比。
begins to exert an overwhelming pressure.|开始散发出强烈的压迫感。
glints wickedly in the shadows.|在阴影中闪着邪异的光。
is unaffected.|未受影响。
are unaffected.|未受影响。
barely resists.|勉强抵抗住了。
struggles to resist.|奋力抵抗。
resists with significant effort.|费了很大力气才抵抗住。
resists with some effort.|费了些力气才抵抗住。
easily resists.|轻松抵抗住了。
resists with almost no effort.|几乎毫不费力地抵抗住了。
completely resists.|完全抵抗住了。
partially resists.|抵挡了部分效果。
resists.|抵抗住了。
is filled with an inner flame.|体内燃起了烈焰。
is filled with an intense inner flame!|体内燃起了猛烈的火焰！
infinite will|意志免疫
not susceptible|不受影响
susceptible|会受影响""".splitlines())
TEXT['acquire|examine items']='获取|查看物品'
TEXT['examine|acquire items']='查看|获取物品'
# Resolve complete messages first: a generic "You aren't carrying any ..."
# translation would otherwise consume the reason why the scroll cannot be used.
PHRASE=re.compile(r'(?<![A-Za-z])(?:'+'|'.join(map(re.escape,sorted(TEXT,key=len,reverse=True)))+r')(?![A-Za-z])')

def prepare(s):
    labels=[]
    def hide(m):
        labels.append(m[2])
        return m[1]+chr(0xe000+len(labels)-1)
    def read(m):
        name=m[2]
        item=NAMES.get(name.lower()) or '标有「'+name[-1]+'」的卷轴'
        verb='你大声诵读了' if m[1].lower()!='read' else '你读完了'
        return verb+item+('，纸页随即化作烟雾。' if m[3].lower().startswith('dissolves') else '，纸页随即化为尘埃。')
    if 'scroll' in s.lower():
        s=LABEL.sub(hide,s)
        s=READ.sub(read,s)
        s=REVEAL.sub(lambda m:('原来是' if m[1].lower()=='it was' else '这是')+
                     NAMES[m[2].lower()]+('！' if m[3]=='!' else '。'),s)
        s=COUNT.sub(lambda m:m[1]+'张'+NAMES['scroll of '+m[2].lower()],s)
        s=re.sub(r"Really read (?:the |a )?("+NAME+r")\?",r'确定阅读\1吗？',s)
        s=UNKNOWN.sub(lambda m:(m[1]+'张' if m[1] else '')+'标有「'+m[2]+'」的卷轴',s)
    s=PHRASE.sub(lambda m:TEXT[m[0]],s)
    s=re.sub(r'\bYour (?:pair of )?(?=[+-]\d)', '你的',s)
    s=re.sub(r'You sensed (\d+) altars? and (\d+) shops?/portals?\.',r'你感知到\1座神坛和\2处商店或传送门。',s)
    s=re.sub(r'You sensed (\d+) altars?\.',r'你感知到\1座神坛。',s)
    s=re.sub(r'You sensed (\d+) shops?/portals?\.',r'你感知到\1处商店或传送门。',s)
    def blocked(m):
        reason=m[2].replace('locked down by a dimension anchor','被次元锚锁定').replace('held in place by your roots','被树根固定在原地')
        reason=re.sub(r'wearing (\w+) (?:items|artefacts) preventing teleportation',
                      lambda t:'穿戴了'+dict(two='两',three='三',four='四',five='五',six='六').get(t[1],'多')+'件阻止传送的装备',reason)
        reason=reason.replace('wielding ','手持').replace('wearing ','穿戴着').replace(', and ','、').replace(' and ','、').replace(', ','、')
        return '你'+reason+'，无法'+('闪现' if m[1]=='blink' else '传送')+'。'
    s=re.sub(r'You cannot (blink|teleport) because you are ([^.!?]+)\.',blocked,s)
    s=re.sub(r"You can't blink onto (.+?)!",r'无法闪现到\1所在的位置！',s)
    s=re.sub(r"\bseems to regain (?:its|his|her|their) courage\.",'似乎恢复了勇气。',s)
    s=re.sub(r"(?:'s|(?<=s)') willpower is stripped away!",'的意志力被削弱了！',s)
    s=re.sub(r'\bforbids the use of this item\.', '禁止使用这件物品。',s)
    s=re.sub(r'You cannot blink (away from|closer to) (.+?)!',
             lambda m:'你无法通过闪现'+('远离' if m[1]=='away from' else '靠近')+m[2]+'！',s)
    s=re.sub(r'\bAcquire (.+?)\? \(([yY])/N\)',r'要获取\1吗？（\2/N）',s)
    s=re.sub(r'\(you have (\d+) gold\)',r'（现有\1枚金币）',s)
    return s,labels

def continues(prev,line):
    """Recognise a sentence wrapped by the native message pane."""
    if not prev or not line or prev.endswith(('.','!','?','。','！','？')):return False
    tail=re.split(r'[.!?] +',prev)[-1]
    if re.match(r'(?:As you (?:read|thunderously)|(?:It was|It is|This is) a scroll\b|You sensed |You cannot (?:blink|teleport) because)',tail):
        return True
    joined=tail+' '+line
    if re.match(r'(?:As you (?:read|thunderously)|(?:It was|It is|This is) a scroll\b|Really read |You sensed )',joined):return True
    if tail.startswith('The ') or tail=='The':
        if re.search(r'\b(?:looks frightened!|shouts!|convulses!|(?:is|are) unaffected\.|resists\b|willpower is stripped away!)',joined):return True
    return any(k in joined and k not in line and k not in tail for k in TEXT)
