"""Translate whole DCSS inventory paragraphs before fitting them to the console."""
import json,re
from pathlib import Path
from functools import lru_cache
from wcwidth import wcswidth
import front,menu_zh,equipment_zh,pages_zh

@lru_cache(maxsize=1)
def descriptions():
    data=json.loads(Path(__file__).with_name('descriptions_zh.json').read_text('utf8'))
    data.update(menu_zh.data['brands'])
    data.update({
        'It is utterly useless to Djinn.':'对巨灵完全无用。',
        'Only large creatures are capable of throwing it.':'只有大型生物才能投掷。',
        'Unfortunately, it is too long and awkward for you to use.':'它对你来说过于笨长，无法使用。',
        'Its vellum smells faintly of dirt and decay.':'羊皮纸散发出淡淡的泥土与腐朽气味。',
        'Its desiccated pages smell faintly of sulphur.':'干枯的书页散发着淡淡的硫黄味。',
        'It smells distressingly musty.':'它散发着令人不适的霉味。',
        'Trog prevents you from unleashing this effect.':'特罗格阻止你触发此效果。',
        'Transforms the wearer into a mighty dragon. The wearer retains their innate colour, becomes resistant to poison, and their breath weapon\'s power and recharge rate are greatly increased.':'化为巨龙，保留原有颜色，获得毒素抗性。吐息威力和恢复速度大幅提高。',
        'Transforms the wearer into a mighty golden dragon. The wearer becomes resistant to fire, cold, and poison, and gains a powerful breath attack that inflicts all three types of damage at once, but only recharges as you gain XP.':'化为金龙，获得火焰、寒冷和毒素抗性。吐息同时造成这三种伤害，只能通过获得经验恢复。',
    })
    data.update({
        'Wearing a shield would reduce your attack speed with this weapon.':'装备盾牌会降低使用此武器时的攻击速度。',
        'It is cumbersome to wear, and slightly impedes the evasion, spellcasting ability, and attack speed of the wearer. These penalties are reduced by the wearer\'s Shields skill and Strength; mastering Shields eliminates penalties.':'装备后会略微降低闪避、施法能力和攻击速度。力量与盾牌技能可减轻这些惩罚，盾牌技能满级后可完全消除。',
        "Reading this right now will have no effect: you don't currently have any unidentified items.":'现在阅读不会生效，因为你没有未鉴定的物品。',
    })
    data.update({
        'Once activated, this device is rendered temporarily inert. However, it recharges as you gain experience.':'使用后会暂时失效，获得经验可为它充能。',
        'Additional devices of the same type can be combined with it to improve the rate at which it recharges.':'合并同类装置可加快充能。',
        'Increasing your evocations skill will improve the rate at which it recharges.':'提高唤起技能可加快充能。',
        'However, it recharges as you gain experience.':'获得经验可为它充能。',
    })
    equipment_zh.variants(data)
    return data

