"""DCSS selection controls, recruitment dialogue and combat messages."""
import re
import scroll_zh,action_zh

TEXT = {
    'Ouch! That really hurt!':'这一下伤得很重！',
    'You die...':'你死了。',
    'Die?':'是否确认死亡？',
    'You hear a click...':'你听见咔嗒一声……',
    'Nothing continues to happen.':'依然什么也没发生。',
    'Luckily, nothing happens.':'还好，什么也没发生。',
    'Trog says: Kill them all!':'特罗格说：“杀光他们！”',
    'A strange surge of energy strikes you from nowhere':'一股奇异的能量凭空袭来',
    'A wave of violent energy washes through your body':'狂暴的能量扫过你的全身',
    'Energy rips through your body':'能量撕扯着你的身体',
    'You are caught in a violent explosion':'猛烈的爆炸将你吞没',
    'You are blasted with magical energy':'魔法能量轰击了你',
    'Multicoloured lights dance before your eyes':'五彩光点在你眼前跳动',
    'You feel a bit tired':'你感到有些疲惫',
    'The light around you dims momentarily':'周围的光线忽然暗了一瞬',
    'You hear an indistinct dissonance whispering inside your mind':'你脑海里响起模糊而刺耳的低语',
    'You feel a strange surge of energy':'你感到一股奇异的能量涌动',
    'You feel enfeebled':'你感到虚弱无力',
    'Magic surges out from your body':'魔力从你体内奔涌而出',
    'A fistful of eyes flickers past your view':'几只眼睛在你眼前一闪而过',
    'Distant voices call out in your mind':'遥远的呼唤在你脑海中响起',
    'Something forms from out of thin air':'有什么东西凭空出现了',
    'A chorus of moans calls out in your mind':'此起彼伏的呻吟声在你脑海中响起',
    'Desperate hands claw out at you':'几只手拼命朝你抓来',
    'You catch a glimpse of the back of your own head':'你瞥见了自己的后脑勺',
    'You feel a wrenching sensation':'你感到一阵扭曲撕扯',
    'You feel off-balance for a moment':'你一时失去了平衡',
    'The floor and the ceiling briefly switch places':'地面和天花板瞬间颠倒',
    'You spin around':'你原地打了个转',
    'The world appears momentarily distorted':'眼前的世界扭曲了一瞬',
    'You are caught in a field of spatial distortion':'你陷入了扭曲的空间',
    'Space twists in upon itself':'空间向内扭曲',
    'The air around you burns with energy':'你周围的空气灼热起来',
    'Heat runs through your body':'一股热流传遍全身',
    'You feel uncomfortably hot':'你感到酷热难耐',
    'Flames sear your flesh':'烈焰灼烧着你的皮肉',
    'You are caught in a fiery explosion':'你被爆炸的烈焰吞没',
    'There is a sudden and violent explosion of flames':'烈焰突然猛烈爆开',
    'You shiver with cold':'你冷得发抖',
    'A chill runs through your body':'一阵寒意传遍全身',
    'Heat is drained from your body':'你身体的热量正在流失',
    'You are caught in an explosion of ice and frost':'你被爆开的冰霜吞没',
    'Sparks of electricity dance around you':'电火花在你周围跳动',
    'The air around you crackles with energy':'周围的空气噼啪作响',
    'You are blasted with air':'强劲的气流轰击了你',
    'There is a short, sharp shower of sparks':'一阵火花骤然迸发',
    'The wind whips around you':'狂风在你周围呼啸',
    'You feel a sudden electric shock':'你突然遭到电击',
    'Electricity courses through your body':'电流穿过你的全身',
    'You are caught in an explosion of electrical discharges':'你被炸开的电弧吞没',
    'You feel a surge of energy from the ground':'你感到一股能量从地下涌出',
    'You are hit by flying rocks':'飞石击中了你',
    'You are blasted with sand':'砂砾猛烈地打在你身上',
    'Rocks fall onto you out of nowhere':'石块凭空落下，砸在你身上',
    'You are caught in an explosion of flying shrapnel':'爆炸的碎片向你袭来',
    'You are engulfed in toxic fumes':'毒雾笼罩了你',
    'There is a flash of cinnabar':'一道朱红色的光闪过',
    'You lose structural integrity':'你的身体结构开始崩解',
    'You feel yourself deconstruct slightly':'你感到身体的一部分正在分解',
    'Metal odds and ends fall onto you out of nowhere':'零碎金属凭空落下，砸在你身上',
    'You are covered in metallic shards':'金属碎片覆满了你的身体',
    'You are caught in an explosion of metallic debris':'你被爆开的金属残片击中',
    'mutters something uncomplimentary.':'低声嘟囔着难听的话。',
    'grimaces.':'做了个鬼脸。',
    'Pick up what?':'要拾取哪些物品？',
    'select all with':'全选按',
    'select first with':'跳到首项按',
    '[Up|Down] select':'[↑/↓] 移动光标',
    '[Esc] exit':'[Esc] 退出',
    '[Esc] cancel':'[Esc] 取消',
    'Letters toggle':'字母键切换选择',
    'Letters toggle autopickup':'字母键切换自动拾取',
    '[.|Space] toggle selected':'[./空格] 切换当前项',
    '[Enter] accept':'[回车] 确认',
    '[Enter] select':'[回车] 选择',
    '[Enter] examine':'[回车] 查看',
    '[top]':'[顶部]', '[bottom]':'[底部]', '[end]':'[末尾]',
    'select all':'全选','toggle selected':'切换当前项',
    'Select what (regex)?':'输入要匹配的正则表达式',
    'Select pick up quantity by entering a number, then select the item':'先输入拾取数量，再选择物品。',
    'Recognised items. (Select to toggle autopickup)':'已识别物品（选择以切换自动拾取）',
    'You recognise all items. (Select to toggle autopickup)':'所有物品均已识别（选择以切换自动拾取）',
    'Select to reset item to default':'选择物品以恢复默认设置',
    'select to examine':'选择查看详情',
    'for all':'全部','invert selection':'反选',
    'You pick up the last of the items.':'你捡起了剩余物品。',
    'You have no room in your inventory.':'背包空间不足。',
    'You have gained great experience. Select the skills to train.':'你获得了大量经验，请选择要训练的技能。',
    'Beogh':'贝奥格','Convert to Beogh':'皈依贝奥格','Recruit Apostle':'招募使徒',
    'The priest':'祭司',
    'A servant of Beogh has come to challenge you.':'贝奥格的仆从前来向你挑战。',
    'Beogh appreciates your bravery.':'贝奥格赞赏你的勇气。',
    'Beogh is disappointed with your cowardice.':'你的怯懦令贝奥格失望。',
    'Beogh sends your followers elsewhere.':'贝奥格将你的追随者派往别处。',
    'Beogh will now send orc apostles to challenge you in battle as you gain piety.':'从现在起，随着虔诚度提高，贝奥格会派兽人使徒来挑战你。',
    'Beogh will send orc apostles to challenge you in battle as you gain piety.':'随着虔诚度提高，贝奥格会派兽人使徒来挑战你。',
    'Beogh will no longer send orc apostles to challenge you in battle.':'贝奥格不再派兽人使徒来挑战你。',
    "Orcs frequently recognise you as Beogh's chosen one.":'兽人常能认出你是贝奥格的神选者。',
    'The priest grants you succour and welcomes you into the fold.':'祭司救助了你，并欢迎你加入教众。',
    'stares at you in amazement and kneels.':'惊讶地望着你，随后跪了下来。',
    'surrenders.':'投降了。',
    'leaves to spread the word of Beogh to the surface.':'离开了，前往地表传播贝奥格的教义。',
    'salutes you before departing.':'向你行礼后离开了。',
    'a god':'一位神灵','his god':'他的神灵','her god':'她的神灵','its god':'它的神灵','their god':'他们的神灵',
    'You hear some strange prayers to Beogh.':'你听见有人向贝奥格低声祷告。',
    'You hear some strange prayers to a god.':'你听见有人低声向神灵祷告。',
    'prays to Beogh.':'向贝奥格祈祷。',
    'mumbles some strange prayers.':'低声念着古怪的祷词。',
    'utters a dark prayer and points at you.':'低声念着邪恶的祷词，伸手指向你。',
    'gestures at you while chanting.':'一边吟咒，一边朝你做出手势。',
    'points at you and mumbles some strange words.':'指着你，低声念着古怪的咒语。',
    'stares at you and mumbles some strange words.':'盯着你，低声念着古怪的咒语。',
    'looks at you and mumbles some strange words.':'望着你，低声念着古怪的咒语。',
    'looks at you while chanting.':'一边吟咒，一边望着你。',
    'casts a spell at you.':'朝你施放了法术。',
    'casts a spell.':'施放了法术。',
    'gestures at you.':'朝你做出手势。',
    'gestures wildly while chanting.':'一边吟咒，一边疯狂挥动双手。',
    'gestures frantically.':'疯狂地做着手势。',
    'gestures.':'做出施法手势。',
    'mumbles some strange words.':'低声念着古怪的咒语。',
    'You hear some strange, mumbled words.':'你听到有人在低声念咒。',
    'You hear some strange, mumbled prayers to a god.':'你听到有人低声向神灵祷告。',
    'begins to recite a word of recall!':'开始吟诵召回咒！',
    'You resist.':'你抵抗住了。',
    'You resist negative energy.':'你抵抗住了负能量。',
    'You are unaffected.':'你没有受到影响。',
    'You struggle to resist.':'你奋力抵抗。',
    'You easily resist.':'你轻松抵抗住了。',
    'Your body is wracked with pain!':'你的身体被剧痛撕扯着！',
    'Pain shoots through your body':'一阵剧痛贯穿你的全身',
    'You convulse helplessly as pain tears through your body':'剧痛撕扯着你的身体，你不由自主地抽搐起来',
    'You hear strange and distant voices':'你听到远处传来奇怪的声音',
    'The world around you seems to dim momentarily':'四周似乎突然暗了一瞬',
    'You feel as though something walked over your grave':'你感到一阵毛骨悚然的寒意',
    'You sense a malignant aura':'你察觉到一股邪恶气息',
    'You feel very uncomfortable':'你感到十分不适',
    'You feel horribly lethargic':'你感到极度疲惫',
    'Your flesh rots away':'你的血肉开始腐烂',
    'Flickering shadows surround you':'闪烁的阴影包围了你',
    'You are engulfed in negative energy':'你被负能量吞没了',
    'You feel a surge of magic.':'你感到魔力涌动。',
    'You feel weak-willed.':'你的意志变得薄弱了。',
    'You feel strangely unstable.':'你感到身体有些不稳定。',
    'You feel strangely stable.':'你感到身体异常稳定。',
    'You are smitten!':'你受到了神罚！',
    'You are engulfed in flames!':'你被烈焰吞没了！',
    'You suddenly lose the ability to move!':'你突然动弹不得！',
    'The magic dart hits you.':'魔法飞弹击中了你。',
    'The magic dart hits you!':'魔法飞弹击中了你！',
    'The puff of flame hits you.':'火焰击中了你。',
    'The puff of frost hits you.':'寒气击中了你。',
    'The bolt of fire hits you!':'火焰束击中了你！',
    'The bolt of cold hits you!':'寒冰束击中了你！',
    'The bolt of lightning hits you!':'闪电击中了你！',
    'but does no damage':'但没造成伤害',
    'You barely resist.':'你勉强抵抗住了。',
    'blinks!':'闪现了！','flickers and vanishes!':'身形一闪，消失了！',
    'seems to speed up.':'似乎变快了。','seems to grow stronger.':'似乎变强了。',
    'is healed somewhat.':'恢复了部分生命。','is healed.':'恢复了生命。',
    'looks frightened!':'显得十分惊恐！','looks even sicker.':'中毒更深了。',
    'screams in agony!':'痛苦地尖叫起来！','convulses with pain':'痛得浑身抽搐',
    'is engulfed in negative energy':'被负能量吞没了',
    'is smitten.':'受到了神罚。','is recalled by Beogh.':'被贝奥格召回了。',
    'is recalled by the power of Beogh.':'被贝奥格的神力召回了。',
}

