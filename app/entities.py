"""DCSS 0.35 CLua visible map -> compact, typed render records."""
import base64,json,re
import held
from pathlib import Path
data=json.loads(Path(__file__).with_name('models.json').read_text('utf8'))
species={int(i):v for i,v in data['species'].items()}
classes={'Hand Weapons':')','Missiles':'(','Armour':'[','Wands':'/','Scrolls':'?',
         'Jewellery':'=','Potions':'!','Books':':','Magical Staves':'|','Gold':'$',
         'Miscellaneous':'}','Miscellany':'}','Corpses':'%','Orbs':'{','Gems':'$',
         'Runes':'}','Talismans':'|','Baubles':'|','Amulets':'"','Orbs of Power':'{',
         'Carrion':'%','Runes of Zot':'}','Ancient Gems':'$','Gizmo':'}'}
items=list(dict.fromkeys(data['items']+list(data['artefacts'])+list(classes)+['Unknown']))
clouds=data['clouds']+['mist']
features=data['features']
assert len(features)<=512-17*17
labels=json.loads(Path(__file__).with_name('names_zh.json').read_text('utf8'))
folded={k.casefold():v for k,v in labels.items()}
def label(name,ident=''):
    return labels.get(ident,labels.get(name,folded.get(name.casefold(),name)))
def actor_label(id):
    d=species[id]
    return label(d[0],d[-1])
def lua_table(var,names):
    return 'local '+var+'={}\n'+''.join('%s[%s]=%d\n'%(var,json.dumps(n.lower()),i) for i,n in enumerate(names))
# 4 base64 characters per cell. The 13 low bits identify the layer and definition.
wounds=('无伤','轻伤','中伤','重伤','伤势严重','濒死')
conditions={
 'asleep':'睡眠','sleeping':'睡眠','dormant':'休眠','unaware':'未察觉','wandering':'游荡',
 'confused':'混乱','poisoned':'中毒','very poisoned':'深度中毒','extremely poisoned':'剧毒',
 'lethally poisoned':'致命中毒','paralysed':'麻痹','paralyzed':'麻痹','petrified':'石化',
 'petrifying':'石化中','slowed':'减速','slow':'减速','fast':'加速','hasted':'加速',
 'berserk':'狂暴','mighty':'强力','strong':'强力','invisible':'隐形','summoned':'召唤物',
 'fleeing':'逃跑','frightened':'恐惧','caught':'被困','webbed':'蛛网束缚','netted':'被网住',
 'corroded':'腐蚀','weak':'虚弱','weakened':'虚弱','drained':'吸能','dazed':'眩晕',
 'silenced':'沉默','blind':'失明','distracted':'分心','constricted':'被缠绕','constricting you':'缠绕你',
 'resistant':'抗性增强','reflecting':'反射','charmed':'魅惑','inner flame':'内焰','on fire':'燃烧',
 'unable to see you':'看不见你','hasn\'t noticed you':'未察觉','sleepwalking':'梦游'}
conditions.update({
 'ablaze with memories':'记忆燃烧','about to teleport':'即将传送','afflicted by rimeblight':'霜疫','ally target':'友军目标',
 'anguished':'苦痛','bound in place':'定身','called by a tesseract':'超立方体召唤','chanting recall':'吟唱召回',
 'concentrated venom':'浓缩毒素','contaminated':'魔法污染','constricted by roots':'树根缠绕',
 'constricted by zombie hands':'尸手束缚','control wrested from you':'脱离控制','covered in liquid flames':'黏液火焰',
 'covered in magnetic dust':'磁尘覆盖','covered in terrible wounds':'遍体鳞伤','covering ground quickly':'快速移动',
 'covering ground slowly':'缓慢移动','crumbling away':'崩解','cursed with the promise of agony':'苦痛诅咒',
 'deflecting missiles':'偏转飞弹','diminished spells':'法术削弱','divinely shielded':'神盾','doubled in vigour':'活力倍增',
 'empowered by the touch of Beogh':'贝奥格强化','encased in ice':'冰封','entangled in a net':'被网住',
 'entangled in a web':'蛛网束缚','exposed':'暴露','feeble figment':'脆弱幻影','flame-wreathed':'火焰缠身',
 'fragile as glass':'易碎','frenzied and wild':'狂乱','fully charged':'已充能','grapneled':'被钩住',
 'heavily contaminated':'严重污染','heavily drained':'重度吸能','idealised':'理想化','incited by Gozag':'戈扎格煽动',
 'indifferent':'漠然','infested':'寄生','inspiring fear':'恐惧光环','interlaced with chaos':'混沌缠身',
 'lashing out in frustration':'暴怒反击','lightly drained':'轻度吸能','lost in madness':'疯狂','magic disrupted':'魔法干扰',
 'magic-sapped':'魔力耗损','marked with the sign of ruin':'毁灭印记','maybe fake':'疑似幻象','mesmerising':'催眠',
 'minion':'随从','missing a shadow':'失去影子','misshapen and mutated':'畸变','more vulnerable to fire':'易受火伤',
 'more vulnerable to poison':'易中毒','mute':'失语','not watching you':'未留意你','out of phase':'相位偏移',
 'paralysed with fear':'恐惧麻痹','partially charged':'部分充能','peaceful':'和平','petrifying slowly':'缓慢石化',
 'radiating silence':'沉默光环','radiating toxic energy':'毒性光环','ready to become your apostle':'可成为使徒',
 'ready to howl':'即将嚎叫','ready to sunder':'即将撕裂','reflecting blocked projectiles':'反射投射物',
 'reflecting injuries':'反伤','regenerating':'再生','retreating':'撤退','rolling':'滚动','sheltered from injuries':'伤害防护',
 'sick':'患病','skewered by barbs':'倒刺贯穿','slightly transparent':'半透明','softly glowing':'微光',
 'soul bound':'灵魂绑定','soul-gripped':'灵魂禁锢','soul-splintered':'灵魂分裂','spells empowered':'法术强化',
 'spells diminished':'法术削弱','stilling the winds':'止风','stampeding':'冲撞','strong-willed':'意志增强',
 'stupefied':'迟钝','target of orcish vengeance':'兽人复仇目标','targeted by your dimensional bullseye':'次元靶标',
 'tempered':'淬炼','touched by paradox':'悖论影响','unable to translocate':'禁止位移','unaffected by silence':'免疫沉默',
 'unrewarding':'无收益','untethered in space':'空间失锚','unusually agile':'敏捷增强','unusually resistant':'抗性增强',
 'unable to breathe':'窒息','damage-immune at range':'远程免伤','weak-willed':'意志削弱',
 'winding a clockwork bee':'发条蜂上弦','withering away':'枯萎','your guardian':'你的守卫',
 'low-tier stab':'可偷袭','high-tier stab':'可强力偷袭'})