QUOTES={
    'While we were at grips':'“当我们与这支大军交锋时，敌人手持可怕的黑曜石阔剑，许多强壮的战士似乎决意要俘获一匹马。\n他们猛烈进攻，抓住了一匹训练有素的母马。骑手佩德罗与另外三人并肩冲锋、彼此照应，\n有人却抓住了他的长矛，使他无法施展……”',
    'Lizzie Borden':'“莉齐·博登拿起斧头，朝母亲砍了四十下。\n看清自己做了什么，又朝父亲砍了四十一下。”\n——流行跳绳童谣，1893 年后',
    'Eiris sazun':'“从前有一群女子，时而坐在这里，时而坐在那里。\n有人绑紧绳索，有人阻挡军队，有人解开镣铐。\n挣脱束缚，逃离敌人！”\n——《梅泽堡咒语》第一首',

    'Who was the first':'“谁最先铸出那致命的锋刃？他野蛮的灵魂定是由粗钢铸成……”\n——提布卢斯《哀歌》第一卷第十一首，约公元前 25 年',
    'Nought can Deform':'“世上没有什么比铁甲的束缚更能扭曲人的形体。”\n——威廉·布莱克《天真之预兆》，1803 年',
    'Let who will boast':'“任谁去夸耀战场上的勇气吧，我的盾牌给不了我多少庇护。\n我们该听从天性，而非荣誉。于是我扔下无用的盾牌，靠机敏地逃跑，\n从坟墓边救回了勇气救不了的性命。一面更好的小盾，我很快就能再得……”',
    'A ring of gold':'“一枚金戒指，一只乳白的鸽子，是送给你的好礼物。\n再送你心爱的人一条麻绳，好让他挂在树上。”\n——奥斯卡·王尔德《歌谣》，1881 年',
    'This, what is it':'“它本身究竟是什么？它的本质、材料、用途、形式和成因是什么？\n它在世间有何作用，又能存续多久？对眼前的一切，你都应这样审视。”\n——马可·奥勒留《沉思录》第八卷',
    '[The principle of selection]':'“选择的原则就是魔法师的魔杖，凭借它，所想的任何形态都能活过来。”\n——威廉·尤厄特《绵羊》，1837 年',
    'But if when you say':'“但若你所说的威士忌，是谈话的润滑剂，是哲人的美酒，\n是朋友欢聚时让心中有歌、唇边有笑、眼里洋溢满足的饮品……\n那我自然赞成。”——诺亚·斯韦特，1952 年',
}
ACTIONS={'(u)nwield':'放下','(w)ield':'持用','(w)ear':'穿上','(t)ake off':'脱下',
         '(p)ut on':'戴上','(r)emove':'取下','(q)uaff':'饮用','(r)ead':'阅读','(q)uiver':'设为快捷',
         'qui(v)er':'设为快捷','e(v)oke':'唤起','(e)voke':'唤起','(d)rop':'丢弃','(=)adjust':'改键',
         '(s)kill target':'技能目标','(i)nscribe':'题字','(f)ire':'发射','(t)hrow':'投掷',
         '(e)quip':'装备','(u)nequip':'卸下','(m)emorise':'记忆','(a)ctivate':'激活',
         '(a)bandon':'放弃','(t)ransform':'变形'}
TAGS={'inventory':'背包','body armour':'身体护甲','body armor':'身体护甲','offhand armour':'副手护甲',
      'offhand armor':'副手护甲','auxiliary armor':'辅助护甲','auxiliary armour':'辅助护甲',
      'shield':'盾牌','one-handed':'单手','two-handed':'双手','melee weapon':'近战武器',
      'ranged weapon':'远程武器','equipped':'已装备','melee':'近战','ranged':'远程',
      'emergency_item':'应急物品','good_item':'有益物品','bad_item':'有害物品','dangerous_item':'危险物品',
      'useless_item':'无用物品','artefact':'神器','ego':'特殊词缀','throwable':'可投掷','throwing':'投掷'}
ATTR={'AC':'护甲','EV':'闪避','SH':'格挡','attack delay':'攻击耗时','accuracy':'命中',
      'damage rating':'伤害评级','Str':'力量','Dex':'敏捷','Int':'智力','Skill':'技能',
      'MP':'魔力','HP':'生命','Strength':'力量','Intelligence':'智力','Dexterity':'敏捷'}
TAGS.update({'branded':'特殊词缀','missile':'投掷物','missiles':'投掷物','poison':'毒素','poisoned':'淬毒','curare':'箭毒','silver':'白银','heavy':'沉重','flame':'火焰','freeze':'寒冰','elec':'电击','drain':'汲取','distort':'扭曲','holy':'神圣','chaos':'混沌','vamp':'吸血','venom':'毒液','enchanted':'已附魔','identified':'已鉴定','unidentified':'未鉴定','unbranded':'无词缀','wearable':'可穿戴','quivered':'已设快捷','armour':'护甲','weapon':'武器','jewelry':'首饰','jewellery':'首饰'})
TAGS.update(equipment_zh.aliases())
TAGS.update({'evoker':'唤起物','misc':'杂物','spellbook':'法术书','book':'书籍'})
for slot,name in [('helmet','头部'),('head','头部'),('cloak','披风'),('boots','足部'),('gloves','手部'),('shield','盾牌'),('bardings','马铠'),('barding','马铠'),('hat','帽子'),('aux','辅助')]:
    TAGS[slot+' armour']=name+'护甲'