SPEECH = {
    'Beogh offers mercy even to people such as you. Join us and be reborn!':'贝奥格连你也愿宽恕。加入我们，获得新生吧！',
    "The Pantheon deserves no one's loyalty. Let us show you the true path!":'众神不值得任何人效忠。让我们为你指明正道！',
    "Surrender to Beogh and we'll let you live!":'臣服于贝奥格，我们就饶你一命！',
    "Beogh's wrath is as vast as Beogh's mercy. Make your choice!":'贝奥格的怒火与仁慈一样无边无际。做出选择吧！',
    "Beogh doesn't tell me what to do!":'贝奥格管不着我！',
    "You're not the messiah, I am!":'我才是救世主，你不是！',
    "You're NOT the saviour of the Orcs.":'你绝不是兽人的救主。',
    "You're not even a proper Orc...":'你连个像样的兽人都算不上……',
    "How could Beogh possibly choose you?":'贝奥格怎么可能选中你？',
    "Beogh will surely punish you for your arrogance!":'贝奥格一定会惩罚你的傲慢！',
    "You, the messiah? You don't even look the part!":'你是救世主？你哪有半点救世主的样子！',
    "The messiah will be a true Orc!":'救世主一定是真正的兽人！',
    "Orcs don't need Beogh!":'兽人不需要贝奥格！',
    "Beogh's messiah is just a fairy-tale.":'贝奥格的救世主只是个传说。',
    "Even if there were a messiah, it wouldn't be you.":'就算真有救世主，也不会是你。',
    "You, our saviour!?":'就凭你，也能当我们的救主？',
    "I wonder, will Beogh raise you from the dead?":'我倒想看看，贝奥格会不会让你死而复生？',
    'Disloyal scoundrel, leave my sight!':'背信弃义的混蛋，滚出我的视线！',
    "I'll spare you only if you run away! Begone!":'快逃，我就饶你一命！滚！',
    'Your faithless show of piety disgusts me!':'你假装虔诚的样子真令人作呕！',
    "Beogh may forgive you, but I don't!":'贝奥格或许会宽恕你，我可不会！',
    'You had your chance, apostate scum!':'你已经错过机会了，叛教的败类！',
    'Surely Beogh must have sent you!':'你一定是贝奥格派来的！',
    'Are you our saviour?':'你是我们的救主吗？',
    "I'm so glad you are here now.":'你能来真是太好了。',
    "I'll follow you! Let me live!":'我愿追随你！饶我一命吧！',
    'You must be the Messiah, I see it now!':'我明白了，你一定就是救世主！',
    "I follow Beogh's word, I swear it!":'我发誓，我遵从贝奥格的教诲！',
    'You have your revenge! Let me go!':'你已经报仇了！放我走吧！',
    "Spare me, and you'll never see me again!":'饶了我吧，我保证再也不出现在你面前！',
    'I deserve death, but Beogh is merciful!':'我罪该万死，但贝奥格是仁慈的！',
    'You saved me!':'你救了我！',
    'You really are the Messiah.':'你果然是救世主。',
    'I knew I could rely on you.':'我就知道可以依靠你。',
    'Now I can live to fight another day.':'这下我能活着再战一场了。',
    'I yield! You are indeed the chosen one!':'我认输！你果然是神选者！',
    'I yield! Victory is yours!':'我认输！你赢了！',
    'I will never forget you!':'我永远不会忘记你！',
    'Orcs kill for Beogh, Orcs die for Beogh!':'兽人为贝奥格而战，为贝奥格而死！',
    'Blood in Beogh\'s name!':'以贝奥格之名，让鲜血流淌！',
    'Vengeance for the fallen!':'为阵亡的同伴复仇！',
    'Not even the Unformed can stop the chosen ones of Beogh!':'就连无形者也阻挡不了贝奥格的神选者！',
    "Who's laughing NOW?":'现在是谁在笑？',
    'Just try that again; I dare you!':'有胆再试一次！',
}
VERBS={'laughs':'笑道','mutters':'嘀咕道','grumbles':'抱怨道','grunts':'哼道','screams':'尖叫道','roars':'怒吼道','shouts':'高喊','threatens':'威胁道','snarls':'咆哮道','curses':'咒骂道','sneers':'冷笑道',
       'asks':'问道','says':'说道','yells':'喊道','cries':'喊道','grins':'咧嘴笑道','shouts triumphantly':'得意地喊道'}
