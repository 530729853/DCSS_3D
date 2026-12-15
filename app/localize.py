"""Display-only Chinese names for DCSS 3D. Never translate engine input or map cells."""
import re,json,feedback,encounter_zh,messages_zh
from pathlib import Path
from functools import lru_cache
import front,entities as ent
import ui_zh,event_zh,scroll_zh,action_zh,faith
from wcwidth import wcwidth,wcswidth

terms={k.casefold():v for k,v in front.words.items() if k}
terms.update(ent.folded)
terms.pop('?',None)
for key in ent.features:
    terms.setdefault(key.replace('_',' '),ent.label(key))
for name,zh in json.loads(Path(__file__).with_name('features_zh.json').read_text('utf8')).items():
    k=name.casefold()
    if ' altar of ' in k and '的' in zh:
        deity=k.partition(' altar of ')[2]
        if deity in faith.names and deity!='an unknown god':
            zh=faith.name(deity)+'的'+zh.partition('的')[2]
    terms[k]=zh
    terms[re.sub(r'^(?:an?|the|some) ','',k)]=zh
for n in list(ent.items)+[v[0] for v in ent.species.values()]:
    k=n.casefold()
    if k.startswith(('potion of ','scroll of ','ring of ','wand of ','amulet of ','book of ')):
        terms[k.replace(' of ','s of ',1)]=ent.label(n)
    if k.endswith(('s','sh','ch','x')):plural=k+'es'
    elif k.endswith('y') and k[-2] not in 'aeiou':plural=k[:-1]+'ies'
    else:plural=k+'s'
    terms.setdefault(plural,ent.label(n))
for key in ent.clouds:
    if key!='?':terms[key+' cloud']=ent.label(key)
terms.update({
 'you encounter':'你遇到了','you kill':'你击杀了','you destroy':'你摧毁了','you barely miss':'你险些击中',
 'you miss':'你没有击中','you hit':'你击中了','you attack':'你攻击了','you closely miss':'你差点击中',
 'you block':'你挡住了','you feel':'你感到','you pick up':'你捡起了','you drop':'你放下了',
 'you see here a':'这里有','you see here an':'这里有','you see here':'这里有',
 'there is':'这里有','here.':'。','there are':'这里有','you found':'你找到了','found':'发现',
 'it is wielding':'它手持','it is carrying':'它带着','is wielding':'手持','is wearing':'穿着',
 'misses you':'没有击中你','hits you':'击中了你','bites you':'咬了你','attacks you':'攻击了你',
 'closely misses you':'差点击中你','barely misses you':'险些击中你','shouts':'大喊一声','squeaks loudly':'大声吱叫',
 'comes into view':'出现在视野内','wakes up':'醒来了','falls asleep':'睡着了','dies':'死了',
 'asleep':'睡眠','sleeping':'睡眠','friendly':'友方','neutral':'中立','hostile':'敌对','ally':'盟友',
 'remembered':'记忆中','invisible':'隐形','wandering':'游荡','dormant':'休眠','unaware':'未察觉',
 'lightly wounded':'轻伤','moderately wounded':'受伤','heavily wounded':'重伤','severely wounded':'伤势严重',
 'almost dead':'濒死','unhurt':'无伤','confused':'混乱','poisoned':'中毒','summoned':'召唤物',
 'really walk onto that':'确定要踏入','really walk into that':'确定要进入','really step onto':'确定要踏上',
 'on the ground':'在地上','item':'物品','items':'物品','your inventory':'你的背包',
 'mundane':'普通','enchanted':'附魔','glowing':'发光的','runed':'刻有符文的','shiny':'闪亮的',
 'scroll':'卷轴','potion':'药水','ring':'戒指','amulet':'项链','wand':'魔杖','staff':'法杖',
 'book':'书籍','weapon':'武器','weapons':'武器','talisman':'变形护符','boots':'靴子','gloves':'手套',
 'of venom':'（毒液）','of flaming':'（火焰）','of freezing':'（寒冰）','of protection':'（防护）',
 'of draining':'（吸能）','of speed':'（迅捷）','of electrocution':'（电击）','of chaos':'（混沌）',
 'of holy wrath':'（神圣之怒）','of distortion':'（扭曲）','of pain':'（痛苦）','of vampirism':'（吸血）',
 'of heavy':'（沉重）','of penetration':'（穿透）','of accuracy':'（精准）','of spectral weapon':'（幽灵武器）',
 'quivered':'已备投掷','wielded':'手持','worn':'穿戴','identified':'已鉴定','unidentified':'未鉴定',
 'no target in view':'视野内没有目标','target':'目标','aim':'瞄准','press':'按键','more':'继续',
 'the exit is right here.':'出口就在这里。','you can turn back anytime.':'随时可以回头。',
 "but if you leave without the orb of zot, you'll be a failure.":'但未取得佐特宝珠就离开会输掉本局。',
 'you have a choice of weapons.':'请选择初始武器。','dungeon crawl':'标准冒险','dungeon':'地牢',
 'fighter':'战士','the fighter':'战士','you are now level':'你已升至等级','choose a stat to gain':'选择要提升的属性',
 'enter wizard command':'输入巫师指令','enter monster name (or mons spec)':'输入怪物名或生成参数',
 'create which feature':'生成哪种地形','for help':'查看帮助','wizard':'巫师','help':'帮助',
 'you feel stronger.':'你变强了。','you feel clever.':'你更聪明了。','you feel agile.':'你更敏捷了。',
 'please select your species.':'请选择种族。','please select your background.':'请选择职业。',
 'you have reached level':'你已升至等级','left/right/tab to switch category':'左右方向键或 Tab 切换分类',
 'you start resting.':'你开始休息。','the following items are here':'这里有以下物品',
 'a staircase leading out of the dungeon':'地牢出口','runed translucent door':'符文透明门',
 'an escape hatch in the floor':'下行逃生口','an escape hatch in the ceiling':'上行逃生口',
 'gold pieces':'金币','staves':'法杖','pairs of boots':'靴子','pairs of gloves':'手套',
})
# A legacy "a goblin" key would take precedence over "goblin rider".
for k in list(terms):
    if k.startswith(('a ','an ','the ')) and k.split(' ',1)[1] in terms and k not in ent.folded:
        del terms[k]