ATTR.update({'evasion':'闪避','strength':'力量','intelligence':'智力','dexterity':'敏捷','shielding':'格挡','health':'生命上限','magic capacity':'魔力上限','accuracy & damage with ranged weapons and melee':'近战和远程命中与伤害','accuracy and damage with ranged weapons and melee':'近战和远程命中与伤害','spell failure':'施法失败率','stealth':'潜行','willpower':'意志'})
PLACES={**menu_zh.branches,'Lair of Beasts':'野兽巢穴','Ecumenical Temple':'万神殿','Realm of Zot':'佐特领域','Iron City of Dis':'迪斯铁城','Halls of Pandemonium':'万魔殿','Dungeon':'地牢','Vaults':'宝库','Slime Pits':'史莱姆坑','Elven Halls':'精灵大厅','Orcish Mines':'兽人矿坑'}
def provenance(s,tr):
    s=s.replace(' in a shop on level ',' on level ').replace(' in a shop in ',' in ').replace(' in a shop.','.')

    m=re.fullmatch(r'(You (?:took|found|bought|acquired|invented|subdued|stumbled upon|drew) .+?|Your wizardly powers created .+?|.+? gifted (?:it|them) to you)(?: (?:on level (\d+) of|in|on) (?:the )?(.+?))?\.?',s)
    if not m:return None
    source,level,place=m.groups()
    where=''
    if place:
        where='在'+(PLACES.get(place) or tr(place))+(f'第 {level} 层' if level else '')
    owner=re.fullmatch(r'You took (?:it|them) (?:off|from) (.+)',source)
    if owner:return f'你{where}从{tr(owner[1])}身上取得。'
    gift=re.fullmatch(r'(.+) gifted (?:it|them) to you',source)
    if gift:return where+'获'+menu_zh.gods.get(gift[1],tr(gift[1]))+'赐予。'
    for prefix,action in [('You found','发现'),('You bought','从商店购得'),('You acquired','获得'),('You invented','亲手制作'),('You subdued','收服'),('You stumbled upon','偶然发现'),('Your wizardly powers created','用巫师能力创造')]:
        if source.startswith(prefix):return '你'+where+action+'了这件物品。'

def training(s):
    m=re.fullmatch(r'At (?:(?:current training \((\d+%)\))|(?:(\d+%) training)|(?:a training level of (\d+%))) you (?:would )?reach ([\d.]+) in (about |the equivalent of )?(\d+(?:\.\d+)?) XLs?\.?',s)
    if not m:return None
    ratio=m[1] or m[2] or m[3]
    return f'按 {ratio} 的训练比例，练到 {m[4]} 级所需经验约相当于提升 {m[6]} 个角色等级。'