ACTIONS={'convert to beogh':'皈依贝奥格','recruit an apostle':'招募使徒','create your gizmo':'制造你的装置'}
def prompts(s):
    s=events(s)
    s=re.sub(r'\[Enter\] accept \((\d+) chosen\)',r'[回车] 确认（已选 \1）',s)
    s=re.sub(r'\(select all with (.+?)\)(?= |$)',r'（按 \1 全选）',s)
    s=re.sub(r'\(press (.) on (?:the )?(?:a|\(a\)|\[a\])bility menu to (convert to Beogh|recruit an apostle|create your gizmo)\)',
             lambda m:'（在能力菜单按 '+m[1]+' '+ACTIONS[m[2].lower()]+'）',s,flags=re.I)
    def say(m):
        line=SPEECH.get(m[2])
        return VERBS[m[1]]+'：“'+line+'”' if line else m[0]
    if '"' in s or '“' in s:
        s=re.sub(r'\b('+'|'.join(VERBS)+r')(?: (?:at|to) you)?, ["“]([^"”]+)["”]',say,s)
        s=re.sub(r'\b(He|She|It|They) (?=[一-龥]+：“)',lambda m:{'He':'他','She':'她','It':'它','They':'对方'}[m[1]],s)
    for pattern,text in (
        (r'Space (?:bends|warps) (?:crazily )?around you','你周围的空间扭曲起来'),
        (r'You are blasted with (?:searing )?(?:fire|flames)','烈火朝你猛扑过来'),
        (r'You feel a little bit cold','你感到有些冷'),
        (r'You feel (?:uncomfortably|extremely) cold','你感到寒冷刺骨'),
        (r'(?:Ice|Frost) covers your body|You are encased in (?:ice|frost)','冰霜裹住了你的身体'),
        (r'You are covered in a thin layer of (?:ice|frost)','薄薄的冰霜覆在你身上'),
        (r'The floor (?:shifts|shudders|quakes|rumbles) beneath you alarmingly','脚下的地面剧烈震动'),
        (r'A (?:buzzing|clanking|creaking|whirring) sound echoes in your mind','机械运转的声音在你脑海中回荡'),
    ):
        s=re.sub(pattern,text,s)
    def effect(m):
        c=m[1]
        return {'red':'红','blue':'蓝','green':'绿','white':'白','black':'黑','yellow':'黄',
                'magenta':'品红','cyan':'青','brown':'棕','grey':'灰','pink':'粉','purple':'紫',
                'orange':'橙','silver':'银','gold':'金','golden':'金','silvery':'银','metallic':'金属',
                'leaden':'铅灰','crystalline':'水晶','glowing':'发光','shimmering':'闪烁'}.get(c,c)
    shade=r'([a-z -]+?)'
    s=re.sub('Waves of '+shade+' light ripple over your body',lambda m:effect(m)+'色光波掠过你的身体',s)
    s=re.sub('You are overcome by clouds of '+shade+' smoke',lambda m:effect(m)+'色烟雾淹没了你',s)
    s=re.sub('Parts of your body briefly turn '+shade+r'(?=[.!]|$)',lambda m:'你的部分身体短暂变成了'+effect(m)+'色',s)
    s=re.sub('Your skin changes to '+shade+r'(?=[.!]|$)',lambda m:'你的皮肤变成了'+effect(m)+'色',s)
    s=re.sub('The inside of your mouth momentarily tastes like '+shade+r'(?=[.!]|$)',lambda m:'你嘴里一时尝到了'+effect(m)+'色的滋味',s)
    s=re.sub('You are surrounded by clouds of '+shade+' dust',lambda m:effect(m)+'色尘埃包围了你',s)
    hands=r'(?:hands?|paws?|tentacles?|claws?|fists?)'
    s=re.sub(r'Your '+hands+r' feels? numb with cold','你的肢端冻得麻木了',s)
    substance={'Sparks':'火星','Fire':'火焰','Cinders':'余烬','Ashes':'灰烬','Sand':'沙子','Gravel':'碎石',
               'Mercury':'水银','Quicksilver':'水银',"Fool's gold":'黄铁矿','Saltpeter':'硝石','Sulphur':'硫磺','Liquid metal':'液态金属'}
    s=re.sub('('+'|'.join(substance)+r') (?:fly|whirls out|pours|flows) from your '+hands,
             lambda m:substance[m[1]]+'从你的肢端涌出',s)
    s=re.sub(r'You hear (?:something|someone) (?:call down the wrath of (?:a god|Beogh) upon|mumble some strange prayers to (?:a god|Beogh) against|invoke the aid of (?:a god|Beogh) against) you\.',
             '你听见有谁在祈求神灵降罚于你。',s)
    god=r'([^.,!?;:\n]+?)'
    for pat,repl in (
        (r'mumbles some strange prayers to '+god+r' against you\.',r'向\1低声念着古怪的祷词，诅咒你。'),
        (r'calls down the wrath of '+god+r' upon you\.',r'祈求\1降下神罚惩戒你。'),
        (r'invokes the aid of '+god+r' against you\.',r'祈求\1出手对付你。'),
        (r'mumbles some strange prayers to '+god+r'\.',r'向\1低声念着古怪的祷词。'),
        (r'utters an invocation to '+god+r'\.',r'向\1祷告。'),
        (r'prays to '+god+r'\.',r'向\1祈祷。'),
        (r'calls upon '+god+r' to heal ([^.!?]+)\.',r'祈求\1治疗\2。'),
        (r'calls upon '+god+r' to speed up ([^.!?]+)\.',r'祈求\1让\2加速。'),
        (r'calls upon '+god+r' to strengthen ([^.!?]+)\.',r'祈求\1强化\2。'),
        (r'Beogh will allow you to induct (.+?) into your service\.',r'贝奥格允许你招募\1。'),
        (r'falls (?:on|to) (?:his|her|its|their) knees and submits\.',r'双膝跪地，向你臣服。'),
        (r'falls (?:on|to) (?:his|her|its|their) knees(?: before you)?\.',r'跪在你面前。'),
        (r'raises (?:his|her|its|their) hands in surrender\.',r'举手投降。'),
        (r"You block (.+?)'s attack\.",r'你挡住了\1的攻击。'),
    ):
        s=re.sub(pat,repl,s)
    return s


