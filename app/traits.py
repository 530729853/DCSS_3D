"""Chinese names, descriptions and native short labels for the 0.35 A menu."""
import json,re
from pathlib import Path
from wcwidth import wcswidth
from lobby import GOLD,AQUA,MUTED,PALE,RAIL,HOT
from localize import clip

DATA=json.loads(Path(__file__).with_name('traits_zh.json').read_text('utf8'))
CATEGORIES={'Anatomy':'身体构造','Substance':'身体材质','Blood':'血液','Bones':'骨骼','Hands':'手部'}
FIELDS={'Trigger chance':'触发概率','Base damage':'基础伤害','Damage':'伤害','Accuracy':'命中','Range':'范围','Attack speed':'攻击速度','Base delay':'基础耗时','Cooldown':'冷却时间'}
def normal(s):
    return re.sub(r'\s+',' ',s.replace(' will be able to ',' can ').replace(' will have ',' have ').replace(' will be ',' are ')).strip().lower()
INDEX={normal(t):k for k,(_,_,*labels) in DATA.items() for t in labels}
EXTRA={
'You are resistant to acid and immune to corrosive walls.':'抵抗强酸，免疫腐蚀墙。',
'Your amorphous body is immune to blinding, drowning, and ensnarement.':'无定形的身体免疫失明、溺水和缠缚。',
'Your melee attacks splash acid on your foes.':'近战会向敌人泼洒强酸。',
'You cast all spells with heavily decreased power.':'所有法术威力大幅下降。',
'Your melee attacks release spores that confuse breathing creatures.':'近战释放的孢子会使需要呼吸的生物混乱。',
'You become terrified and freeze when enemies are visible.':'看见敌人时会吓得无法动弹。',
'Damage taken is halved, but you are drained when taking damage.':'受到的伤害减半，但受伤时会衰竭。',
'You bleed smoke when taking damage.':'受伤时身体冒出烟雾。',
'You are invisible.':'处于隐形状态。',
'Your willpower is unshakeable.':'意志坚定，不可动摇。',
'Your attacks do half damage.':'攻击伤害减半。',
'Your spells are much less powerful.':'法术威力大幅降低。',
'You swim very quickly.':'游泳非常迅速。',
'You can devour living enemies to heal.':'可以吞噬活物恢复生命。',
'Your electrical attacks strike out in all directions at once.':'电击同时向各个方向释放。',
'You are incredibly evasive.':'极其擅长闪避。',
'You can turn into living lightning.':'可以化身闪电。',
'Your maw has eaten a hole through body armour, reducing its AC.':'巨口咬穿了躯干护甲，防护降低。',
'You glow with energy, making you easy to see.':'身体发光，很容易被发现。',
'Your attacks are very weak.':'攻击威力很低。',
'Damage taken is decreased by 1/3.':'受到的伤害降低三分之一。',
'Healing from kills is doubled.':'击杀提供的治疗翻倍。',
'You will endure the Crucible once your slaughter is complete.':'杀戮结束后将接受熔炉的考验。',
'You can occasionally transform into a swarm of bats.':'偶尔可以变为蝙蝠群。',
'You are very stealthy.':'极擅长潜行。',
'You can cast Ice magic more easily.':'冰系魔法更容易施放。',
'You regenerate HP and MP more quickly.':'生命和魔力恢复更快。',
'You can command nearby water to drown your enemies.':'可以操纵附近的水淹没敌人。',
'You can leap to fearful enemies and eviscerate them.':'可以扑向恐惧中的敌人并撕裂它们。',
'You have increased skill with all magical schools.':'所有魔法学派的技能提高。',
'Your melee attacks sometimes restore your MP.':'近战有时会恢复魔力。',
'You cannot cast spells above level 4.':'无法施放超过 4 级的法术。',
'Your melee attacks are very weak.':'近战攻击威力很低。',
'You can exhale clouds of rust.':'可以吐出锈蚀云。',
'You cover ground slowly.':'移动缓慢。',
'You manifest a globe of solar heat that you carry with you.':'身旁有一颗跟随你的炽热光球。',
'Your solar ember damages enemies next to it every second time you attack.':'每攻击两次，日焰就会伤害它身旁的敌人。',
'You heal your solar ember whenever you swap places with it.':'与日焰交换位置时会治疗它。',
'Your melee attacks sometimes make enemies vulnerable to fire.':'近战有时会让敌人畏火。',
'You can cast Fire magic much more easily.':'火系魔法更容易施放。',
'Your melee attacks may weaken breathing enemies.':'近战可能削弱需要呼吸的敌人。',
'Charging all four crystals gives a temporary defensive bonus.':'四颗晶体充满后获得临时防御加成。',
'Your skill with elemental magic is increased (+2).':'元素魔法技能提高 2 级。',
'Your skill with all non-elemental magic is decreased (-33%).':'所有非元素魔法技能降低 33%。',
'The crystaline parts of your body are vulnerable to deconstruction.':'身体的结晶部分容易被解构。',
'You have a higher chance of stabbing distracted enemies.':'更容易刺杀分心的敌人。',
'You are stealthy.':'擅长潜行。',
'You are immune to blinding.':'免疫失明。',
'Your spells take twice as long to cast.':'施法耗时翻倍。',
'You are immune to unholy pain and torment.':'折磨免疫    免疫不洁痛苦和折磨。',
'Potions cannot restore your health.':'药疗受阻    药水无法恢复生命。',
'You will be able to unleash your equipped armour.':'无形之体    可以驱使身上附着的防具攻击敌人。',
'Your tail will grow strong enough to constrict your foes.':'娜迦蛇尾    可以用尾巴束缚敌人。',
'One of the Four Winds will empower you as you Stampede.':'践踏冲锋    获得四风之一的祝福。',
'You will be able to hop long distances, but move slowly.':'蛙腿    跳跃距离增加，步行速度仍较慢。',
'You will be strongly in touch with the powers of death.':'死亡亲和    进一步提升死灵术威力。',
'You cannot be hasted, slowed, berserked, paralysed or teleported.':'无法加速、减速、狂暴、麻痹或传送。',
'You can dig through walls and to a lower floor.':'可以挖穿墙壁，也能向下挖到下一层。',
'You cannot wear most types of armour.':'无法穿戴大部分防具。',
'You are amphibious.':'能在水中和陆地上活动。',
'You can wear up to eight rings at the same time.':'最多同时佩戴八枚戒指。',
'You are too small for most types of armour.':'体型太小，无法穿戴大部分防具。',
'You are too large for most types of armour.':'体型太大，无法穿戴大部分防具。',
'You are very small and have problems with some larger weapons.':'体型很小，无法使用部分大型武器。',
'You are small and have problems with some larger weapons.':'体型较小，无法使用部分大型武器。',
'You cannot fit into any form of body armour or wear helmets.':'无法穿戴躯干护甲或头盔。',
'You have tentacles for arms and can constrict up to eight enemies at once.':'触手最多可以同时束缚八个敌人。',
'You are covered in sharp quills.':'全身覆盖尖刺。',
'Your quills sometimes injure those who attack you in melee.':'尖刺有时会刺伤近战攻击你的敌人。',
'Your auxiliary armour is melded.':'辅助防具已融入当前形态，暂时失效。',
'You are flying.':'正在飞行。','You cannot cast spells.':'无法施法。',
'You are rather mundane.':'暂时没有特殊天赋或变异。',
'You can walk on water.':'可以在水面行走。',
'You can walk on water until reaching land.':'抵达陆地前可在水面行走。',
'Your life essence is reduced to manifest your ancestor. (-10% HP)':'先祖显形使生命上限降低 10%。',
'You expend health (3 HP) to strengthen your wands.':'消耗 3 点生命强化魔杖。',
}
def lookup(title):
    key=re.sub(r'^(?:bane of (?:the )?)| (?:mutation|bane)$','',title.lower().strip())
    return {'no jewelry':'no jewellery'}.get(key,key)
