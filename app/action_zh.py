"""Context-sensitive equipment, missile, melee and unidentified potion text."""
import re
import entities
import encounter_zh

COLOURS=dict(zip(
    'clear blue black silvery cyan purple orange inky red yellow green brown ruby white emerald grey pink coppery golden dark puce amethyst sapphire'.split(),
    '透明 蓝色 黑色 银色 青色 紫色 橙色 墨黑色 红色 黄色 绿色 棕色 宝石红色 白色 翡翠色 灰色 粉色 铜色 金色 暗色 紫褐色 紫晶色 宝石蓝色'.split(),strict=True))
QUALITIES=dict(zip(
    'bubbling fuming fizzy viscous lumpy smoky glowing sedimented metallic murky gluggy oily slimy emulsified'.split(),
    '冒泡 冒烟 起沫 黏稠 结块 烟雾缭绕 发光 带沉淀 泛金属光泽 浑浊 浓稠 油状 黏滑 乳浊'.split(),strict=True))
POTION=re.compile(r'(?<![a-z])(?:(\d+|a|an|the) )?(?:('+'|'.join(QUALITIES)+r') )?('+'|'.join(COLOURS)+r') potions?\b',re.I)
def potion(m):
    amount,texture,hue=m.groups()
    return ((amount+'瓶' if amount and amount.isdigit() else '')+
            (QUALITIES[texture.lower()]+'的' if texture else '')+COLOURS[hue.lower()]+'药水')

TITLES={}
for row in """Trooper|Fighter|Warrior|Slayer|Conqueror|士兵 战士 勇士 杀戮者 征服者
Cutter|Slicer|Swashbuckler|Cutthroat|Politician|短刃手 切割者 侠客 割喉者 政客
Slasher|Carver|Fencer|Swordmaster|斩击者 雕刻者 剑客 剑术大师
Chopper|Cleaver|Severer|Executioner|Axe Maniac|斧手 劈砍者 断肢者 行刑者 狂斧手
Cudgeller|Basher|Bludgeoner|Shatterer|Skullcrusher|棍手 猛击者 重击者 粉碎者 碎颅者
Poker|Spear-Bearer|Impaler|Phalangite|刺击者 持矛者 穿刺者 方阵兵
Twirler|Cruncher|Stickfighter|Pulveriser|Chief of Staff|舞杖者 碾碎者 棍术家 碎骨者 杖术宗师
Shooter|Skirmisher|Crack Shot|射手 散兵 神射手
Chucker|Thrower|Deadly Accurate|Hawkeye|投掷者 投手 百发百中者 鹰眼
Covered|Protected|Tortoise|Impregnable|Invulnerable|披甲者 重甲卫士 铁甲龟 铜墙铁壁 金刚不坏
Ducker|Nimble|Spry|Acrobat|Intangible|闪避者 灵巧者 矫健者 杂技家 无形者
Sneak|Covert|Unseen|Imperceptible|Ninja|潜行者 隐匿者 隐身者 无踪者 忍者
Shield-Bearer|Blocker|Peltast|Hoplite|持盾者 格挡者 轻盾兵 重装步兵
Ruffian|Grappler|Brawler|Wrestler|恶棍 擒拿手 斗士 摔跤手
Insei|Martial Artist|Black Belt|Sensei|Grand Master|武术学徒 武术家 黑带 教头 大宗师
Scratcher|Gouger|Ripper|Eviscerator|Sabretooth|抓挠者 剜目者 撕裂者 开膛者 剑齿猛兽
Magician|Thaumaturge|Eclecticist|Sorcerer|Archmage|魔法师 奇术师 博学者 术士 大法师
Conjurer|Destroyer|Devastator|Ruinous|Annihilator|咒术师 破坏者 摧毁者 毁灭者 湮灭者
Vexing|Jinx|Bewitcher|Maledictor|Spellbinder|扰心者 厄运使 魅惑师 诅咒师 摄魂师
Caller|Summoner|Convoker|Worldbinder|Planerender|呼唤者 召唤师 唤灵师 缚界者 裂界者
Grave Robber|Reanimator|Necromancer|Thanatomancer|盗墓者 唤尸者 死灵法师 死亡术士
Grasshopper|Blinker|Portalist|跃迁者 闪现者 传送门大师
Tinkerer|Fabricator|Mechanist|Siegecrafter|Architect of Ages|修补匠 工匠 机械师 攻城技师 纪元建筑师
Firebug|Arsonist|Scorcher|Pyromancer|Infernalist|玩火者 纵火者 灼烧者 火焰法师 炼狱术士
Chiller|Frost Mage|Gelid|Cryomancer|Englaciator|寒气使 霜法师 极寒者 寒冰法师 冰封者
Gusty|Zephyrmancer|Stormcaller|Cloud Mage|Meteorologist|御风者 和风术士 唤风暴者 云雾法师 气象大师
Digger|Geomancer|Earth Mage|Metallomancer|Petrodigitator|掘地者 地术师 大地法师 金属术士 岩石大师
Apothecary|Toxicologist|Hermetic|Philosopher|Quintessent|药剂师 毒理师 炼金术士 哲人 精粹大师
Unbeliever|Agnostic|Dissident|Heretic|Apostate|无信者 怀疑者 异见者 异端者 叛教者
Charlatan|Prestidigitator|Fetichist|Evocator|Ex Machina|江湖术士 戏法师 灵物使 唤能师 机巧大师
Changeling|Metamorph|Talismancer|Protean|易形者 变形者 护符术士 千变万化者""".splitlines():
    *keys,values=row.split('|')
    TITLES.update(zip(keys,values.split(),strict=True))