def groups(lines):
    """Return the original row offset and the lines of each wrapped message."""
    group=[]
    for i,raw in enumerate(lines):
        line=raw.strip(' _')
        if group:
            prev=' '.join(group)
            continued=(scroll_zh.continues(prev,line) or action_zh.continues(prev,line)
                       or prev.count('"')%2 or prev.count('“')>prev.count('”')
                       or (not prev.endswith(('.','!','?',')')) and
                           re.match(r'^(?:Memorise |Forget |You add the spells? |The spell is |This spell is |Really |Are you sure |Do you (?:really )?want |You begin to imbue |You can memorise |If you enter this portal|You will be unable|The portal is |This portal |This trove |Could not pick up |You might |This transformation |You cannot see any |Warning: this is an encompass|You can.t see any |Leaving this form |Would you like |Spend multiple turns |Pick up how many )',prev))
                       or prev.lower().rfind('(press ')>prev.rfind(')')
                       or (not prev.endswith(('.','!','?',')','”','"')) and
                           re.search(r'prayers to|the wrath of|invokes the aid of|calls upon|ability menu to',prev,re.I)))
            if not continued or not line or line.startswith(('ZVIEW','ZOBJ','--more--')):
                yield start,group
                group=[]
        if not group:start=i
        group.append(line)
    if group:yield start,group

def joined(lines):
    return [' '.join(group) for _,group in groups(lines)]

# Match full game messages before the word-level glossary splits spell names.
from menu_zh import spells, gods, branches
SPELL_NAMES={k.casefold():v[0] for k,v in spells.items()}
SPELL_RX=re.compile(r"(?<![a-z])(?:"+'|'.join(map(re.escape,sorted(SPELL_NAMES,key=len,reverse=True)))+r")(?![a-z])",re.I|re.ASCII)
def spell_names(s):
    return SPELL_RX.sub(lambda m:SPELL_NAMES[m[0].casefold()],s)
RISK={'mildly dangerous':'有些危险','dangerous':'很危险','quite dangerous':'相当危险','extremely dangerous':'极其危险','astonishingly dangerous':'危险到了极点'}
LEARN=re.compile(r'\b(Memorise|Forget) (.+?), (consuming|freeing) (\d+) spell levels? (?:and leaving|for a total of) (\d+)\?')
def learning(m):
    name=spell_names(m[2])
    if m[1]=='Memorise':return f'要记忆「{name}」吗？将消耗 {m[4]} 点法术等级，剩余 {m[5]} 点。'
    return f'要遗忘「{name}」吗？将释放 {m[4]} 点法术等级，届时共有 {m[5]} 点可用。'