terms.update({'giant cockroach':'巨型蟑螂','labelled':'标记为','potion of':'药水·','scroll of':'卷轴·',
              'it was a potion of':'这是一瓶','really walk onto':'确定要踏入','you have':'你有',
              'it is a':'这是','it is an':'这是','ground':'地面','escape hatch':'逃生口'})
appearance=dict(zip(
    'black blue brown cyan green grey gray orange pink purple red white yellow copper golden silver bronze silvery emerald ivory jade ruby sapphire brass glass iron wooden bone shiny transparent cloudy dark glowing lumpy misty murky oily sedimented smoky viscous fizzy bubbling fuming metallic clear inky puce'.split(),
    '黑色 蓝色 棕色 青色 绿色 灰色 灰色 橙色 粉色 紫色 红色 白色 黄色 铜色 金色 银色 青铜 银白 翡翠 象牙 玉石 红宝石 蓝宝石 黄铜 玻璃 铁制 木制 骨制 闪亮 透明 浑浊 深色 发光 结块 雾状 混浊 油状 沉淀 烟雾状 黏稠 起泡 冒泡 冒烟 金属色 透明 墨色 紫褐色'.split()))
appearance.update({'bubbling':'冒泡','gluggy':'浓稠','glittering':'闪烁','silken':'丝质','twisted':'扭曲','knobbly':'多节','curved':'弯曲','tubular':'管状','tiny':'微型','large':'大型','slimy':'黏滑','rough':'粗糙','polished':'抛光','tarnished':'失去光泽的','sparkling':'闪光','thick':'浓厚','scintillating':'闪烁','distressingly':'异常','hazy':'朦胧','lurid':'鲜艳','metallic':'金属色','sizzling':'滋滋作响的','pungent':'刺鼻','bubbly':'起泡','swirly':'旋纹','jewelled':'镶宝石','granite':'花岗岩','opal':'蛋白石','coral':'珊瑚','cabochon':'凸圆宝石'})
for key,v in appearance.items():terms.setdefault(key,v)
for pair in """strength 力量
intelligence 智力
dexterity 敏捷
archery 弓术
attunement 调谐
cold resistance 抗寒
fire resistance 抗火
poison resistance 抗毒
corrosion resistance 抗腐蚀
command 统御
positive energy 正能量
see invisible 侦测隐形
invisibility 隐形
flying 飞行
willpower 意志
reflection 反射
repulsion 排斥
resistance 抗性
resonance 共鸣
rampaging 横冲直撞
spirit shield 灵盾
stealth 潜行
shadows 暗影
the archmagi 大法师
acid 酸液
antimagic 反魔法
concussion 震荡
devious 诡诈
entangling 缠绕
foul flame 邪焰
reaping 收割
rebuke 斥责
spectralising 幽魂化
sundering 破甲
valour 英勇
air 风
death 死亡
earth 大地
energy 能量
fire 火焰
glass 玻璃
guile 狡诈
harm 伤害
hurling 投掷
ice 寒冰
infusion 灌注
light 光明
mayhem 暴乱
mesmerism 催眠
parrying 招架
ponderousness 沉重
pyromania 纵火
sniping 狙击
stardust 星尘
wrath 愤怒""".splitlines():
    name,value=pair.rsplit(' ',1)
    terms['of '+name]='（'+value+'）'