for pronoun in ('its','his','her','their'):
    conditions['catching '+pronoun+' breath']='喘息'
    conditions['sharing '+pronoun+' pain']='分担痛苦'
for effect,text in zip(('a freezing vortex','acidic fog','chaotic energy','flames','fog','foul miasma',
                        'freezing clouds','mutagenic energy','negative energy','restless winds','thunder'),
                       ('冰霜旋涡','酸雾','混沌能量','火焰','雾气','瘴气','冰云','变异能量','负能量','狂风','雷霆')):
    conditions['surrounded by '+effect]=text+'环绕'
status_en={v:k for k,v in conditions.items()}
status_en.update(zip(wounds,('unhurt','lightly wounded','wounded','heavily wounded','severely wounded','almost dead')))
status_en['睡眠']='asleep'
condition_names=list(conditions.values())
assert len(condition_names)<300
LUA=held.lua(data['artefacts'])+lua_table('status_id',conditions)+lua_table('obj',items)+lua_table('fog',clouds)+lua_table('tile',features)+"""
local alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
local function enc(n)
 local i=n%64+1
 return alphabet:sub(i,i)
end
local function itemid(o)
 local name=o.name():lower()
 local kind=o.class():lower()
 local sub=(o.subtype(false) or ""):lower()
 local base=name:gsub("^%d+ ",""):gsub("^[+-]%d+ ",""):gsub("^the ","")
 local id=obj[base] or obj[base:gsub("s of "," of ")] or obj[sub] or obj[base:gsub(" of .*","")]
 if not id and kind=="jewellery" and name:find("amulet") then id=obj.amulets end
 return id or obj[kind] or obj.unknown
end
local worn_slots={"weapon","offhand","armour","helmet","cloak","gloves","boots","amulet","gizmo","talisman"}
local gods_seen={["No God"]=0,["no god"]=0,[""]=0}
local god_index=0
local previous=""
local page=0
function collect_scene()
 local parts={}
 local function emit(n)
  parts[#parts+1]=enc(math.floor(n/262144))..enc(math.floor(n/4096))..enc(math.floor(n/64))..enc(n)
 end
 local function add(x,y,id)
  emit(((y+8)*17+x+8)*8192+id)
 end
 local ok,held_id,style,aura=pcall(equipment)
 if ok then
  add(0,0,3300+held_id)
  add(0,0,3400+style)
  add(0,0,3600+aura)
 end
 -- Equipment metadata uses the position field as a slot index, not terrain.
 for i,name in ipairs(worn_slots) do
  local found,o=pcall(items.equipped_at,name)
  if found and o and type(o.slot)=="number" and o.slot>=0 and o.slot<52 then
   add(i-5,0,(o.is_melded and 3800 or 3700)+o.slot)
  end
 end
 -- Player-only counters. Extra fields must never invalidate the scene.
 local function stat(i,n)
  if type(n)=="number" and n>=0 then
   n=math.min(288,math.floor(n))
   add(n%17-8,math.floor(n/17)-8,3900+i)
  end
 end
 for i,key in ipairs({"num_runes","have_orb","flying","poison_survival","xl","poisoned"}) do
  local ok,v=pcall(you[key])
  if ok then
   if i==4 and type(v)=="number" then v=v<=0 end
   stat(i,type(v)=="boolean" and (v and 1 or 0) or v)
  end
 end
 pcall(function()
  local o=items.equipped_at("armour")
  local s=o and not o.is_melded and o.subtype(false) or ""
  stat(7,s:find("plate") and 1 or s:find("mail") and 2 or s:find("leather") and 3 or 0)
 end)
 pcall(function()
  local a,b,c,d,e,f=0,0,0,0,0,0
  for _,o in ipairs(items.inventory()) do
   local k=o.class():lower()
   if o.artefact then a=a+1 end
   if k:find("armour") or k:find("weapon") or k:find("jewellery") or k:find("staves") then b=b+1
   else c=c+(o.quantity or 1) end
   if k:find("potion") then d=d+o.quantity end
   if k:find("scroll") then e=e+o.quantity end
   if k:find("wand") then f=f+(tonumber(o.plus) or 0) end
  end
  for i,v in ipairs({a,b,c,d,e,f}) do stat(i+7,v) end
 end)
 pcall(function()
  local gold=you.gold()
  stat(14,gold%289)
  stat(15,math.floor(gold/289))
 end)
 for i,key in ipairs({"xl_progress","how_mutated","under_penance","confused","slowed","paralysed","caught"}) do
  local ok,v=pcall(you[key])
  if ok then
   if i==7 then v=v and 1 or 0 end
   stat(15+i,type(v)=="boolean" and (v and 1 or 0) or v)
  end
 end
 pcall(function()
  local god=you.god() or ""
  if not gods_seen[god] then god_index=god_index+1 gods_seen[god]=god_index end
  stat(23,gods_seen[god])
 end)
 pcall(function()
  local learned=0
  for _ in pairs(you.spells()) do learned=learned+1 end
  stat(24,learned)
 end)
 pcall(function()
  local whole=0
  for skill in ("Fighting|Short Blades|Long Blades|Axes|Maces & Flails|Polearms|Staves|Ranged Weapons|Throwing|Armour|Dodging|Shields|Stealth|Unarmed Combat|Spellcasting|Conjurations|Hexes|Summonings|Necromancy|Forgecraft|Translocations|Alchemy|Fire Magic|Ice Magic|Air Magic|Earth Magic|Invocations|Evocations|Shapeshifting"):gmatch("[^|]+") do
   whole=whole+math.floor(you.base_skill(skill))
  end
  stat(25,whole%289)
  stat(26,math.floor(whole/289))
 end)
 -- Use spare position codes for runs of identical visible terrain.
 local start,last,len=0,nil,0
 local function flush()
  if last then emit((289+last)*8192+start*16+len-1) end
 end
 local r=math.min(8,you.los())
 for y=-r,r do
  for x=-r,r do
   if you.see_cell(x,y) then
    local m=monster.get_monster_at(x,y)
    if m then
     local id=m:type()
     if m:attitude()~=0 or m:is_firewood() then id=id+1000 end
     add(x,y,id)
     if id<1000 then
      add(x,y,2000+m:damage_level())
      -- The same defensive grades and threat tier used on the v screen.
      add(x,y,3000+math.max(0,math.min(15,m:ac()))*16+math.max(0,math.min(15,m:ev())))
      local function grade(v) return math.max(0,math.min(4,1+v)) end
      add(x,y,2500+125*m:threat()+25*grade(m:res_fire())+5*grade(m:res_cold())+grade(m:res_poison()))
      for s in (m:status() or ""):gmatch("[^,]+") do
       local k=status_id[s:match("^%s*(.-)%s*$")]
       if k then add(x,y,2100+k) end
      end
     end
    end
    local stack=items.get_items_at(x,y)
    if stack and stack[1] then
     local ok,v=pcall(itemid,stack[1])
     add(x,y,4000+(ok and v or obj.unknown))
    end
    local c=view.cloud_at(x,y)
    if c then add(x,y,5000+(fog[c] or fog.mist)) end
    local f=view.feature_at(x,y)
    local pos=(y+8)*17+x+8
    if tile[f] and f~="unseen" then
     if tile[f]==last and pos==start+len and len<16 then len=len+1
     else flush() start,last,len=pos,tile[f],1 end
    end
    if tile[f] and (f:find("trap") or f=="web" or f=="shaft") then add(x,y,6000+tile[f]) end
   end
  end
 end
 flush()
 local str=table.concat(parts)
 local pages=math.max(1,math.ceil(#str/532))
 page=previous==str and ((page+1)%pages) or 0
 previous=str
 local part=str:sub(page*532+1,(page+1)*532)
 for i=1,#part,76 do crawl.mpr("ZOBJ"..part:sub(i,i+75).."|") end
 return page.."/"..pages.."/"..#parts
end
"""
def decode(rows,x,y):
    lines=re.split(r'ZVIEW\d+\|',' '.join(rows[21:]))[-2]
    raw=base64.b64decode(''.join(re.findall(r'ZOBJ([A-Za-z0-9+/]+)\|',lines)))
    for i in range(0,len(raw),3):
        pos,id=divmod(int.from_bytes(raw[i:i+3],'big'),8192)
        if pos>=289:
            start,length=divmod(id,16)
            yield (x+start%17-8,y+start//17-8),7000+(pos-289)*16+length
        else:
            yield (x+pos%17-8,y+pos//17-8),id