def events(s):
    s=re.sub(r'Could not pick up (.+?) here; Ignore (?:it|them)\?',r'无法拾取这里的\1，要忽略吗？',s)
    s=re.sub(r'You might (?:walk|step|move|fly|jump|blink) (?:onto|into|over) (?:a |an |that )?(.+?), are you sure\?',r'可能进入「\1」，确定继续吗？',s)
    s=re.sub(r'You can.t see any enemies this would affect, really (.+?)\?',r'视野内没有能受到影响的敌人，仍要\1吗？',s)
    s=re.sub(r'Are you sure you want to remember your ancestor as (.+?)\?',r'确定将先祖记作「\1」吗？',s)
    s=re.sub(r'Was (.+?) a\) male, b\) female, or c\) neither\? \(Currently (.+?)\.\)',r'先祖\1的性别是什么？当前为\2。',s)
    s=re.sub(r'If you enter this portal you could be pulled as deep as Abyss:(\d+) and might not be able to return immediately. Continue\?',r'可能被拉入深渊第 \1 层，无法立即返回。要继续吗？',s)
    s=re.sub(r'Really become a tree while standing in a cloud of (.+?)\?',r'身处\1云雾中，仍要变成树吗？',s)
    s=re.sub(r'This trove needs (.+?) to function\. Give it the items?\?',r'开启宝藏密室需要交出\1。要交出吗？',s)
    s=re.sub(r'This trove requires the presence of (.+?) to function\. Show it the items?\?',r'开启宝藏密室需要出示\1。要出示吗？',s)
    s=re.sub(r'Pick up how many of (.+?) \(; or enter for all\)\?',r'要拾取多少\1？直接回车拾取全部。',s)
    s=re.sub(r'Spend multiple turns changing equipment while (.+?)\?',r'当前处于\1状态，仍要花多个回合更换装备吗？',s)
    s=re.sub(r'Shopping list: remove (.+?)\? \(Y/n\)',r'从购物清单移除\1吗？',s)
    s=re.sub(r'Shopping list: replace (\d+)gp (.+?) with cheaper one\? \(Y/n\)',r'将清单中价值\1金币的\2换成更便宜的吗？',s)
    s=re.sub(r'Your (.+?) will break if you move\. Continue\?',r'移动会中断\1。继续吗？',s)
    s=LEARN.sub(learning,s)
    s=re.sub(r"Spell assigned to '([A-Za-z])'\.",r'法术快捷键已设为 [\1]。',s)
    s=re.sub(r"Your memory of (.+?) unravels\.",lambda m:'你遗忘了「'+spell_names(m[1])+'」。',s)
    s=re.sub(r"Experience level set to (\d+)\.",r'角色等级已设为 \1。',s)
    s=re.sub(r'You are now level (\d+)!',r'你现在是 \1 级！',s)
    s=re.sub(r'You have reached level (\d+), the highest you will ever reach!',r'你已升至可达到的最高等级 \1！',s)
    s=re.sub(r'You now have (\d+) runes\.',r'你现在有 \1 枚符文。',s)
    s=re.sub(r"(\d+) runes! That's enough to enter the realm of Zot\.",r'已获得 \1 枚符文！足以进入佐特领域。',s)
    s=re.sub(r'You pick up the (.+?) rune and feel its power\.',r'你拾起了\1符文，感受到其中的力量。',s)
    s=re.sub(r'You feel (more |less )?(resistant|vulnerable|protected) to (poisons?|heat|fire|cold|electricity|negative energy|acid)\.',lambda m:'你的'+{'poison':'毒素','poisons':'毒素','heat':'火焰','fire':'火焰','cold':'寒冷','electricity':'电击','negative energy':'负能量','acid':'酸液'}[m[3]]+'抗性'+('下降了。' if (m[1]=='less ')!=(m[2]=='vulnerable') else '提高了。'),s)
    s=re.sub(r'You feel less protected from (fire|cold|electricity|physical attacks)\.',lambda m:'你对'+{'fire':'火焰','cold':'寒冷','electricity':'电击','physical attacks':'物理攻击'}[m[1]]+'的防护减弱了。',s)
    s=re.sub(r'You feel (more |less )?(agile|clever|strong) all of a sudden\.',lambda m:'你的'+{'agile':'敏捷','clever':'智力','strong':'力量'}[m[2]]+('突然下降了。' if m[1]=='less ' else '突然提高了。'),s)
    s=re.sub(r'You (?:have )?learn(?:ed|t)? (?:the spell )?([^.!?]+)\.',lambda m:'你学会了「'+spell_names(m[1])+'」。' if m[1].casefold() in SPELL_NAMES else m[0],s)
    s=re.sub(r'Really (read|quaff) with monsters nearby while wearing (.+?)\?',lambda m:'附近有怪物，穿戴着'+m[2]+'仍要'+('阅读卷轴' if m[1]=='read' else '喝药')+'吗？',s)
    s=re.sub(r'Really (\w+) into a travel-excluded area\?', '确定要进入已标记的禁行区吗？',s)
    s=re.sub(r'This spell is ([a-z ]*dangerous) to cast[.!]?',lambda m:'施放这个法术'+RISK.get(m[1],'很危险')+'！',s)
    s=re.sub(r'The spell is ([a-z ]*dangerous) to miscast \(([^)]+) risk of failure\)[.!]?',lambda m:'施法失败的后果'+RISK.get(m[1],'很危险')+'，失败率为 '+m[2]+'。',s)
    s=re.sub(r'You add the spells? (.+?) to your library\.',lambda m:'法术库新增了'+spell_names(m[1]).replace(', and ','、').replace(' and ','、').replace(', ','、')+'。',s)
    for pat,fmt in (
        (r'You miscast ([^.!?]+)\.','你施放「{}」失败了。'),
        (r'You (?:forget|have forgotten) (?:the spell )?([^.!?]+)\.','你遗忘了「{}」。'),
        (r'You can memorise ([^.!?]+)\.','你可以记忆「{}」。'),
        (r'Really cast ([^?]+)\?','确定施放「{}」吗？'),
        (r'You begin to imbue your servitor with knowledge of ([^.!?]+)\.','你开始将「{}」传授给侍从。'),
    ):
        s=re.sub(pat,lambda m:fmt.format(spell_names(m[1])),s)
    s=re.sub(r'\b(\d+) spell levels? left\b',r'剩余 \1 点法术等级',s)
    s=re.sub(r'(\d+%|<1%) risk of failure',r'失败率 \1',s)
    s=re.sub(r'That (.+?) could hit you up to (\d+) times\.',r'\1最多可能击中你 \2 次。',s)
    s=re.sub(r'That (.+?) is likely to hit you\.',r'\1很可能会击中你。',s)
    for pat,fmt in (
        (r'Are you sure you want to abandon ([^?]+)\?', '确定要放弃{}吗？'),
        (r'Really abandon (.+?) for an unknown god\?', '确定放弃对{}的信仰，改信未知神明吗？'),
        (r'Do you want to bribe the denizens of (.+?)\?', '要贿赂{}的居民吗？'),
        (r'Really dismiss (.+?)\?', '确定要遣散{}吗？'),
        (r'Really remove and destroy (.+?)\?', '确定要卸下并摧毁{}吗？'),
        (r'Really quaff (?:the )?(.+?)\?', '确定要喝下{}吗？'),
        (r'Really quiver (.+?)\?', '确定要把{}设为快捷使用吗？'),
        (r'Are you sure you want to drop (.+?)\?', '确定要丢弃{}吗？'),
        (r'Really take off (.+?)\?', '确定要脱下{}吗？'),
        (r'Really unwield (.+?)\?', '确定要放下{}吗？'),
        (r'Really remove (.+?)\?', '确定要卸下{}吗？'),
        (r'Really attack (.+?)\?', '确定要攻击{}吗？'),
        (r'Really use (.+?)\?', '确定要使用{}吗？'),
    ):
        s=re.sub(pat,lambda m:fmt.format(gods.get(m[1],branches.get(m[1],m[1]))),s)
    s=re.sub(r'Really (?:walk|move|step|fly|jump|blink) (?:onto|into|over) (?:that |a |the )?([^?]+)\?',r'确定要进入「\1」吗？',s)
    s=re.sub(r'Are you sure you want to \w+ onto a binding sigil\?', '确定要踏上束缚符印吗？',s)
    s=re.sub(r'Are you sure you want to \w+ into a toxic bog\?', '确定要进入毒沼吗？',s)
    s=re.sub(r'Do you really want to \w+ into the Zot trap\?', '确定要进入佐特陷阱吗？',s)
    return s

