"""Sentence-level translations and a player-only log, independent of Crawl's debug scrollback."""
import re
import portal_zh
from pathlib import Path

# 0.35 welcome_spam includes a random adjective in several sentences.
_INTROS="""前人都失败了。你能找到佐特宝珠吗？
地牢深处藏着一件传奇神器——佐特宝珠。
你能从深处带回佐特宝珠吗？
据说佐特宝珠就在这座地牢深处。
你注定会找到佐特宝珠，还是会为它丧命？
寻找佐特宝珠的前人都失败了。你能改变结局吗？
传闻佐特宝珠就在这里，不过传闻多得很。
佐特宝珠静卧在地下深处，仿佛在等你找到它。
据说下方的佐特宝珠足以让神明复生……
人人都想得到佐特宝珠。你能将它据为己有吗？
一位笑容狡黠的大臣说，佐特宝珠就在这座地牢里。
没拿到深处的佐特宝珠就返回，你的冒险便告失败！
到佐特宝珠还有很长的路要走，但这应该难不倒你。
他们告诫你千万别来寻找佐特宝珠。你还是来了。
“嗯……如果我是佐特宝珠，我就藏在这里。”
藏有佐特宝珠的地牢……一定就是这里。
进来，拿走佐特宝珠，再出去。轻而易举。
一个坏脾气的酒保说，这是世上最深的洞穴，佐特宝珠就在洞底。
破地图把你带到了这里。佐特宝珠在哪儿？一定还在更深处……
里面比想象中大得多。希望佐特宝珠别太难找。
你终究来到了这里，追寻佐特宝珠。
出口就在这里，随时可以回头。但空手离开便是失败。
跨过门槛，外界的声音渐渐消失。佐特宝珠一定就在这里。
传说中藏有佐特宝珠的地牢。来看看传言是真是假……
走进地牢的人都会改变。但你必须拿到深处的佐特宝珠……
看来佐特宝珠还在更深处。唉，接下来全是下坡路。
听说地牢里铺满黄金！其中最珍贵的宝物正是佐特宝珠！
你能超越前人，深入地牢找到佐特宝珠吗？
你就是那个能下到深处找到佐特宝珠的人吗？
你能下到深处找到佐特宝珠，还是会死在途中？
佐特宝珠吸引你走向深不见底的地下……
佐特宝珠就在下方，等着你去发现。
没找到佐特宝珠就继续下行，你的冒险便告失败！
小心！今晚是万圣夜。
这里的怪物不爱玩「不给糖就捣蛋」。要是它们不肯交出佐特宝珠，你就得自己去拿。
一道可怕的咒令迫使你追寻佐特宝珠。偏偏在这样的夜晚中了诅咒！
你下到地牢寻找宝珠，周围鬼影重重。这里闹鬼！
女巫尖声大笑，你突然来到了地牢。找不到佐特宝珠，你就会变成一只小动物！
想找到佐特宝珠，你这身装扮可远远不够。
希望这里有佐特宝珠，反正这里肯定没有糖果。
无数冒险者来此寻找佐特宝珠，地牢里总有地方再容下一个……
你听见佐特宝珠在呼唤你……你惊恐地发现，声音来自地牢里面！""".splitlines()
def intros():
    path=Path(__file__).resolve().parents[1]/'stone_soup-console-0.35/dat/database/miscname.txt'
    blocks=path.read_text('utf8').split('%%%%')
    src=[s for block in blocks if block.strip().startswith('welcome_spam') for s in block.strip().splitlines()[1:] if s.strip()]
    # Crawl may scroll the beginning of the welcome message out of its pane.
    for source,translation in zip(src,_INTROS):
        for offset in range(1,len(source)-5):
            if source[offset-1]==' ':
                tail=source[offset:]
                if TAILS.setdefault(tail,translation)!=translation:TAILS[tail]=None
    return [(re.compile(re.sub(r'@_\w+_@',lambda _:r"[\w -]+",re.escape(s.removeprefix('@welcome_spam@ ')))),z)
            for s,z in zip(src,_INTROS)]