EQUIP={'putting on':'穿戴','removing':'卸下','wielding':'拿起','unwielding':'放下',
       'attuning to':'与装备共鸣','parting from':'解除共鸣','haunting':'附身于',
       'removing yourself from':'脱离','fusing with':'融合','unfusing':'分离'}
PHASE={'start':'开始','stop':'停止','continue':'继续','finish':'完成'}
ACTION=re.compile(r'\bYou (start|continue|finish|stop) ('+'|'.join(sorted(EQUIP,key=len,reverse=True))+r') (?:your |the )?')
ATTR=dict(zip('AC EV SH Str Int Dex Slay Stlth Will MP HP rF rC rN rElec rPois rCorr SInv Regen RegenMP Fly Rampage Harm Archmagi *Dazzle *Noise *Tele *Rage *Corrode *Slow ^Fragile ^Contam ^Drain +Inv +Blink -Tele -Cast'.split(),
    '护甲 闪避 格挡 力量 智力 敏捷 杀伤 潜行 意志 魔力 生命 火抗 冰抗 负能抗性 电抗 毒抗 腐蚀抗性 侦测隐形 再生 回魔 飞行 横冲直撞 伤害增幅 大法师 *炫目 *噪声 *随机传送 *狂暴 *腐蚀 *迟缓 ^易碎 ^污染 ^吸能 +隐形 +闪现 禁传送 禁施法'.split(),strict=True))
ATTR_RX=re.compile(r'(?<!\w)(?:'+'|'.join(map(re.escape,sorted(ATTR,key=len,reverse=True)))+r')(?![a-zA-Z])')
def prepare(s):
    s=re.sub(r'(^|(?<=[.!?] ))x(\d+)(?= |$)',r'×\2',s)
    for phrase in ('Space warps around you for a moment','You have no ailments to cure','You have no magic to restore'):
        if phrase in s:s=s.replace(phrase,TERMS[phrase])
    if 'potion' in s.lower():
        s=POTION.sub(potion,s)
        s=re.sub(r'\b(It was|This is|It is) a (potion of [a-z ]+)\.',
                 lambda m:('原来是' if m[1]=='It was' else '这是')+entities.label(m[2])+'。',s)
    if '{' in s:
        s=re.sub(r'\{[^{}]*\}',lambda m:ATTR_RX.sub(lambda a:ATTR[a[0]],m[0]).replace(' ','　'),s)
    def equip(m):
        verb=EQUIP[m[2]]
        if m[1]=='finish':
            return '你'+{'穿戴':'穿好了','卸下':'卸下了','拿起':'拿起了','放下':'放下了'}.get(verb,'完成了'+verb)
        return '你'+PHASE[m[1]]+verb
    s=ACTION.sub(equip,s)
    s=re.sub(r'You (strike|pounce on) (?:the )?(helpless )?([^.!?]+) from behind!',
             lambda m:'你从背后'+('扑向' if m[1]=='pounce on' else '袭击了')+('毫无防备的' if m[2] else '')+m[3]+'！',s)
    s=re.sub(r'You catch (?:the )?(?:helpless )?([^.!?]+) completely off-guard!',r'你打了\1一个措手不及！',s)
    s=re.sub(r'You feel a bond with (?:your )?([^.!?]+)\.',r'你与\1建立了联系。',s)
    s=re.sub(r'Vines begin sprouting from (?:your )?([^.!?]+)\.',r'\1上开始长出藤蔓。',s)
    s=re.sub(r'The vines retreat back into (?:your )?([^.!?]+)\.',r'藤蔓缩回了\1中。',s)
    s=re.sub(r'\bIt (?=begins to drip|bursts into flame|glows with|stops glowing)','它',s)
    s=re.sub(r'fails to defend (?:itself|himself|herself|themselves)\.','没能挡住攻击。',s)
    s=re.sub(r'\b(The|Some) (rock|slime|weird stuff) shatters into small pieces\.',
             lambda m:{'rock':'岩石','slime':'黏液墙','weird stuff':'怪异的物质'}[m[2]]+'碎成了小块。',s)
    return encounter_zh.prepare(s)

