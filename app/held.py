"""Visible equipment snapshot and cosmetic presets. No gameplay commands."""
from dataclasses import dataclass
import json
GROUPS={
 'knife':'dagger|short sword|quick blade|athame|blowgun',
 'sword':'rapier|falchion|long sword|scimitar|double sword|demon blade|eudemon blade',
 'great':'great sword|triple sword',
 'axe':"hand axe|war axe|broad axe|battleaxe|executioner's axe|executioners axe",
 'mace':'club|hammer|mace|morningstar|eveningstar|great mace|giant club|giant spiked club',
 'flail':'flail|dire flail',
 'pole':'spear|trident|demon trident|trishula|partisan|halberd|scythe|glaive|bardiche',
 'whip':'whip|demon whip|sacred scourge',
 'bow':'shortbow|orcbow|longbow',
 'cross':'arbalest|hand cannon|triple crossbow',
 'sling':'sling|greatsling',
 'staff':'staff|quarterstaff|lajatang'}
TYPES={n:k for k,names in GROUPS.items() for n in names.split('|')}
NAMES=['empty',*TYPES]
TWO=set('great sword|triple sword|battleaxe|executioner\'s axe|great mace|giant club|giant spiked club|dire flail|halberd|scythe|glaive|bardiche|shortbow|orcbow|longbow|arbalest|triple crossbow|quarterstaff|lajatang'.split('|'))
AURAS={'fire':'ff733c','ice':'7be5ff','venom':'99ee51','storm':'8d9fff','holy':'ffe191',
       'void':'d69dff','blood':'ff5179','ward':'68eacb','light':'c7dfff'}
WORDS={'fire':'flaming|flame|fire|searing','ice':'freezing|frost|cold|ice',
       'venom':'venom|poison|alchemy','storm':'electrocution|electricity|air',
       'holy':'holy wrath|holy|blessed','void':'distortion|chaos|draining|death|pain|conjuration',
       'blood':'vampiric|vampirism|vamp','ward':'protection|earth|resistance',
       'light':'speed|spectral|antimagic|heavy|vorpal|penetration|fairy'}
@dataclass(frozen=True)
class Gear:
    name:str='empty'
    shield:int=0
    aura:str=''
    quality:int=0
    relic:bool=False
    hands:int=0
    hidden:bool=False
    material:str=''
    @property
    def kind(self):return TYPES.get(self.name,'fist')
    @property
    def both(self):return not self.shield and (self.hands==2 or not self.hands and self.name in TWO)

def decode(codes):
    n,style,fx=codes.get(33,0),codes.get(34,0),codes.get(36,0)
    return Gear(NAMES[n],style%4,(['']+list(AURAS))[fx%10],fx//10,
                bool(style&16),style//4%4,bool(style&32),'bone' if style&64 else '')

def lua(artefacts):
    bases={name:i for i,name in enumerate(NAMES)}
    for name,path in artefacts.items():
        base=path.split('wpn_')[-1].replace('_',' ')
        if base in TYPES:bases.setdefault(name.lower(),NAMES.index(base))
    def table(d):return '{'+','.join('['+json.dumps(n)+']='+str(i) for n,i in d.items())+'}'
    terms=[(word,i) for i,s in enumerate(WORDS.values(),1) for word in s.split('|')]
    return 'local bases='+table(bases)+'\nlocal effects='+json.dumps(terms).replace('[','{').replace(']','}')+r'''
local function equipment()
 local a,b=items.equipped_at("weapon"),items.equipped_at("offhand")
 local shield,id,fx,quality,flags=0,0,0,0,0
 if b and not b.is_melded then
  local s=b.name():lower()
  if s:find("buckler") then shield=1
  elseif s:find("tower shield") or s:find("bulwark") then shield=3
  elseif s:find("shield") then shield=2 end
 end
 local form=(you.transform() or ""):lower():gsub(" form$","")
 if (a and a.is_melded) or form=="dragon" or form=="serpent" or form=="bat" or form=="mist" or form=="blade hands" or form=="spider" then
  flags=32
 elseif a then
  local s=a.name():lower()
  local sub=(a.subtype(false) or ""):lower()
  local clean=s:gsub("^[+-]%d+ ",""):gsub("^the ","")
  id=bases[sub] or bases[clean] or bases[clean:gsub(" of .*","")] or 0
  if a.class():lower():find("stave") or s:find("staff of ") then id=bases.staff end
  flags=(tonumber(a.hands) or 0)*4+(a.artefact and 16 or 0)
  quality=math.min(9,math.max(0,tonumber(a.plus) or 0))
  for _,pair in ipairs(effects) do
   if (" "..s.." "):find("%f[%a]"..pair[1].."%f[%A]") then fx=pair[2] break end
  end
  if s:find("bone") or s:find("ivory") then flags=flags+64 end
  if a.artefact and fx==0 then
   if s:find("firestarter") or s:find("cerebov") then fx=1
   elseif s:find("fimbulwinter") then fx=2
   elseif s:find("snakebite") or s:find("olgreb") then fx=3
   elseif s:find("arc blade") or s:find("storm bow") then fx=4
   elseif s:find("brilliance") or s:find("eos") then fx=5
   elseif s:find("leech") or s:find("vampire") then fx=7 end
  end
 end
 return id,flags+shield,quality*10+fx
end
'''