def short(s):
    key=INDEX.get(normal(s))
    if s in EXTRA:return EXTRA[s]
    if not key:
        for t,k in INDEX.items():
            if t.endswith('+') and normal(s).startswith(t):
                key=k
                break
    if not key:
        m=re.search(r'(?:scales are hard|skin is tough).*AC \+(\d+)',s)
        if m:return '坚硬表皮    防护 +'+m[1]
        if 'tentacles for arms' in s:key='tentacles'
        elif 'armour is melded' in s:return '防具已融入当前形态，暂时失效。'
        else:return s
    name,body,*labels=DATA[key]
    if key=='horns':return name+'    '+['头上长着一对小角。','头上长着一对角。','头上长着一对大角。'][labels.index(s) if s in labels else 1]
    if key=='retaliatory headbutt':return name+'    敌人近战落空时，有机会用角反击。'
    stat=re.search(r'\(([^()]+)\)\.?$',s)
    bonus=''
    if stat:
        bonus=stat[1] if 'minimum' not in stat[1] else ''
        for token,cn in {'Apt':'资质','RMsl':'偏转飞弹','ER':'护甲妨碍','Faith':'虔诚加成','Stealth':'潜行','Speed':'移速','Slay':'杀戮','Str':'力量','Dex':'敏捷','Int':'智力','Acc':'命中','Will':'意志','SInv':'侦测隐形','Wiz':'施法辅助','MHP':'生命上限','HP':'生命','MP':'魔力','AC':'防护','EV':'闪避','SH':'格挡','XL':'等级','rElec':'电抗','rPois':'毒抗','rCorr':'抗腐蚀','rF':'火抗','rC':'寒抗','rN':'负能量抗性'}.items():
            bonus=bonus.replace(token,cn)
    return name+'    '+(bonus or body.split('。')[0]+'。')
