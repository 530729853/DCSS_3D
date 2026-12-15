"""DCSS 0.35 equipment vocabulary. Keep raw search keys accessible via F3."""
import re
from wcwidth import wcswidth

def aliases():
    result={}
    for row in """
acid antimagic chaos concuss distort devious drain elec entangle flame freeze|酸液 反魔法 混沌 震荡 扭曲 诡诈 吸能 电击 缠绕 火焰 寒冰
heavy holy pain penet protect reap rebuke spect speed sunder valour vamp venom|沉重 神圣之怒 痛苦 穿透 防护 收割 反击 幽魂化 迅捷 破裂 英勇 吸血 毒液
air archery attunement rc+ command rcorr death dex+3 earth energy fire rf+ fly|风 弓术 调谐 抗寒 统御 抗腐蚀 死亡 敏捷+3 大地 能量 火焰 抗火 飞行
glass guile harm hurl ice infuse int+3 +inv light mayhem mesmerism parrying|玻璃 狡诈 伤害 投掷 寒冰 灌注 智力+3 隐形 光明 暴乱 催眠 招架
rpois ponderous rn+ ac+3 pyromania rampage reflect repulsion resonance sinv|抗毒 沉重 正能量 防护+3 纵火 横冲直撞 反射 排斥 共鸣 侦测隐形
shadows snipe spirit stardust stlth+ str+3 archmagi will+ *rage|暗影 狙击 灵盾 星尘 潜行 力量+3 大法师 意志 愤怒
atropa curare datura disjunct disperse poison silver|颠茄 箭毒 曼陀罗 离断 驱散 淬毒 白银
""".strip().splitlines():
        keys,values=row.split('|')
        result.update(zip(keys.split(),values.split(),strict=True))
    result.update({'foul flame':'邪焰','rc+ rf+':'抗寒抗火'})
    result.update({'artifact':'神器','in_shop':'商店','regen':'再生','wiz':'施法辅助','mr':'魔抗','magical':'魔法','magical staff':'魔法杖','relec':'电抗','chaotic':'混沌','blink':'闪现','+blink':'闪现'})
    for name,z in [('fire','火焰'),('cold','寒冷'),('poison','毒素'),('negative energy','负能量'),('magic','魔法'),('willpower','意志'),('electricity','电击'),('corrosion','腐蚀')]:
        result['resist '+name]=result[name+' resistance']=z+'抗性'
    return result

def variants(data):
    data.update({
        'This ancient artefact cannot be changed by magic or mundane means.':'这件古代神器无法通过魔法或常规手段改造。',
        'If you transformed using this talisman:':'用此护符变形后属性变化如下',
        'If you were wearing this ring:':'戴上这枚戒指后属性变化如下',
        'If you switch to wielding this weapon in your main hand:':'改用主手持握后属性变化如下',
        'Your inability to use magical devices prevents you from drawing on the full power of this staff in melee.':'你无法使用魔法装置，近战时不能发挥这根法杖的全部威力。',
        'It is always destroyed on impact.':'撞击时必定损毁。',
        'It is too large for you to wield.':'它太大了，你无法持用。',
        'You are unable to wield it.':'你无法持用它。',
    })
    # Lua in the engine database inserts character-dependent text before wrapping.
    for key,value in list(data.items()):
        if key.startswith('It is cumbersome to wear, and slightly impedes'):
            data[key.replace('slightly ','')]=value.replace('略微','')
        elif key.startswith('A small charm bearing the likeness'):
            data[key+', but be warned - creatures perceived this way will perceive you back.']=value+'注意，通过扩大视野看到的生物也能看到你。'
            data[key+' (but your own vision is already as long as possible).']=value.replace('视野扩大','视野已达上限，无法再扩大')
        elif key.startswith('A strange sea fossil'):
            data[key.replace(' to transform',' Causes the wearer\'s hands to transform')]='镶有鲍鱼壳和珍珠的化石。双手化作电鳗，攻击时有时会放出电弧，沿相连的目标传导。生命垂危时会释放更强的电流。'
        elif key.startswith('An intricate puzzlebox'):
            for phrase,ability in [('capable of wearing a cloak and barding','可穿披风和马铠'),('normally capable of wearing a cloak and barding (though your own diminutive size would prevent this)','通常可穿披风和马铠，但你体型太小，无法穿戴')]:
                data[key.replace('they are ,','they are '+phrase+',')]='谜盒使你化为斯芬克斯，'+ability+'。近战会唤起狂风，敌人周围的空格越多，伤害越高。更容易施放妖术，并无视敌人的部分意志。遇到新敌人时，你会忍不住出谜题。'
        elif key.startswith('The skin of some strange'):
            data[key.replace('The skin','The smelly skin')]='一张散发异味的奇兽毛皮，来自遥远的寒地，至今仍透着故乡的寒气。'
        elif key.startswith('A bronze chestpiece'):
            data[key.replace('stain of','stain that smells strongly of')]='精工青铜胸甲，宗教浮雕中央被一大片散发灰烬与盐气味的黑斑遮住。穿上它似乎是一种亵渎。'
        elif key.startswith('It inflicts extra damage on living creatures proportional'):
            for a in ('',' Trog prevents you from unleashing this effect.'):
                for b in ('',' Your inability to study Necromancy prevents you from drawing on the full power of this weapon.'):
                    data[key+a+b]=value+('特罗格阻止你触发此效果。' if a else '')+('你无法学习死灵术，不能发挥全部威力。' if b else '')
    for k,v in list(data.items()):
        if k.startswith('Transforms the wearer into a mighty'):
            base='An intricate carving, inlaid with dragon tooth and scale.'
            data[base+' '+k]=data[base]+v