terms.update({'atropa-tipped':'颠茄浸制','curare-tipped':'箭毒浸制','datura-tipped':'曼陀罗浸制',
              'heavy':'沉重的','spectral':'幽魂','vampiric':'吸血','antimagic':'反魔法','poisoned darts':'淬毒飞镖'})
terms.update({k.casefold():v for k,v in ui_zh.PHRASES.items()})
terms.update({'evocable items':'可唤起物品','scrolls':'卷轴','item slots':'物品栏位','confused':'混乱','silenced':'沉默','berserk':'狂暴'})
terms.update({k.casefold():v for k,v in event_zh.TEXT.items()})
terms.update({'of acid':'（酸液）','of concussion':'（震荡）','of distortion':'（扭曲）','of entropy':'（熵变）','of deviousness':'（诡诈）','of entangling':'（缠绕）','of foul flame':'（邪焰）','of pain':'（痛苦）','of penetration':'（穿透）','of reaping':'（收割）','of rebuke':'（反击）','of sundering':'（破裂）','of valour':'（英勇）','of vampirism':'（吸血）','partisan':'翼矛'})
# Longest phrases before individual words. Only match complete English words.
terms.update({k.casefold():v for k,v in action_zh.TERMS.items()})
terms.update({k.casefold():v for k,v in feedback.TERMS.items()})
_titles=encounter_zh.titles(terms)
terms.update(_titles)
_title_rx=re.compile(r'(?<![a-zA-Z])(?:'+'|'.join(map(re.escape,sorted(_titles,key=len,reverse=True)))+r')(?![a-zA-Z])',re.I|re.ASCII)

def encounter_list(m):
    # Translate whole titles before splitting lists (e.g. Fire and Steel).
    body=_title_rx.sub(lambda t:_titles[t[0].casefold()],m[1])
    body=re.sub(r',? and (?:an? |the )?', '和',body)
    body=re.sub(r', (?=an? |the |\d|[一-龥])','、',body)
    body=re.sub(r'(?<![a-zA-Z0-9+-])(\d+) (?=[a-zA-Z])',r'\1个',body)
    return '你遇到了'+body