def mechanics(s,tr):
    if m:=re.fullmatch(r'Charges: (\d+)\. Once all charges have been used, this device is rendered temporarily inert\.',s):
        return f'剩余 {m[1]} 次，用尽后暂时失效。'
    if re.match(r'^Spells\s+Type\s+Level\s+Known',s):return '法术                            学派                    等级      已学'
    if m:=re.fullmatch(r'([a-zA-Z]) - (.+?)\s{2,}(.+?)\s+(\d+)\s+(yes|no)',s):
        return f'{m[1]} - {menu_zh.sub(m[2])}    {menu_zh.sub(m[3])}    {m[4]} 级    '+('已学' if m[5]=='yes' else '未学')
    prop=re.fullmatch(r'([^: ]+):\s+(It .+)',s)
    if prop:return mechanics(prop[2],tr)
    if (value:=equipment_zh.stats(s,tr)):return value
    s=' '.join(s.split())
    if (value:=training(s) or provenance(s,tr)):return value
    m=re.fullmatch(r'Your (.+?) would remain unchanged\.?',s)
    if m:return ATTR.get(m[1],tr(m[1]))+'保持不变。'
    m=re.fullmatch(r'It increases the power of your (.+?) spells\.',s)
    if m:return '增强'+({'magical':'所有','Summonings':'召唤'}.get(m[1]) or menu_zh.sub(m[1]))+'法术的威力。'
    m=re.fullmatch(r'It (protects you from|greatly protects you from|renders you almost immune to|makes you (?:very |extremely )?vulnerable to) (.+?)\.',s)
    if m:
        change={'protects you from':'提高','greatly protects you from':'大幅提高','renders you almost immune to':'几乎免疫','makes you vulnerable to':'降低','makes you very vulnerable to':'大幅降低','makes you extremely vulnerable to':'极大降低'}[m[1]]
        element={'poison':'毒素','cold':'寒冷','fire':'火焰','negative energy':'负能量','electricity':'电击','acid and corrosion':'酸液与腐蚀','mutation':'变异','missiles':'飞射物'}.get(m[2])
        if element:return change+element+('。' if change=='几乎免疫' else '抗性。')
    m=re.fullmatch(r'It has a (\S+) chance to be destroyed on impact\.',s)
    if m:return f'撞击时有 {m[1]} 的概率损毁。'
    m=re.fullmatch(r'You cannot currently reach ([\d.]+?)\.',s)
    if m:return f'目前无法达到 {m[1]} 级。'
    m=re.fullmatch(r'It berserks you when you make melee attacks \((\d+)% chance\)\.',s)
    if m:return f'近战攻击时有 {m[1]}% 的概率进入狂暴。'
    if s in descriptions():return descriptions()[s]
    m=re.fullmatch(r'Your (.+?) (slightly |significantly )?slows your attacks with this weapon by ([\d.]+?)\.?',s)
    if m:return f'你的{tr(m[1])}使这件武器的攻击耗时增加 {m[3]}。'
    m=re.fullmatch(r'It (greatly |slightly )?(increases|decreases) your willpower\.',s)
    if m:return {'greatly ':'大幅','slightly ':'略微',None:''}[m[1]]+('提高' if m[2]=='increases' else '降低')+'意志。'
    m=re.fullmatch(r'It makes you (much |slightly |far )?(more|less) stealthy\.',s)
    if m:return ('略微' if m[1]=='slightly ' else '大幅' if m[1] else '')+('增强' if m[2]=='more' else '削弱')+'潜行能力。'
    m=re.fullmatch(r'(.+) forbids the use of this item\.',s)
    if m:return menu_zh.gods.get(m[1],tr(m[1]))+'禁止使用这件物品。'
    m=re.fullmatch(r'Your (.+?) would (increase|decrease) by ([+\-\d.]+?)(?: \((.+?) -> (.+?)\))?\.?',s)
    if m:return ATTR.get(m[1],tr(m[1]))+('增加' if m[2]=='increase' else '减少')+f' {m[3]}'+(f'（{m[4]} → {m[5]}）' if m[4] else '')

    if s.startswith(('Stash search prefixes:', 'Menu/colouring prefixes:')):
        label,tags=s.split(':',1)
        search=label.startswith('Stash')
        keys=re.findall(r'\{([^}]+)\}',tags) if search else tags.split()
        values=[]
        for key in keys:
            k=re.sub(r'\barmor\b','armour',key,flags=re.I)
            label=TAGS.get(k.casefold())
            if not label:
                stat=re.fullmatch(r'(AC|SH|EV|Int|Dex|Str|MP|HP|Slay)([+-]\d+)',k)
                label=(ATTR.get(stat[1],'杀伤')+stat[2]) if stat else tr(k)
            values.append(label)
        return ('搜索分类：' if search else '菜单着色分类：')+' · '.join(dict.fromkeys(values))
    if '(=)adjust' in s or '(i)nscribe' in s:
        def action(m):
            token=m[0]
            return '['+re.search(r'\((.)\)',token)[1]+'] '+ACTIONS[token.lower()]
        return re.sub('|'.join(map(re.escape,ACTIONS)),action,s.rstrip('.').replace(', or ', '   ').replace(', ', '   '),flags=re.I)
    m=re.fullmatch(r'It is (?:a|an) (.*?) (potion|scroll)\.',s)
    if m:
        freq={'very common':'很常见','common':'常见','uncommon':'不常见','rare':'稀有','very rare':'很稀有','extremely rare':'极其稀有'}
        return tr(m[2])+'稀有度：'+freq.get(m[1],m[1])
    m=re.fullmatch(r'It affects your (.*?) \((.*?)\)\.',s)
    if m:return ATTR.get(m[1],tr(m[1]))+' '+m[2]
    m=re.match(r"Your (?:base )?skill: ([\d.]+); use \(s\) to set ([\d.]+) as a target for (.+)\.",s)
    if m:return f'当前技能等级 {m[1]}，按 [s] 将{tr(m[3])}的训练目标设为 {m[2]}。'
    m=re.fullmatch(r'(?:This weapon|It) falls into the \'(.+?)\' category\. (.*)',s)
    if m:s='武器类别：'+tr(m[1])+'。'+m[2]
    for pat,repl in (
        (r"(?:This weapon|This projectile)'s minimum attack delay \((.+?)\) is reached at skill level (.+?)\.",r'技能达到 \2 级时，攻击耗时降至最低值 \1。'),
        (r'It can be maximally enchanted to ([+-]\d+)\.',r'附魔上限为 \1。'),
        (r'Your (.*?) (slightly |significantly )?slows your attacks with this weapon\.',r'你的\1会减慢这件武器的攻击速度。'),
        (r'\((\d+) xp, (\d+) skp\)',r'（\1 经验值，\2 技能点）'),
        (r'It is (?:a|an) one-handed weapon\.',r'单手武器。'),
        (r'It is a two-handed weapon\.',r'双手武器。'),
        (r'It hits all enemies adjacent to the wielder, dealing less damage to those not targeted\.',r'攻击相邻的所有敌人，对非主目标伤害较低。'),
        (r'It has an extended reach(?: \(target with \[v\]\))?\.',r'攻击距离较远，可按 [v] 指定目标。'),
        (r'\(Hvy\)',r'（沉重）'),
        (r'It can be evoked to extend its reach\.',r'可唤起以延长攻击距离。'),
        (r'It is good for stabbing helpless or unaware enemies\.',r'适合刺杀无力反抗或未察觉你的敌人。'),
        (r'It is (?:especially|extremely) good for stabbing helpless or unaware enemies\.',r'特别适合刺杀无力反抗或未察觉你的敌人。'),
        (r'If you (take off|remove|unwield) this (?:armour|weapon|item|ring|amulet|jewellery|staff):',r'卸下后属性变化如下'),
        (r'If you (wear|put on|wield|equip|switch to wearing|switch to wielding) this (?:armour|weapon|item|ring|amulet|jewellery|staff):',r'装备后属性变化如下'),
        (r'Base armour rating:',r'基础护甲：'),(r'Base shield rating:',r'基础格挡：'),
        (r'Encumbrance rating:',r'妨碍值：'),(r'Max blocks/turn:',r'每回合最多格挡：'),
        (r'\(Ench\)',r'（附魔）'),(r'Base accuracy:',r'基础命中：'),(r'Base damage:',r'基础伤害：'),
        (r'Base attack delay:',r'基础攻击耗时：'),(r'Current attack delay:',r'当前攻击耗时：'),
        (r'Damage rating:',r'伤害评级：'),(r'Base ',r'基础值 '),(r' x ',r' × '),
        (r'Damage:',r'伤害：'),(r'Range:',r'射程：'),(r'Noise:',r'噪声：'),
        (r'Quiet',r'轻微'),(r'Silent',r'无声'),(r'Loud',r'响亮'),(r'Moderate',r'中等'),
        (r'It cannot be enchanted further\.',r'已无法继续附魔。'),
    ):s=re.sub(pat,repl,s)
    s=re.sub(r'\((Dex|Str|Int|Skill)\)',lambda m:'（'+ATTR[m[1]]+'）',s)
    return tr(s).removesuffix('.')