TEXT.update(dict(line.split("|",1) for line in """You continue memorising.|你继续记忆法术。
Your memorisation is interrupted.|记忆法术的过程被打断了。
You finish memorising.|你已记住这个法术。
You start memorising the spell.|你开始记忆这个法术。
This spell is impossible to cast!|你目前无法施放这个法术！
It is impossible to cast this spell (100% risk of failure)!|这个法术的失败率为 100%，无法施放！
You can't memorise any new spells for an unknown reason; please file a bug report.|由于未知原因，你无法记忆新法术。请提交错误报告。
You cannot memorise any of the available spells.|你目前无法记忆法术库中的任何法术。
You already know all available spells.|可用法术你都已经学会了。
You cannot currently memorise any of the available spells because you cannot use those schools of magic.|你无法使用相应的魔法学派，因此目前没有可以记忆的法术。
You need no library to learn spells.|你学习法术不需要法术库。
Your library has no spells.|法术库里还没有法术。
You already know that spell!|你已经学会这个法术了！
You're too inexperienced to learn that spell!|你的等级还不足以学习这个法术！
You can't memorise that many levels of magic yet!|你的可用法术等级不足，无法记忆这个法术！
You haven't found that spell!|你还没有找到这个法术！
Your mind is already too full of spells!|你能记忆的法术数量已达上限！
This spell is not in your library!|你的法术库中没有这个法术！
You have no spells to forget.|你没有可遗忘的法术。
You don't have control over your spell memory.|你无法自主控制法术记忆。
You lose access to your magic!|你无法再使用魔法了！
You can memorise some of Vehumet's spells.|你可以记忆维赫梅特赐予的部分法术。
You learn spells naturally, not from books.|你会自然领悟法术，无需研读法术书。
Continue anyway?|仍要继续吗？
Really target yourself?|确定要以自己为目标吗？
The unravelling is likely to hit you.|解咒爆炸很可能会波及你。
This entrance appears to skip some branches and may be quite dangerous.|这个入口似乎会跳过一些分支，可能相当危险。
Really abort (and waste the scroll)?|确定要中止吗？这会浪费一张卷轴。
Really abort (and waste the card)?|确定要中止吗？这会浪费一张牌。
Really drink that potion of mutation while resistant to mutation?|你有变异抗性，仍要喝下变异药水吗？
Are you sure you want to pick up this pile of gold now?|确定现在就拾取这堆金币吗？
Are you sure you want to shaft yourself?|确定要挖竖井让自己掉到下层吗？
Really renounce your faith, foregoing its fabulous benefits?|确定要放弃信仰，失去神明赐予的恩惠吗？
Are you sure you want to be excommunicated?|确定要被逐出教门吗？
Do you wish to donate half of your money?|要捐出一半的金币吗？
Are you sure you wish to flee a divine trial? This will place you under penance!|确定要逃离神明的试炼吗？你将受到神罚！
Do you really want to make this sacrifice?|确定要做出这项牺牲吗？
Do you really want to reject the sacrifices Ru is offering?|确定要拒绝鲁提出的献祭选择吗？
Are you sure you want to leave this ziggurat?|确定要离开这座几何城堡吗？
Are you sure you want to leave this trove?|确定要离开这间宝藏密室吗？
Really leave the ziggurat figurine behind?|确定要把几何城堡雕像留在这里吗？
Really leave the Orb behind?|确定要把佐特宝珠留在这里吗？
Really go through this one-way escape hatch?|确定要通过这个单向逃生口吗？
Really dive through this shaft in the floor?|确定要跳进地上的竖井吗？
Really repeat movement command while danger is nearby?|附近有危险，仍要重复移动指令吗？
Really rest while Zot is near?|佐特正在逼近，仍要休息吗？
Really explore while Zot is near?|佐特正在逼近，仍要探索吗？
Do you really want to enter wizard mode?|确定要进入巫师模式吗？
Do you really want to enter explore mode?|确定要进入探索模式吗？
WARNING: ABOUT TO ENTER WIZARD MODE!|警告！即将进入巫师模式！
If you continue, your game will not be scored!|继续后，本局游戏将不计分！
Sorry, you're not good enough to have a special ability.|你目前还没有可以使用的特殊能力。
You feel a surge of divine spite.|你感受到一阵来自神明的恶意。
You feel less pious.|你的虔诚度降低了。
You feel purified!|你感到身心得到了净化！
You feel strong-willed.|你的意志变得坚定了。
You feel less strong-willed.|你的意志有所动摇。
You feel your willpower being sapped.|你的意志正在被削弱。
You feel your willpower return.|你的意志恢复了。
You feel your defences recover.|你的防御能力恢复了。
You feel your attacks grow feeble.|你的攻击变得无力。
You feel your spells grow feeble.|你的法术威力减弱了。
You feel as though your spells will be weakened for longer.|法术威力减弱的时间延长了。
You feel your magic capacity increase.|你的魔力上限提高了。
You feel your magic capacity decrease.|你的魔力上限降低了。
You feel your power leaking away.|你的魔力正在流失。
You feel nearly all of your power leaking away!|你的魔力几乎流失殆尽！
You feel an incredible surge of magic.|一股强大的魔力涌入你的身体。
You feel your magical power running wild!|你的魔力失控了！
You feel more in control of your magic.|你更能驾驭自己的魔力了。
You feel less in control of your magic.|你对魔力的控制减弱了。
You feel momentarily disoriented.|你一时失去了方向感。
You feel momentarily confused.|你一时有些糊涂。
You feel momentarily drained.|你一时感到精力被抽空。
You feel forgetful for a moment.|你一时有些健忘。
You feel as though nothing has changed.|你觉得似乎什么都没变。
You feel invigorated.|你感到精力充沛。
You feel briefly invigorated.|你短暂地振作起来。
You feel less invigorated.|你的活力减退了。
You feel less exhausted.|你的疲劳有所缓解。
You feel ill.|你感到身体不适。
You feel queasy.|你感到恶心。
You feel tipsy.|你有些微醺。
You feel magically purged.|你身上的魔法效果被清除了。
You feel your inability to drink will last longer.|无法饮用药水的时间延长了。
You feel unable to drink.|你无法饮用药水了。
You feel your silence will last longer.|沉默的持续时间延长了。
You feel as though you will be slow longer.|迟缓的持续时间延长了。
You feel as though your hastened speed will last longer.|加速的持续时间延长了。
You feel doom gather around you.|厄运开始在你身边聚集。
You feel the doom around you dissipate.|笼罩你的厄运消散了。
You feel a dangerous fate closing in on you...|危险的命运正向你逼近……
You feel the Orb delaying your translocation!|佐特宝珠延缓了你的传送！
You feel the Orb interfering with your translocation!|佐特宝珠干扰了你的传送！
You feel space start to destabilise around you!|你周围的空间开始变得不稳定！
You feel ready to blink again.|你可以再次闪现了。
You feel ready to blinkbolt again.|你可以再次使用闪电跃迁了。
You feel your bond with your battlesphere wane.|你与战斗法球之间的联系正在减弱。
You feel the effects of Trog's Hand fading.|特罗格之手的效果正在消退。
You feel the power of Zot begin to gather its forces!|佐特的力量开始聚集！
You feel Zot lose track of you.|佐特失去了你的踪迹。
You feel stable on this floor.|你在这一层站稳了脚跟。
You feel your strength returning.|你的力量正在恢复。
You feel your health improve.|你的健康状况有所好转。
You begin to regenerate.|你的生命开始恢复。
You start regenerating.|你的生命开始恢复。
You begin rapidly regenerating health and magic.|你的生命和魔力开始迅速恢复。
You begin transforming.|你开始变形。
You begin untransforming.|你开始恢复原形。
You feel monstrous as your demonic heritage exerts itself.|恶魔血脉觉醒，你感到自己愈发像个怪物。
You feel a burst of inspiration! You are finally ready to make a one-of-a-kind gizmo!|你灵光一现！现在可以制造一件独一无二的装置了！
You feel a strong urge to attack something.|你有一股强烈的攻击冲动。
You feel your anger nearly subside.|你的怒气快要消退了。
Your icy armour melts away.|你的冰甲融化了。
Your icy armour thickens.|你的冰甲变厚了。
A film of ice covers your body!|一层薄冰覆盖了你的身体！
A profound silence engulfs you.|一片死寂笼罩了你。
You ready an explosive catalyst.|你准备好了爆炸催化剂。
You call out to the remnants of the fallen!|你呼唤阵亡者残存的灵魂！
You hear a shout!|你听见一声呼喊！
You feel a rush of knowledge.|大量知识涌入你的脑海。
You feel a rush of antiknowledge.|你脑海中的知识骤然流失。
Your experience leads to an increase in your attributes!|你的历练让你获得了一次提升属性的机会。""".splitlines()))

