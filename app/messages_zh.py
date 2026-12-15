"""Translate complete events ahead of the general item/terrain glossary."""
import re
import event_zh,monster_events

PHRASES={
 'You open the large door.':'你打开了大门。',
 'You close the large door.':'你关上了大门。',
 'You close the door.':'你关上了门。',
 'opens the large door.':'打开了大门。',
 'closes the large door.':'关上了大门。',
 'opens the door.':'打开了门。',
 'closes the door.':'关上了门。',
 'unfolds its giant frill.':'张开了巨大的颈褶。',
 'Your off-hand punch':'你的副手拳击',
 'Your kick':'你的踢击',
 'No target in view!':'当前没有可自动攻击的目标！',
 "You can't see any susceptible monsters within range! (Use Z to cast anyway.)":'无有效目标。再按 Z 选法术可强制施法。',
 '(Use Z to cast anyway.)':'（再按 Z 可强制施法）',
 'Something appears at your feet!':'有物品出现在脚下，按逗号拾取。',
 'A malevolent force fills the Dungeon...':'一股邪恶的力量笼罩了地牢……',
 'The shaft crumbles and collapses.':'竖井坍塌了。',
 'You slide downwards.':'你沿着逃生口滑到了下一层。',
 'The hatch slams shut behind you.':'身后的逃生口猛地关上了。',
 'You disentangle yourself.':'你挣脱了束缚。',
 'You are caught in a web!':'你被蛛网困住了！按移动键挣脱。',
 'You are held in a web!':'你被蛛网困住了！按移动键挣脱。',
 'You are stuck in a web!':'你被蛛网困住了！按移动键挣脱。',
 'expels a string of sticky webbing.':'喷出一束黏稠的蛛丝。',
 'The stream of webbing':'那束蛛丝',
 'No reachable target in view!':'视野内没有可触及的目标！',
 'No monsters, items or features are visible.':'视野内没有怪物、物品或可查看的地形。',
 'There are monsters nearby!':'附近有怪物！',
 'There are monsters nearby.':'附近有怪物。',
 'is probably nearby!':'可能还在附近！',
 '(Press Ctrl+T to temporarily disregard this.)':'（按 Ctrl+T 暂时忽略此提示）',
 'Thought so.':'果然如此。',
 'Done waiting.':'等待结束。',
 'Your demonic ancestry asserts itself...':'你的恶魔血统觉醒了……',
 'Your hands begin to faintly glow with unholy energy.':'你的双手开始发出微弱的邪光。',
 'Your soul wisp':'你的灵魂微光',
 'disappears in a puff of smoke.':'化作一缕烟消散了。',
 'Your touch':'你的触碰攻击',
 'Your headbutt':'你的头槌',
 'You headbutt':'你用头槌撞击',
 'freezes you.':'冻伤了你。',
 'You are frozen.':'你被冻住了。',
 'poisons you!':'使你中毒了！',
 'grabs you.':'缠住了你。',
 'twitches its whiskers.':'的胡须抖了抖。',
 'begins to die.':'开始枯萎。',
 'crumbles away.':'碎裂消散了。',
 'As you open the door, it creaks loudly!':'你打开门时，门发出刺耳的吱呀声！',
 'A nearby plant withers and dies.':'附近一株植物枯萎了。',
 'zaps a wand.':'挥动了魔杖。',
 'The puff of flame':'那团火焰',
 'The puff of frost':'那团寒气',
 'screams, "Me am play god!"':'尖叫道：“我要当神！”',
 'screams, "Time for next experiment!"':'尖叫道：“该做下一个实验了！”',
 '... with a puff of flame':'……死于一团火焰',
 '... in the Dungeon':'……地点：地牢',
 'Killed from afar by ':'遭远程攻击身亡，凶手是',
 '(custom seed)':'（自定义种子）',
 '(not visited)':'（未到过）',
 '(current attack)':'（当前攻击方式）',
 'unfitting armour':'难以穿戴护甲',
 'no offhand':'副手空置',
 'The floor.':'普通地面。',
 'You are caught in the web.':'你被蛛网困住了！按移动键挣脱。',
 'You are held in a web.':'你被蛛网困住了！按移动键挣脱。',
 'What type of scroll?':'要生成哪种卷轴？',
 'What type of potion?':'要生成哪种药水？',
 'the conjuration staff':'咒法法杖',
 'of the Baking Terrapin':'「烘焙之龟」',
 'of Recklessness':'「鲁莽」',
 'An encrusted steel ring':'一枚镶饰钢戒指',
 'an encrusted steel ring':'一枚镶饰钢戒指',
 'It can open doors.':'它能开门。',
 'Search for what? (regex)':'输入英文搜索词（支持正则表达式）',
 'Annotate which branch?':'要标注哪个分支？',
 'show branch list':'列出分支',
 'Your spells (forget)':'选择要遗忘的法术',
 'You are caught in the web!':'你被蛛网困住了！按移动键挣脱。'}
ACTIONS={'touches':'触碰了','bites':'咬了','hits':'击中','misses':'没有击中'}
MODS={'sonic wave':'音波','mutate':'变异','curses':'诅咒','drain':'吸能','demonic':'恶魔','Mesm':'魅惑','Loud':'喧响','Silence':'沉默','Conj':'咒法','Air':'气系'}
def prepare(s):
    s=monster_events.prepare(s)
    s=re.sub(r'You fall into a shaft and drop (\d+) floors?!',r'你掉进竖井，坠落了 \1 层！',s)
    s=re.sub(r'Your ([A-Za-z &-]+?) skill increases to level (\d+)!',r'你的\1技能升到了 \2 级！',s)
    s=re.sub(r"Spend multiple turns changing equipment while (?:an? |the )?(.+?) (?:is|are) nearby\?",r'附近有\1，更换装备需要多个回合。仍要继续吗？',s)
    s=re.sub(r"A fragment of (?:the )?([^.!?]+?)'s soul is dislodged from its body\.",r'\1的一缕灵魂脱离了躯体。',s)
    s=re.sub(r'Char dumped to (.+?)\.(?= |$)',r'角色记录已导出至 \1。',s)
    s=re.sub(r"Annotate which branch\? \(\. - (.+?), \? - help, ! - show branch list\)",r'要标注哪个分支？（. 当前层 \1，? 帮助，! 列出分支）',s)
    if 'parchment of ' in s:
        s=s.replace(' and begin reading...','，开始阅读……')
        s=re.sub(r'(?:an? |the )?parchment of ([A-Za-z \x27-]+?)(?=[.,!，]|$)',lambda m:'「'+event_zh.spell_names(m[1])+'」羊皮纸',s)
    if 'Found ' in s:
        for n,k in enumerate('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split(),1):
            s=re.sub(r'\b'+k+r' (items?|altars?|human skeletons?)\b',lambda m:str(n)+(' 件物品' if m[1].startswith('item') else ' 座祭坛' if m[1].startswith('altar') else ' 具人类骸骨'),s)
    if '{' in s:
        s=re.sub(r'\{[^}]*\}',lambda m:re.sub(r'\b(?:sonic wave|mutate|curses|drain|demonic|Mesm|Loud|Silence|Conj|Air)\b',lambda t:MODS[t[0]],m[0]),s)
    for source,target in PHRASES.items():
        if source in s:s=s.replace(source,target)
    s=re.sub(r'(?<!completely )(?<!barely )(?<!closely )\b(touches|bites|hits|misses) (?:an? |the )(?=[a-z])',lambda m:ACTIONS[m[1]],s)
    s=re.sub(r'\b(misses|hits) (?=Ijyb\b)',lambda m:ACTIONS[m[1]],s)
    return s