TAILS={}
OPENING=intros()
TERMS={
'You are more poisoned.':'你的中毒加深了。','You are even more poisoned.':'你的中毒进一步加深了。',
'You are now a bat':'你现在是蝙蝠形态','You feel sleepy.':'你感到困倦。','You resist.':'你抵抗住了。',
'You are no longer asleep.':'你醒来了。','You are no longer paralysed.':'你不再麻痹了。',
'You feel less confused.':'你的意识清醒了一些。','You are no longer confused.':'你不再混乱了。',
'You feel your flesh start to rot away!':'你感到身体开始腐烂！',
'go into a battle-frenzy':'陷入战斗狂热','goes into a battle-frenzy':'陷入战斗狂热',
'lets out a battle cry':'发出战吼','lets out a battlecry':'发出战吼',
'releases spores at you':'向你喷出孢子','releases spores on you':'朝你喷出孢子',
'violently releases its spores':'猛烈喷出孢子','is engulfed in spores':'被孢子笼罩',
'You are dazed by the spores!':'孢子让你头晕目眩！','is dazed by the spores':'被孢子弄得头晕目眩',
'You fall asleep':'你睡着了','You wake up':'你醒来了','You are sleeping.':'你正在沉睡。',
'You feel less drowsy.':'你的困意减轻了。','You feel drowsy.':'你昏昏欲睡。',
'You no longer feel able to rampage towards enemies.':'你无法再向敌人冲锋了。',
'You feel ready to rampage towards enemies.':'你现在可以向敌人冲锋了。',
'You feel ready to stride towards your foes.':'你现在可以大步冲向敌人了。',
'Your transformation is almost over.':'你的变形即将结束。',
'You begin untransforming.':'你开始恢复原形。','You continue untransforming.':'你继续恢复原形。',
'You continue transforming.':'你继续变形。','You stop transforming.':'你停止了变形。',
'You return to your normal form.':'你恢复了原形。','You are a bat.':'你现在是蝙蝠形态。',
'You turn into a bat':'你变成了蝙蝠','You turn into a pig':'你变成了猪','You turn into a tree':'你变成了树',
'Your third eye opens!':'你的第三只眼睁开了！','Your third eye closes!':'你的第三只眼闭上了！',
'You can see so much more now':'现在你能看得更远了','You feel strangely unstable.':'你感到身体变得不稳定。',
'The last of your unstable energy dissipates and you return to your previous form.':'残余的不稳定能量消散了，你恢复了先前的形态。',
'(melded)':'（已融入身体）','melded':'已融入身体','Teeth':'牙齿','Bat Fly':'蝙蝠形态 飞行',
'polearm':'长柄武器','launcher':'远程武器','strong':'强力','Fly':'飞行',
'Done.':'完成。','and begin studying.':'，开始研习。',
'put on':'戴上','Put on or remove which piece of jewellery?':'要戴上或取下哪件首饰？',
"You're too confused to move!":'你太混乱了，无法移动！',"You can access your shopping list by pressing '$'.":'按 $ 查看购物清单。',
'page down':'下一页','page up':'上一页','unrecognised':'未识别','recognised':'已识别',
'unknown amulets':'未鉴定项链','unknown magical staves':'未鉴定法杖','unknown wands':'未鉴定魔杖','unknown potions':'未鉴定药水','unknown scrolls':'未鉴定卷轴',
'Build terrain':'建造地形','Hit:':'近战：','Aim:':'目标：','Aiming:':'瞄准：','Choose an action':'选择动作',
'You are now empty-handed.':'你现在空着双手。','Your shopping list is now empty.':'购物清单已清空。',
'unknown rings':'未鉴定戒指','boxes of beasts':'百兽匣','phials of floods':'洪水瓶','sacks of spiders':'蜘蛛袋',
'tins of tremorstones':'震石罐','condenser vanes':'凝云器','phantom mirrors':'幻影镜','lightning rods':'闪电棒',
'uncommon':'不常见','very common':'很常见','common':'常见','rare':'稀有','very rare':'很稀有',
'take off':'脱下','(nothing)':'（空）','(Thrw)':'（投掷）','(Fight)':'（战斗）',
'Fire/throw/use which item?':'要射击、投掷或使用哪件物品？','A bit loud':'稍响',
'You furiously retaliate!':'你奋起反击！','Your headbutt':'你的头槌','You recover from your berserk rage.':'你的狂暴状态结束了。',
'You shout for attention!':'你大喊一声，吸引周围的注意！','What are your orders?':'要下达什么命令？',
'Shout!':'大喊！','Anything else - Cancel.':'其他键取消。','Your orders':'你的命令',
'As you open the gate, it creaks loudly!':'你推开大门，门轴发出刺耳的吱嘎声！',
'Key pressed, stopping explore.':'已按键，中止自动探索。',"There's nothing to open nearby.":'附近没有可以打开的门。',
"There's nothing to close nearby.":'附近没有可以关上的门。','leaves your sight':'离开了你的视野',
"You aren't wearing any rings, amulets, or talismans.":'你没有佩戴戒指、项链或变形护符。',
'throbs as it attunes itself to your uninjured body.':'轻轻搏动，与你完好无伤的身体产生共鸣。',
'You open the lid...':'你打开了盖子……','The box is emptied!':'匣子空了！','and begin reading...':'，开始阅读……',
'LOW HITPOINT WARNING':'生命垂危','constricts you':'缠紧了你','constricting you':'正在缠绕你','looks weaker':'看起来虚弱了',
'You shoot':'你射出','You fire':'你发射','You sling':'你投出','You launch':'你发射','is nearby!':'就在附近！',
'No quiver actions available for cycling.':'没有可切换的备投动作。','No other quiver actions available for cycling.':'没有其他备投动作。',
'You have no spells.':'你还没有法术。','Alright, then stay!':'好吧，你留了下来。',
'Select layers to display:':'选择显示图层','Press \'a\' to toggle all layers. Press any other key to exit.':'按 a 切换全部图层，其他键退出。',
'(m)onsters|(p)layer|(i)tems|(c)louds|monster (w)eapons|monster (h)ealth':'[m] 怪物 [p] 玩家 [i] 物品 [c] 云雾 [w] 怪物武器 [h] 怪物生命',
'Adjust (g)ear, (s)pells, (a)bilities, (p)otions, sc(r)olls or e(v)ocables?':'改键  [g] 装备 [s] 法术 [a] 能力 [p] 药水 [r] 卷轴 [v] 唤起物',
'quaff':'饮用','evoke':'唤起','Very loud':'很响','Quiver which action?':'选择备投动作','to cycle':'切换','focus mode: off|on':'专注模式：关｜开','all abilities':'全部能力',
'Abil:':'能力：','wielding':'持有','Features':'地形与设施','remembered':'上次所见',
'Your attack delay is about':'攻击耗时约','Your damage rating with your':'伤害评级 ·','is about':'约为',
'travel|examine|delete items':'前往｜查看｜删除','choose item':'选择商品','and a voucher':'及一张购物券',
'No actions available for cycling.':'没有可切换的动作。','You are here.':'你在这里。','(<)go up.':'[<] 上行',
}
def prepare(s):
    if ' Press ? for ' in s:
        tail,sep,rest=s.partition(' Press ? for ')
        if translated:=TAILS.get(tail.strip()):s=translated+sep+rest
    s=portal_zh.translate(s)
    s=re.sub(r'\b(throws|hurls|flings) (?:an? |the )?([^.!?\n]+?) at you(?=[.!])',
             lambda m:'向你扔来'+('不明物体' if m[2]=='something' else m[2]),s)
    s=re.sub(r'\b(You are|is|are) engulfed in (?:a cloud of )?(soporific spores|dizzying spores|poison gas|noxious fumes|flames|freezing vapour|steam|negative energy)',
             lambda m:('你' if m[1]=='You are' else '')+'被'+{'soporific spores':'催眠孢子云','dizzying spores':'眩晕孢子云','poison gas':'毒气','noxious fumes':'毒雾','flames':'火焰','freezing vapour':'冰雾','steam':'蒸汽','negative energy':'负能量'}[m[2]]+'笼罩',s)
    s=re.sub(r'\bYour ([^.!?\n]+?) (un)?melds? (?:into|from) your body[.!]',
             lambda m:'你的'+m[1]+('从身体中分离，恢复装备效果。' if m[2] else '融入了身体。'),s)
    s=s.replace('You can see so much more now....','现在你能看得更远了……')
    s=re.sub(r"Thank you for shopping at (.+?)'s [^!]+!",r'感谢惠顾 \1 的店铺！',s)
    s=re.sub(r'\b(?:a |the )?manual of ([A-Za-z &]+?)(?= and begin|[.,!()]|$)',r'\1技能手册',s,flags=re.I)
    s=re.sub(r'Enter new gold value \(current = (\d+), Enter for (\d+)\):',r'输入金币数量（当前 \1，回车设为 \2）。',s,flags=re.I)
    s=re.sub(r'\b(completely|barely|closely) misses( you)?',lambda m:('完全没有击中' if m[1]=='completely' else '差点击中')+('你' if m[2] else ''),s)
    s=s.replace('The slug dart','飞镖')
    s=re.sub(r'What monsters? to dismiss .*?leave items?\)\?', '选择要移除的怪物（回车全部）。',s)
    s=re.sub(r'Dismissed (\d+) monsters?\.',r'已移除 \1 只怪物。',s)
    if 'Orb of Zot' in s or 'search of the Orb' in s or 'Halloween tonight' in s:
        for rx,z in OPENING:s=rx.sub(z,s)
    s=re.sub(r'No (other )?[^.]{0,28}actions? available for cycling\.(?: Use \[Q\] to choose from all actions\.)?',lambda m:'没有其他备投动作。' if m[1] else '没有可切换的备投动作。',s)
    s=re.sub(r'Use \[Q\] (?:to )?(?:choose|select) from all actions\.', '瞄准中按 Q 选择动作。',s)
    s=re.sub(r'\b(The (?:arrow|bolt|stone|dart|javelin|boomerang|missile)|Your (?:arrow|bolt)) (hits|misses) (?:the |a |an )?',lambda m:m[1]+('击中了' if m[2]=='hits' else '没有击中'),s)
    s=re.sub(r'\blaunches (.+?) at you\.',r'向你发射了\1。',s)
    s=re.sub(r"You block (.+?)'s attack\.",r'你挡住了\1的攻击。',s)
    s=re.sub(r'Your attack delay is (?:about )?([\d.]+) \(and is slowed by your (.+?)\)\.',r'攻击耗时 \1（受\2拖慢）。',s)
    s=re.sub(r'Your damage rating with your (.+?) is (?:about )?([\d.]+) \(Base (.+?)\)\.',r'\1伤害评级 \2（基础 \3）。',s)
    if '伤害评级' in s:
        for k,v in [('Dex','敏捷'),('Str','力量'),('Thrw','投掷'),('Skill','技能'),('Fight','战斗'),('Ench','附魔'),('Slay','杀伤'),('Hvy','沉重')]:
            s=s.replace('('+k+')','（'+v+'）')
        s=s.replace(' x ',' × ')
    s=re.sub(r'You have (\d+) tentacles? available for constriction\.',r'可缠绕触手 \1 条。',s)
    s=re.sub(r'Your movement speed is (.*?) \((\d+)\)\.',r'移动耗时 \2。',s)
    s=re.sub(r'Your attack delay is (?:about )?([\d.]+?)\.(?= |$)',r'攻击耗时 \1。',s)
    s=re.sub(r'Your damage rating with your (.+?) is (?:about )?([\d.]+?)\.(?= |$)',r'\1伤害评级 \2。',s)
    def beast(m):
        traits={'fire':'火焰','ox':'蛮牛','bat':'蝙蝠','shock':'雷电','sting':'毒刺','weird':'诡异'}
        name=re.sub('|'.join(traits),lambda a:traits[a[0]],m[2])
        return '一头'+ages.get(m[1],'')+name+'异兽跃了出来！'
    ages={'larval ':'幼生','juvenile ':'幼年','mature ':'成年','elder ':'老年','primal ':'原始'}
    s=re.sub(r'\.\.\.and (?:a|an) ('+'|'.join(ages)+r')?([\w -]+?) beast leaps out!',beast,s)
    s=re.sub(r'chance to affect: (\d+%)',r'生效概率 \1',s)
    if 'Found ' in s:
        s=re.sub(r'Found (.+?)(?=\.|$)',lambda m:'发现了'+m[1].replace(' and ','、'),s)
        for i,n in enumerate('one two three four five six seven eight nine ten'.split(),1):
            s=s.replace(n+' items',str(i)+' 件物品')
    return s

INTERNAL=re.compile(r'ZOBJ|ZVIEW|ZVIT|ZFAIL|MAP\d\d[A-Za-z0-9!]|DEF.\||\|END|^>|\[Hit ESC to exit interpreter|^(?:end|local |function |crawl\.|a,b=|or 0\))|^[A-Za-z0-9+/|]{18,}$|^\|+$')
def clean(lines):
    result=[]
    wrapped=False
    for line in lines:
        s=line.strip(' _;')
        if not s or INTERNAL.search(s):continue
        if wrapped and ')' in s:
            wrapped=False
            continue
        wrapped=s.startswith('Aim: ') and s.count('(')>s.count(')')
        if wrapped:
            continue
        if s.startswith(('Casting: ','Aiming: ','Aim: ','Press: ? - help','Confirm with . or Enter','Cast which spell?', 'Fire: ','Hit: ','Throw: ','Shift-Dir -','Blink to where?')):continue
        result.append(s)
    return result