def brief(s):
    m=re.fullmatch(r'(.+?)(?: (\d+))?',s.strip())
    if m and lookup(m[1]) in DATA:return DATA[lookup(m[1])][0]+(' '+m[2]+' 级' if m[2] else '')

def draw(d,lines,w,h,x,y,put,button):
    if d.root and 'Innate Abilities' in lines[0]:
        put(3,4,'天赋与变异    点选带字母的条目查看详细效果',GOLD)
        items=[r.strip() for r in lines[1:] if r.strip() and not re.match(r'^\s*(?:\(\)|\[\]):',r)]
        b=6 if len(items)<=h-7 else 5
        for row in items:
            m=re.match(r'([a-zA-Z0-9]) [+\-*] (.*)',row)
            s=m[2] if m else row
            status=''
            future=re.search(r'\] XL (\d+)$',s)
            if future:status='等级 '+future[1]+' 解锁';s=s[1:future.start()]
            elif s.startswith('('):status='已压制';s=s.strip('(')[:-1]
            elif s.startswith('['):status='暂时';s=s[1:].split(']')[0]
            label=s if getattr(d,'english',False) else short(s)
            if b>=h-1:break
            if m:
                hot=x+2<=d.pointer[0]<x+w-2 and d.pointer[1]==y+b
                d.hits.append((x+2,y+b,w-4,'item:'+m[1]))
                bg=HOT if hot else RAIL
                put(2,b,'  '+m[1],GOLD,bg,w-4)
                put(8,b,status or '生效中',MUTED if status else AQUA,bg,14)
                if wcswidth(label)>w-32:label=clip(label,w-34)+'…'
                put(22,b,label,PALE,bg,w-30)
                put(w-8,b,'详情',AQUA,bg,5)
            else:put(8,b,label,PALE)
            b+=2 if len(items)*2<=h-7 else 1
        return True
    if getattr(d,'english',False):return False
    title=lines[0].strip()
    level=re.search(r'\s*\(level ([\d/]+)\)',title,re.I)
    key=lookup(title[:level.start()] if level else title)
    if key not in DATA:return False
    name,body,*_=DATA[key]
    put(2,0,'人物  /  天赋与变异',GOLD,n=w-18)
    put(5,6,name+('     等级 '+level[1] if level else ''),GOLD)
    content=' '.join(t.strip() for t in lines[1:])
    category=re.search(r'Category:\s*(.*)',content)
    if category:
        cats=[word.strip() for group in re.findall(r'\[([^]]+)\]',category[1]) for word in group.split(',')]
        put(5,8,'分类    '+'、'.join(CATEGORIES.get(v,v) for v in cats),AQUA)
    for pattern,fmt in [(r'gain \+(\d+) EV','当前闪避和杀戮各提高 {} 点。'),(r'maximum bonus of ([\d.]+) AC','当前最多提高 {} 点防护。'),(r'maximum of (\d+) spells','当前最多连续强化 {} 次。')]:
        match=re.search(pattern,content)
        if match:body+=fmt.format(match[1])
    j=11
    while body:
        part=clip(body,w-12)
        put(5,j,part,PALE)
        body=body[len(part):]
        j+=1
    j+=2
    for line in lines[1:]:
        field,sep,value=line.strip().partition(':')
        if sep and field!='Category' and (field in FIELDS or re.match(r'^[+-]?\d',value.strip())):
            put(5,j,'  '+FIELDS.get(field,field),AQUA,RAIL,w-10)
            put(26,j,value.strip(),GOLD,RAIL,w-31)
            j+=2
    button(5,h-4,24,'\x1b','返回天赋列表 (Esc)')
    return True