rx=re.compile(r"(?<![a-zA-Z])(?:"+'|'.join(re.escape(k) for k in sorted(terms,key=len,reverse=True))+r")(?![a-zA-Z])",re.I|re.ASCII)
@lru_cache(maxsize=8192)
def translate(s):
    if not s or s.startswith(('(c) Copyright','http','www.')):return s
    if s in scroll_zh.TEXT:return scroll_zh.TEXT[s]
    if s.lower() in faith.names:return faith.name(s)
    if 'You encounter ' in s:
        s=re.sub(r'\bYou encounter ([^.!?\n]+)',encounter_list,s)
    s=feedback.prepare(messages_zh.prepare(s))
    s=faith.translate(s)
    if s.casefold() in terms:return terms[s.casefold()]
    s,labels=scroll_zh.prepare(s)
    s=action_zh.prepare(s)
    s=event_zh.prompts(ui_zh.prompts(s))
    s=re.sub(r'\b(?:a|an|the) (?=[+-]\d)', '',s,flags=re.I)
    s=re.sub(r'\bhits you with ([^.!?\n]+)',r'用\1击中了你',s)
    s=rx.sub(lambda m:terms[m[0].casefold()],s)
    s=re.sub(r'(?<![a-zA-Z])(?:[Tt]he|[Aa]n?|[Ss]ome) (?=[一-龥])','',s)
    s=re.sub(r'(?<=[一-龥。！，：]) +(?=[一-龥。！，：])','',s)
    s=re.sub(r'(?<=[一-龥]) +（','（',s)
    for i,label in enumerate(labels):s=s.replace(chr(0xe000+i),label)
    return re.sub(r'(?<=[一-龥）}])([.!?])',lambda m:{'.':'。','!':'！','?':'？'}[m[0]],s)
def message(s,hero):
    if not hero:return translate(s)
    # A one-letter player name must never split words or inventory shortcuts.
    name=re.escape(hero)
    s=re.sub(r'(?<!\w)'+name+r' the (?=[A-Z])',lambda m:hero+' · ',s)
    return hero.join(translate(part) for part in re.split(r'(?<!\w)'+name+r'(?!\w)',s)) if len(hero)>1 else translate(s)
def title(s):
    name,sep,role=s.partition(' the ')
    if not sep:return s
    title,_,suffix=role.partition(' (')
    label=action_zh.TITLES.get(title) or translate(title)
    if title=='Covere':label='披甲者'
    return name+' · '+label+(' ('+translate(suffix) if suffix else '')
def clip(s,n):
    size=0
    for i,c in enumerate(s):
        size+=max(0,wcwidth(c))
        if size>n:return s[:i]
    return s
def row(buffer,zh,skip=0,hero=''):
    if not zh:return front.row(buffer,90,False)
    line=''.join(buffer[i].data for i in range(90))
    out=[];last=None
    def emit(i,s):
        nonlocal last
        style=front.fmt(buffer[i])
        if style!=last:out.append(style);last=style
        out.append(s)
    i=0
    for m in re.finditer(r'\S(?:.*?\S)?(?= {2,}| *$)',line[skip:]):
        a,b=skip+m.start(),skip+m.end()
        text=m[0]
        if not re.search('[a-zA-Z]{2}',text) or re.fullmatch(r'[#.@/+~0-9a-zA-Z]+',text) and any(c in text for c in '#@~'):continue
        if text.startswith('Enter your name:'):
            new='输入角色名：'.ljust(10)+text[16:]
        elif hero and text.startswith(hero+' the '):new=title(text)
        elif re.match(r'^[\w-]+, (?:Level|L\d|XL)',text):
            name,rest=text.split(',',1)
            new=name+','+translate(rest)
        elif hero and len(hero)>1 and re.match(re.escape(hero)+r'(?!\w)',text):new=hero+translate(text[len(hero):])
        else:new=translate(text)
        if new==text:continue
        while i<a:emit(i,buffer[i].data);i+=1
        limit=b
        while limit<len(line) and line[limit]==' ':limit+=1
        cap=limit-a-(1 if limit<len(line) else 0)
        if wcswidth(new)>cap:new=clip(new,cap-1)+'…'
        prefix=re.match(r'^(?:[\w*+%?!#] [+\-*] |[\w]\) )',text)
        if prefix and new.startswith(prefix[0]):
            for ch in prefix[0]:emit(i,ch);i+=1
            new=new[len(prefix[0]):]
        emit(i,new)
        i+=wcswidth(new)
        if i<b:emit(i,' '*(b-i));i=b
    while i<len(line):emit(i,buffer[i].data);i+=1
    return ''.join(out)