def continues(prev,line):
    if not prev or not line or prev.endswith(('.','!','?')):return False
    tail=re.split(r'[.!?] +',prev)[-1]
    combined=tail+' '+line
    return bool(encounter_zh.continues(tail,line)
                or re.match(r'You (?:continue |start |stop |finish |strike |catch |pounce on )',combined)
                or re.match(r'Your [+-]\d',combined)
                or re.match(r'The [^.!?]*\b(?:shoots|throws|sling bullet|is poisoned|fails to defend)\b',combined)
                or tail.count('{')>tail.count('}'))

TERMS=dict(line.split('|') for line in """begins to drip with poison|开始滴下毒液
begins to ooze corrosive slime|开始渗出腐蚀性黏液
begins to drip corrosive slime|开始滴下腐蚀性黏液
bursts into flame|燃起了火焰
is covered in frost|覆上了冰霜
glows with a cold blue light|泛起冰冷的蓝光
sits dull and lifeless in your grasp|在你手中黯淡无光
softly glows with a divine radiance|散发出柔和的神圣光辉
glows horrifically with a foul blackness|散发着令人胆寒的邪恶黑光
You hear the crackle of electricity|你听见电流噼啪作响
You see sparks fly|你看见火花四溅
hums with potential|嗡嗡作响，蓄势待发
You sense an unholy aura|你感到一股邪恶的气息
You feel a sense of dread|你心生恐惧
You have a feeling of ineptitude|你感到力不从心
is briefly surrounded by a scintillating aura of random colours|短暂地笼罩在五彩闪光中
is briefly surrounded by shifting shadows|短暂地被变幻的阴影笼罩
You feel a force failing to suppress your magic|你感到一股力量试图压制你的魔力，但失败了
You feel magic leave you|你感到魔力正在流失
Space warps around you for a moment|你周围的空间扭曲了一瞬
Your hands tingle|你的双手一阵刺麻
Your hand tingles|你的手一阵刺麻
stops dripping with poison|不再滴下毒液
stops flaming|火焰熄灭了
stops glowing|不再发光
stops crackling|不再噼啪作响
goes still|平静了下来
stops oozing corrosive slime|不再渗出腐蚀性黏液
stops quivering|停止了颤动
goes dull|失去了光泽
stops radiating force|不再散发力量
You feel the dreadful sensation subside|你的恐惧感渐渐消退
You feel magic returning to you|你感到魔力正在恢复
You feel very meek|你感到自己变得十分温顺
You feel guileless|你感到自己变得单纯了
You drink|你喝下了
You quaff|你喝下了
You have no ailments to cure|你没有需要治疗的病症
You feel queasy|你感到恶心
That felt strangely inert|奇怪，似乎没有任何效果
That seemed strangely inert|奇怪，似乎没有任何效果
You cannot be healed by potions|药水无法治疗你
You cannot currently be healed by potions|药水暂时无法治疗你
Your health is already full|你的生命值已满
Your magic is already full|你的魔力已满
You have no magic to restore|你没有可恢复的魔力
Magic washes over you without effect|魔力流过你的身体，却没有产生效果
You feel much better|你感觉好多了
You feel very mighty all of a sudden|你突然感到浑身充满力量
You feel mightier all of a sudden|你突然感到力量更强了
You feel clever all of a sudden|你突然觉得自己聪明了
You feel more clever all of a sudden|你突然觉得自己更聪明了
You feel attractive to monsters|你觉得自己对怪物很有吸引力
You feel more attractive to monsters|你觉得自己对怪物更有吸引力了
You feel magically purged|你感到魔法效果被净化了
You feel slightly less contaminated with magical energies|你感到魔法污染略有减轻
You feel invigorated|你感到精神振奋
You feel briefly invigorated|你短暂地振奋了起来
You feel more experienced|你感到自己的阅历更丰富了
A flood of memories washes over you|无数记忆涌上心头
You feel slightly irritated|你感到有点烦躁
You feel protected|你感到自己受到了保护
You feel woody for a moment|有那么一瞬间，你觉得身体变成了木头
You feel extremely strange|你感到异常古怪
You feel tipsy|你感到有些醉意
You feel in a tremendous hurry|你感到心急如焚
Your weapon gleams with eagerness|你的武器闪着跃跃欲试的光芒
gleams with a vicious edge|锋刃上闪过一道寒光
radiates an overwhelming force|散发出压倒性的力量
Aiming: Dig|瞄准挖掘方向
Please select a direction to dig|请选择挖掘方向
The damaged grate falls apart|破损的铁栅栏散架了
You hear a grinding noise|你听见一阵碾磨声
sling bullet|投石索弹丸
sling bullets|投石索弹丸
hits the|击中了
misses the|没有击中
is lightly damaged|轻微受损
is moderately damaged|中度受损
is heavily damaged|严重受损
is severely damaged|损坏严重
is almost destroyed|几乎被摧毁
poisoned dart|淬毒飞镖
poisoned darts|淬毒飞镖
damnation bolt|诅咒弩矢
arrow|箭矢
bolt|弩矢
slug|弹丸
magically shoots|用魔法射出
magically throws|用魔法投出
shoots|射出
throws|投出
is poisoned|中毒了
is very poisoned|中毒很深
is more poisoned|中毒加深了
is even more poisoned|中毒进一步加深了
is lethally poisoned|中了致命的毒
looks even sicker|中毒更深了
looks as sick as possible|已病入膏肓
is no longer poisoned|毒性消退了
the helpless|毫无防备的
You pounce on the unaware|你扑向了毫无察觉的
You pounce on|你扑向了
You completely miss|你完全没打中
completely misses you|完全没打中你
into splinters|成了碎片
into a gooey mess|成了一摊烂泥
into fine dust|成了粉末
into a bloody pulp|成了一摊血肉
into pieces|成了碎块
into ribbons|成了细条
mercilessly|毫不留情
like a grape|像压碎葡萄一样
like a drum|像敲鼓一样
like a gong|像敲锣一样
like an anvil|像打铁一样
like a pancake|像压扁薄饼一样
like an ant|像碾死蚂蚁一样
like the proverbial ant|像碾死蚂蚁一样
like a punching bag|像打沙袋一样
like a pig|如同刺穿一头猪
like a kebab|如同串起肉串
like a pincushion|扎成了针垫
like a sieve|扎成了筛子
like an onion|如同切洋葱一般
like a turkey|如同切火鸡一般
like a ham|如同切火腿一般
like a pillowcase|如同撕开枕套一般
like a ripe choko|如同切开熟透的瓜
like the proverbial ham|如同切火腿一般
like the proverbial pig|如同刺穿一头猪""".splitlines())
for verb,zh in zip('sock thump bludgeon shatter splatter crush beat hammer pound flatten flog flagellate thrash scratch claw mangle eviscerate tentacle-slap batter punch pummel squash pulverise puncture impale spit skewer stick perforate slash slice dice fracture carve shave cut chop strike'.split(),
                  '猛击了 重击了 痛击了 击碎了 砸烂了 压碎了 痛打了 锤击了 猛砸了 压扁了 鞭打了 抽打了 痛抽了 抓伤了 用利爪撕扯了 撕碎了 剖开了 用触手抽打了 痛揍了 一拳击中 连拳猛击 碾扁了 粉碎了 刺穿了 贯穿了 刺穿了 串起了 刺中了 扎穿了 砍中了 切开了 切碎了 打裂了 切割了 削中了 割伤了 劈中了 击中了'.split(),strict=True):
    TERMS['you '+verb]='你'+zh