TEXT.update(dict(line.split("|",1) for line in """It extends the wielder's berserk rage when killing foes.|击杀敌人时延长狂暴时间。
It massively reduces your stealth.|大幅削弱潜行能力。
It insulates you from electricity.|提高电击抗性。
It lets you see invisible.|可以看见隐形生物。
It lets you turn invisible.|可以进入隐形状态。
It grants you flight.|使你能够飞行。
It lets you blink.|使你能够闪现。
It protects you from confusion, rage, mesmerisation and fear.|使你免受混乱、狂怒、迷魂和恐惧影响。
It protects you from missiles.|可以抵御飞射物。
It increases your rate of health regeneration.|加快生命恢复。
It protects you from acid and corrosion.|可以抵御酸液和腐蚀。
It protects you from mutation.|降低发生变异的概率。
It may corrode you when you take damage.|受到伤害时可能遭受腐蚀。
It drains your maximum health when unequipped.|卸下时会削减生命上限。
It may slow you when you take damage.|受到伤害时可能陷入迟缓。
It will be destroyed if unequipped.|卸下时会被摧毁。
It increases damage dealt and taken.|提高造成和承受的伤害。
It increases your evasion after moving or waiting.|移动或等待后提高闪避。
It increases your rate of magic regeneration.|加快魔力恢复。
It increases the success rate of your magical spells.|提高施法成功率。
It may silence you when you take damage.|受到伤害时可能陷入沉默。
It inflicts you with a random bane when you equip it.|装备时会受到一种随机厄运。
It may inflict chaotic effects on those who attack you.|攻击你的人可能受到混沌效果影响。
It may inflict chaos on those you attack in melee.|近战攻击可能使目标受到混沌效果影响。
It is too large for you to wield.|这件武器太大，你无法持用。
It is a fabulous contraption, custom-made by your own hands.|这是你亲手定制的精巧装置。
It sometimes fires a blinding ray at enemies whose attacks you dodge.|闪避攻击时，有时会向攻击者发射致盲射线。
It may teleport you next to monsters.|可能将你传送到怪物旁边。
It reduces the accuracy of all your attacks.|降低所有攻击的命中率。
It causes incoming damage to be divided between your reserves of health and magic.|受到的伤害由生命和魔力共同承担。
It allows you to gain divine favour quickly.|使你更快赢得神明的眷顾。
It improves your skill with shapeshifting (+5).|变形术技能提高 5 级。
It restores some MP whenever you drink a potion and also enhances your alchemy spells.|喝药时恢复部分魔力，并增强炼金法术。
It reduces the duration of hostile enchantments and decays magical contamination more quickly.|缩短敌方附魔的持续时间，加快魔法污染消退。
It cannot be found normally.|无法通过常规途径获得。
It has a curse placed upon it.|这件物品受到了诅咒。
It causes one to take an extra step when moving towards enemies, briefly stunning them if this results in an attack.|向敌人移动时多迈一步。若因此发动攻击，目标会短暂眩晕。
Original Equipment|初始装备
You have no need of identification.|没有需要鉴定的物品。
Inscribe with what?|要题写什么内容？
Replace inscription with what?|将题字替换为什么内容？
You have gained great experience. Select the skills to train.|你获得了大量经验。请选择要训练的技能。
You are no longer terrified.|你不再感到恐惧。
You are no longer mesmerised.|你不再受迷魂影响。
You have difficulty breathing.|你呼吸困难。
You have nothing to donate!|你没有可以捐献的东西！
You have already been granted divine vigour!|你已经获得了神赐活力！
You have exhausted your breath weapon. Slay more foes!|吐息次数已经用尽！击败更多敌人以恢复。
You have fewer than five cards, stack them anyway?|你的牌不足五张，仍要排列吗？
You have no room to wall jump there.|那里没有足够空间施展蹬墙跳。
You have collected all the runes! Now go and win!|所有符文已经集齐！去赢得胜利吧！
You pick up the Orb of Zot!|你拾起了佐特宝珠！
Zot can harm you no longer.|佐特再也无法伤害你了。
Now all you have to do is get back out of the dungeon!|现在只需带着宝珠离开地牢！
You've emptied out Pandemonium! Nothing left here but demons.|你已搜遍万魔殿！这里只剩下恶魔了。
Press } and ! to see all the gems you have collected.|按 } 再按 ! 查看所有已收集的宝石。
Enter Wizard Command (? - help):|输入巫师指令（按 ? 查看帮助）
Enter new experience level:|输入新的角色等级
You have reached level 27, the final one!|你已升至最高等级 27！
You feel resistant to poisons.|你获得了毒素抗性。
You feel less resistant to poisons.|你的毒素抗性下降了。
You feel insulated.|你获得了电击抗性。
You feel conductive.|你的身体变得容易导电。
You feel more energetic.|你感到精力更加充沛。
You feel less energetic.|你的精力有所下降。
You feel frail.|你感到身体虚弱。
You feel robust.|你感到身体强健。
You feel quick.|你感到动作变快了。
You feel sluggish.|你感到行动迟缓。
You feel powerful.|你感到充满力量。
You feel a little less reckless.|你不再那么鲁莽了。
You feel a strange sense of familiarity.|你感到一种奇怪的熟悉感。
You feel more vulnerable to harm.|你变得更容易受伤。
You feel less vulnerable to harm.|你不再那么容易受伤。
You feel a hidden potential growing inside you.|你感到体内的潜能正在增长。
You feel genetically stable.|你的基因变得稳定。
You feel genetically unstable.|你的基因变得不稳定。
You feel genetically immutable.|你的基因不再改变。""".splitlines()))