def wrap(text,width=90):
    if width<2:raise ValueError('Text area must fit a wide character')
    for part in text.splitlines():
        while wcswidth(part)>width:
            n=width
            while wcswidth(part[:n])>width:n-=1
            yield part[:n]
            part=part[n:]
        yield part

def item_name(text,tr):
    if m:=re.fullmatch(r"(.+?) of ([A-Z][^{}]+?) (\{.+\})",text):
        return tr(m[1])+'「'+m[2]+'」'+tr(m[3].replace('Bane','灾厄'))
    # Translate a known brand inside the first property slot, never a player inscription.
    text=re.sub(r'(\{)([a-z]+(?: [a-z]+)?)(?=,)',lambda m:'{'+TAGS.get(m[2],m[2]),text)
    text=text.removesuffix('.')
    if m:=re.fullmatch(r'(?:[Aa] )?(parchment|manual) of (.+?)( \(unknown\))?',text,re.I):
        return (menu_zh.sub(m[2])+'羊皮纸' if m[1].lower()=='parchment' else tr(m[2])+'技能手册')+('（未鉴定）' if m[3] else '')
    return tr(text)

def lookup(entry,tr):
    # Ego names are printed by describe.cc, separately from the database body.
    prefix=''
    m=re.match(r"^'([^']+)':\s*",entry)
    if m:
        prefix=tr(m[1]).strip(' （）')+'：'
        entry=entry[m.end():]
    prop=re.match(r'^([^:]{1,20}): (?=[A-Z])',entry)
    if prop:
        label=prop[1]
        entry=entry[prop.end():]
        name=TAGS.get(label.lower())
        prefix=name+'：' if name else ''
    if entry.startswith('A strange sea fossil'):
        entry=re.sub(r"Causes the wearer's .+? to transform","Causes the wearer's hands to transform",entry)
    if entry in descriptions():return prefix+descriptions()[entry]