STATS={'Spell refund chance':'施法返还概率','Enemy Willpower':'敌方意志','Vitrify chance':'玻璃化概率','Explosion chance':'爆炸概率','Explosion damage':'爆炸伤害','Base shooting star damage':'流星基础伤害','Mesmerism radius':'催眠半径'}
FIELDS=dict(pair.split('=') for pair in """
Skill=技能|Min=最低|Max=最高|Cur=当前|UC Base Dmg=徒手基础伤害|Regen=再生|MP Regen=魔力再生|Ensnare Chance=缠绕概率|Body Armour AC=身体护甲值|Bite Dmg=撕咬伤害|Devour Regen=吞噬回复|Blade Dmg=利刃伤害|Parry SH=招架格挡|# of Bees=蜂群数量|+Slay/Kill=每击杀增杀伤|Takedown Dmg=扑杀伤害|Howl Power=嚎叫威力|Spell Skill Boost=法术技能加成|Rust Breath Size=锈蚀吐息范围|Tendril targets=触须目标数|Petrify chance=石化概率|Bat Swarm Recharge=蝙蝠群充能|Daze Power=眩晕威力|Crystal HP=水晶生命|Charge heal=充能治疗|Elem skill=元素技能|Shed Tail HP=断尾生命|Distraction Stab Chance=分心刺杀概率|Cloud range=云雾范围|Cloud duration=云雾持续时间|Distill rate=蒸馏速率|Class=类别|Size=体型|Int=智力|Melee dmg=近战伤害|Bite speed=撕咬速度|Elec chance=放电概率|Aux chance=追加攻击概率|Will=意志|Stealth=潜行|Reach=攻击距离|Yes=是|No=否|Barding=马铠|Claws=利爪|Melee damage=近战伤害|Armour egos=护甲词缀|LoS=视野|Non-elemental magic skill=非元素魔法技能|SInv=侦测隐形|Melds=融入形态后失效|Anatomy=构造|Substance=物质|Blood=血液|Bones=骨骼|Hands=双手|Mutations Suppressed=受抑制的变异|Breath Dmg=吐息伤害|Blinkbolt Dmg=闪电突袭伤害|Quill Dmg=尖刺伤害|Contam Dmg=污染伤害|Frigid Wall Dmg=冰墙伤害|Watery Grave Dmg=水葬伤害|Flare Dmg=耀斑伤害|Jolt damage=电击伤害|Burstshroom damage=爆菇伤害|Glimmer Dmg=微光伤害|Surge Dmg=涌流伤害|AC=护甲|EV=闪避|SH=格挡|HP=生命|MP=魔力|Str=力量|Dex=敏捷|Slay=杀伤|Dmg=伤害|aut=时间单位
""".strip().split('|'))
FIELDS.update({'rF':'火抗','rC':'冰抗','rElec':'电抗','rPois':'毒抗','rN':'负抗','rCorr':'蚀抗','Body Armour':'身体护甲','Offhand':'副手','All Weapons and Armour':'所有武器和护甲','Nonliving':'非生物','Undead':'亡灵','Small':'小型','inf':'免疫','Airstrike':'空气打击','Flight':'飞行','Large':'大型','Giant':'巨型','Tiny':'微型','Medium':'中型','Living':'活物'})
FIELD=re.compile(r'(?<![A-Za-z])(?:'+'|'.join(map(re.escape,sorted(FIELDS,key=len,reverse=True)))+r')(?![A-Za-z])')

def stats(s,tr):
    m=re.fullmatch(r'Your (base )?skill:\s*([\d.]+?)\.?',s)
    if m:return ('基础' if m[1] else '当前')+'技能等级 '+m[2]
    m=re.fullmatch(r'Your skills are insufficient to deal any additional (.+) damage using this staff\.',s)
    types={'elec':'电击','fire':'火焰','cold':'寒冷','poison':'毒素','negative energy':'负能量','physical':'物理','magical':'魔法','irresistible':'不可抵抗的'}
    if m:return '技能不足，使用这根法杖无法造成额外的'+types.get(m[1],tr(m[1]))+'伤害。'
    m=re.fullmatch(r'At your current Evocations and (.+?) skills, it has a (\d+%) chance to deal up to (\d+) additional (.+?) damage(.*?)\.',s)
    if m:return f'按当前唤起与{tr(m[1])}技能，有 {m[2]} 概率额外造成至多 {m[3]} 点'+types.get(m[4],tr(m[4]))+'伤害'+('（飞行可抵抗）' if m[5] else '')+'。'
    m=re.fullmatch(r'Your spell failure would (increase|decrease) by up to (\d+%) \(press .!. for details\)\.',s)
    if m:return '施法失败率最多'+('增加' if m[1]=='increase' else '降低')+m[2]+'（按 ! 查看详情）。'
    label,_,value=s.partition(': ')
    if label in STATS:
        return STATS[label]+'：'+value.replace('(max ','（上限 ').replace(')','）').replace(' + 25% per MP spent','，每消耗 1 点魔力提高 25%')
    m=re.fullmatch(r'Shooting stars conjured: 1 \+ 1 per visible enemy, up to (\d+) \((\d+) at max skill\)',s)
    if m:return f'召唤流星：基础 1 颗，每个可见敌人再加 1 颗，最多 {m[1]} 颗（满级 {m[2]} 颗）。'
    if re.match(r'^(?:Min|Max|Cur)\s',s) or s.startswith('Skill ') or (':' in s and FIELD.match(s)):
        out=''
        for m in re.finditer(r'\S+(?: \S+)*',s):
            part=FIELD.sub(lambda a:FIELDS[a[0]],m[0])
            out+=' '*max(int(bool(out)),m.start()-wcswidth(out))+tr(part)
        return out