TEXT.update(dict(line.split("|",1) for line in """It causes slowness and exhaustion when equipped.|装备时会陷入迟缓和疲惫。
It interferes with translocations, delaying teleports.|干扰易位魔法，延迟传送。
It is only found in Nemelex Xobeh's deck of punishment.|只会出现在内梅莱克斯·佐贝的惩罚牌组中。
It is normally not part of any deck.|通常不属于任何牌组。
It protects you from poison.|提高毒素抗性。
It may make a loud noise when swung.|挥动时可能发出巨响。
It prevents spellcasting.|使你无法施法。
It prevents most forms of teleportation.|阻止大多数形式的传送。
It causes magical contamination when unequipped.|卸下时会造成魔法污染。
It is an ancient artefact.|这是一件古老的神器。
It is always destroyed on impact.|撞击时必定损毁。
It can be dug through.|可以挖穿。
It reflects blocked missile attacks.|反射被格挡的远程飞射物。
It is covered in frost.|表面覆盖着寒霜。
It sustains your strength, intelligence and dexterity.|使力量、智力和敏捷保持稳定。
It can be evoked for teleport control.|可唤起以控制传送。
It allows you to control your flight when levitating.|漂浮时可以控制飞行。
It allows you to eat raw meat even when not hungry.|即使不饿也可以吃生肉。
It protects your inventory from destruction.|保护背包中的物品免遭破坏。
It takes a long time for you to wield or remove held weapons.|你拿起或放下手中武器时需要很长时间。
It isn't safe to move backwards.|向后移动并不安全。
It simply wouldn't do to leave so soon after announcing yourself.|刚刚宣告自己的到来就匆忙离开，实在不合适。
Your magical essence is drained by the effort!|这次行动耗尽了你的魔力！
Your spectral weapon disappears.|你的幽魂武器消失了。
Your corpse armour falls away.|你的尸甲脱落了。
Your body is flooded with magical radiation.|魔法辐射充斥着你的身体。
Your inability to use magical devices prevents you from drawing on the full power of this staff in melee.|你无法使用魔法装置，因此近战时无法发挥这根法杖的全部威力。
Your servitor can be imbued with this spell.|你可以将这个法术传授给侍从。
Your servitor could be imbued with this spell if your spell success rate were higher.|提高施法成功率后，你就能将这个法术传授给侍从。
Your divine shield is renewed.|你的神圣护盾已恢复。
Your resistance to fire fades away.|你的临时火焰抗性消失了。
Your resistance to cold fades away.|你的临时寒冷抗性消失了。
Your resistance to electricity fades away.|你的临时电击抗性消失了。
Your resistance to physical damage fades away.|你对物理伤害的临时抗性消失了。
Your vision returns to normal.|你的视力恢复正常。
Your thirst for blood prevents you from unwielding your weapon!|嗜血的冲动让你无法放下手中武器！
Your reserves of magic are already full.|你的魔力已经充满。
Your magic returns to you!|你的魔力回来了！
Your icy armour cracks and falls away as you move.|移动时，你的冰甲碎裂脱落了。
Your breath weapon is enhanced in this form.|这种形态强化了你的吐息。
Your fleshless body is immune to poison, disease, and asphyxiation.|你的身体没有血肉，免疫毒素、疾病和窒息。
Your slaying and spellpower are decreased in confined spaces.|狭窄空间会削弱你的杀伤力和法术威力。
Your magical power and effects resist disruption.|你的魔力和魔法效果能抵抗干扰。
Your magical power grows resistant to disruption.|你的魔力开始能抵抗干扰。
Your magical power loses its resistance to disruption.|你的魔力失去了抵抗干扰的能力。
Your regeneration stops near monsters.|附近有怪物时，你会停止自然恢复生命。
Your body sometimes grows weak upon taking damage.|受到伤害时有时会虚弱。
Your body sometimes grows weak and slow upon taking damage.|受到伤害时有时会虚弱并减速。
Your first few attacks do less damage.|你最初几次攻击的伤害较低。
Your lower body turns into a snake tail.|你的下半身变成了蛇尾。
Do you want to DELETE that game and start a new one?|确定要删除该存档并开始新游戏吗？
Do you want to delete it?|确定要删除它吗？
Your current training target is|当前训练目标为
Your current base training target is|当前基础训练目标为
Your training target must be 27 or below!|训练目标不能超过 27 级！
You feel the exhaustion of battles past.|过往战斗积累的疲惫涌上心头。
You feel strangely conspicuous.|你感到自己格外显眼。
You feel more conspicuous.|你变得更加显眼了。
You feel more solid again.|你的身体重新变得凝实。""".splitlines()))

TEXT.update({'[Y]es or [N]o':'请选择确认或取消','[Y]es, [N]o, or [A]lways':'请选择确认、取消或始终允许','[Y]es or [n]o only, please.':'请按大写 Y 确认或小写 n 取消。','Which direction?':'请选择方向。','Enter note:':'请输入备注。','How many times?':'请输入次数。','Adjust which spell?':'要调整哪个法术的快捷键？','Adjust which ability?':'要调整哪项能力的快捷键？','Adjust to which letter?':'要改用哪个字母？','Bind which item?':'要绑定哪件物品？','Enter next level anyway?':'仍要进入下一层吗？'})