def detail_rows(display,tr,shop=False):
    special=pages_zh.translate(display,tr)
    if special is not None:return special
    if any('Stash search prefixes:' in row for row in display) and not re.match(r'^\s*[A-Za-z$] - ',display[0]):shop=True
    if not shop and (not re.match(r'^\s*[A-Za-z$] - .+',display[0]) or not any(
            '(=)adjust' in s or '(i)nscribe' in s or 'Stash search prefixes:' in s for s in display)):
        return menu_zh.rows(display,tr)
    lines=[x.strip() for x in display]
    result=menu_zh.quote_rows(display)
    def put(i,end,text):
        parts=list(wrap(text))
        if len(parts)>end-i:return
        for j in range(i,end):result[j]=parts[j-i] if j-i<len(parts) else ''
    put(0,1,item_name(lines[0],tr) if shop else lines[0][:4]+item_name(lines[0][4:],tr))
    i=1
    while i<len(lines):
        if i in result or not lines[i] or lines[i].startswith('___'):
            i+=1
            continue
        # DCSS can wrap one database entry across several paragraphs.
        # Match it before processing separate stat rows, preserving row indices.
        entry=''
        matched=None
        for end in range(i,len(lines)):
            if not lines[end]:continue
            entry=(entry+' '+' '.join(lines[end].split())).strip()
            if (value:=lookup(entry,tr)):matched=(end+1,value)
        if not matched and lines[i].startswith(('At ','Your skills are insufficient','You took ','You bought ','You found ','You acquired ','You stumbled ','Your wizardly ','It increases the power')):
            entry=''
            for end in range(i,min(i+3,len(lines))):
                if not lines[end]:break
                entry=(entry+' '+lines[end]).strip()
                if entry.endswith('.') or entry.endswith((' XL',' XLs')):
                    matched=(end+1,mechanics(entry,tr))
                    break
        if matched:
            end,z=matched
            put(i,end,z)
            i=end
            continue
        j=i+1
        while j<len(lines) and lines[j] and not lines[j].startswith('___') and '(=)adjust' not in lines[j] and not lines[j].startswith('Menu/colouring'):j+=1
        text=' '.join(lines[i:j])
        quote=next((z for k,z in QUOTES.items() if text.lstrip('“"').startswith(k)),None)
        if quote:
            if text.startswith('“Eiris sazun'):
                j=next((n for n in range(j,len(lines)) if '(=)adjust' in lines[n] or '(i)nscribe' in lines[n]),j)
            put(i,j,quote)
        elif text.startswith(('“','"')):
            for n in range(i,j):result[n]=display[n].rstrip()
        elif '(=)adjust' in text and text.startswith('('):
            put(i,j,mechanics(text,tr))
        elif text.startswith(('Stash search','Menu/colouring','This weapon falls','It falls into')):
            put(i,j,mechanics(text,tr))
        else:
            n=i
            while n<j:
                if n+1<j and lines[n].startswith('At ') and (v:=training(lines[n]+' '+lines[n+1])):
                    put(n,n+2,v)
                    n+=2
                else:
                    put(n,n+1,mechanics(lines[n],tr))
                    n+=1
        i=j
    return result
