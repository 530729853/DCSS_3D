"""Original front-facing character silhouettes. Semicolons separate centred scanlines."""
import re
from functools import lru_cache
from hashlib import blake2s
import numpy as np
import entities as db
from plans import ART,e
RAW=r"""
eye .-===-.;.-#########-.;/##/-----\##\;(#(  (@)  )#);\##\_____/##/;'--#####--'
brain .-oOOo-.;.(oO#o##oO).;(O#oOo##oO#O);(o#O#ooOo#o#);'(@)--(@)';\|/;~ ~
skull _---_;/#####\;|@#^#@|;\#v#v#/;|iii|;'-'
ghost .--.;/++++\;|@  @|;/#\__/#\;_/##||##\_;/#/####\#\;~ /####\ ~;/##~##~\;~   ~
vortex . -===- .;/ .-*##-. \;(-*===##*--);'--.###.-';(==##=);'=#/;(#;~*
flame .  );(   /|;)\ /#(;/##\##\ );(##*##*#\;|#@++@##/;\#vvv##/;~===~
boulder .---.;_/###++\_;/##++#####\;|####/####|;\##/#++##/;'======'
tentacle .--.;.---.#\;(@)  |o|;/##/;_/#o/;__/o##/__/;~##o###o##~
octopus .----.;/###*###\;|#@###@#|;\/vvvv\/;_-##||||##-_;( /o/##\o\ );\_\| )(|/_/;~ ~ ~ ~
shell .----.;/##==##\;(@)(@)  |#/()#|;\##\__/##==##/;~##########==~;~~~~~~~~~~~~~
centipede \   /;\@v@/;-/###\-;<|+++|>;-|###|-;/#===#\__;\###=###=###>;^ ^ ^ ^
bee \ /;.___  V  ___./;(#++\(@@)/++#);'---(##)---';/|==|\;\##/;v
moth \  /;.___  \/  ___,;(#*##\@@/##*#);\###/##\###/;(#*/####\*#);\/  vv  \/
crab /\         /\;V#\ @---@ /#V;\#\#####/#/;.-/#######\-.;/ /#vvvvv#\ \;/\_/   \_/\
scorpion __;/##\;/\ |#| /\;V#\|#|/#V;/--(@@)--\;/--(##)--\;/--(##)--\
bird .-^-.;(@##\;<==\###\__;|####\\#\;\##===\##\;\###\ \#>;Y Y;^^ ^^
fish |\    .----.;|#\__/##+##@>;\##++#===##<;|#/~~\###/;|/    \/
bull \     /;\_____/;._/##\_/##\_.;|#@###@#|___;|##v##|####\_;(o---o)#####|;\##/~~\###/;|#|   |#|;===   ===
elephant __       __;/##\_____/##\;|##/#####\##|;|#|@#####@|#|;\_\#|||#/_/;(\##|||##/);\_//|||\\_/;|#|((_|#|;|#| \_/|#|;===    ===
bear .-.   .-.;(##---##);/##@###@##\;|##(o-o)##|;/##\___/##\;|###########|;|##|~~~~~|##|;///       ///
cat /\   /\;|#\_/#|;=(@^@)=; \_v_/___   /);/#######\ /#|;|#|~~~~|##|/;^^    ^^
frog (@)---(@);/##o-o##\;(<======= >);.-\#####/-.;\/|#| |#|\/;^^   ^^
croc /\_/\__/\____;______/@##/#######\______; <#========###########===>;vvvvvv\___/##\___/##/;^^^     ^^^
hydra _     _     _;<@)   (@)   (@>;v\#\   |#|   /#/v;\#\  |#|  /#/;\#\_|#|_/#/;_/#########\___;/###===######===>;///      \\\
dragon /\         /\;/##\  ^ ^  /##\;/##/#\/###\/#\##\;/##/##|@^@|##\##\;/#/###(v-v)###\#\;V   \##===##/   V;/##/+++\\##\___;|##\===/####===>;///     \\\
sphinx /\   .===.   /\;|#\ /##*##\ /#|;|#\|@#@|/#|;\##\_v_/##/;\#|###|#/;/##|===|##\;/###|###|###\;===       ===
cobra .---.;/#+*+#\;|#@#@#|;\#vv#/;\Y/;|#|;_./##\_.;(~==###==~)
lotus \ | /;<#\*/#>;\#####/;\|/;_/|\_;~~====~~
nettle /\;_/\|#|/\_;\#\|#/##/;^\/#|/^;\/##\//;\||/;/##\
oklob \ v v /;.-\___/-.;(#/vvv\#);(#| @ |#);\#\^^^/#/;'--|#|--';/##/;\\_|#|_//;~#####~
sapling .-v-v-.;(@vvv@);\___/;|#|;\#|/;/#\
treant \|/   \_/;\##\__/##/;_/#@##@#\_;##\###v###/##;/#|%%#%%|#\;v |%##%| v;/%%#%%\;// / \ \\
statue ___;[===];/###\;|+^+|;\_-_/;__|#|__;[##/+\##];|#|=#=|#|;|_|###|_|;/#####\;[=======];/=========\
idol |\/\|;<#@###@#>;|#^###^#|;\VvvvV/;[##*##];|##+##|;/#######\
zotstatue \ | /;___\*/___;\#/#\#/;|#o#o#|;[#######];/##|*|##\;|##|#|##|;[=======]
machine /\;.-[==]-.;_/##||##\_;(o)==(*)==(o);|##||##|;/==[]==\;===  ===
spire2 _*_;<+# +#>;\###/;|+|;|#|;|+|;[===];/#####\
slab ___;/###\_;|##++#|;|#+###|;[=====]
mangrove ___   ____;_(###\_/####)_;/##+########+##\;(~#####++######~);'--\%%%/---';|%%|;/%%% \;_/ / \ \_;~~ ~~~ ~~
evil_tree /\  (  /\;\#\ | /#/;_\##V##/_;/##@###@##\;\/|%v%|\/;|%#%|;/%%#%%\;~/ / \ \~
fountain2 *  |  *;\ | /;___\|/___;\~~~~~~~/;\===/;|#|;[=========];\#######/
dry \-------/;\===/;|#|;[=========];\#######/
bell .-.;/###\;|#*#|;/#####\;=========;o
plate ___;_/+*+\_;/======\;[========]
pit .--------.;/          \;\__________/
snare __  __;/\/\ /\/\;\/\/\/\/;/\/\/\/\;======= 
stairs _____;_|####|_;_|######|_;_|########|_;=============
hatch .--------.;/##|##|##/;[========]
cache (o)(o)(o);[=======];|#|#|#|#|;[=======]
cloud .--.     _;._( ~~ )_ ( ).;(  ~~ ~  ~~  );( ~~   ~~    );'~  ~~  ~~ '
sword /|;/#|;/#/;/#/;\/;--+--;/%;o
axe ___; /|##\;(#|###); \|##/;|%;|%;|%
mace _/\_;<####>;\##/;||;||;==
bow __;/#\;|# \;|#--->;|# /;\#/;~~
arrow /|;/#|;/;/;#/
boots _   _;|#| |#|;|#| |#|;|##\|##\;==== ====
gloves |iii|;_|###|;\####/;|###|;=====
cap .---.;/#####\;|--+--|;|#| |#|;\/ \/
armour //   \\;_/##\_/##\_;|##/###\##|;\/|#*#|\/;|===|;/#####\
cloak .--.;/####\;/#\__/#\;|##**##|;/#/##\#\;/##/##\##\
scroll .----.;(====o;|~*~|;|~~ |;o====)
ring .-*-.;/#+ +#\;|#   #|;\#+ +#/;'---'
pendant \     /;\   /;\ /;<+*>;\+/
wand *;_*/;/+;/#/;/%;/
staff .-*. ;(#*#);'-|';|;|;|;%
corpse .-.  ___;(@x)###\__;/###==###--;\___/~~
bones \   /;>X<;/   \
net .----.;/\/\/\;\/\/\/;'----'
horn2 /|;/##\__;|####==o;\##/;\/
fang .-vvvvv-.;/##/   \##\;(@#|   |#@);\##\___/##/;'--^^^^^--'
mutant ,_     ._.;(\__.-##/#\_;|#@##o##@##\__;(#/vvv\######=~;\#####===###/;_/##/    \##\_;^^^        ^^^
cage _.-^--._;/|#|#|#|#\;|/|/|\|\|;|#|#@#|#|;\|v|v|v|/;'-------'
toad .-o-o-.;_(++**###)_;(#*###o#+*##);'--\===/--';|##|;**/#\**
ballisto *   *;_o(@)o_;(@o@@@o@);(o@@o@@@o);'-.###.-';|##|;__/##\__
deathcap _/\_;.~/++\~.;(##*##*##);'--vvv--';(@ @);|##|;~===~
iceidol /\;/++\;<+@@+>;\vv/;_/#|\_;|+#|#+|;|/+++\\|;/#|#|#\;/++#+++#+\;[=========]
obelisk2 /\;/##\;|**|;|##|;|@@|;|vv|;_/##\_;[======]
helmet .-^-.;/##|##\;|@=|=@|;\#|#/
idolcap ___;[###];|@#@|;\#^#/;[---]
drake |\     /|;\#\_^_/#/;\@===@/;__|vvv|____/;/##########/;|##|---|##|;^^^   ^^^
iguana /\/\/\;___(@)###\_/^\___;<___###########===--;\==/##\___/##/;^^^    ^^^
basilisk \ /\\ /;\@##@/;__/#vv#\______;_/###########===--;/#/~~~~~~\#\;^^^      ^^^
longneck ___;(@#\;|#|;|#|;|#\______;|###########\____;\##______####====~;|#|    |#|;===    ===
needle /\;/#|;/#/;o;/ 
maul ___;/###\;[=====];|#|;|#|;|#|
trident | ^ |;| | |;\_|_/;|;|;|;%
pole /\;\/;|;|;|;|;%
tome __   __;/##\_/##\;|~#|*|#~|;|#~|+|~#|;|~~|*|~~|;===v===
band .----.;/ .--. \;| |  | |;\ '--' /;'----'
vial _;[=];||;/  \;|~~|;\__/
mantle ___;/o*o\;|###|;/|###|\;/##|##\;~~~~~~~
quiver /| /|;|/ |/;|  |;[====];|##|;|##|;\__/
smoke (  )  (_;_ ( ~)   )_;(  ~~   ~   );'~    ~  ~'
storm .--.  .;.(###_##).;~(##~####)~;~  / /  ~;/_/\;/
gas .o   .;_(~o~)_o;(o  ~~  o);(~o  o   ~);'~   ~~'
ember (    );)  )  (;(  /#(  )~;~\#*###/~;~~~*~~~
droplets .-~~-.;_(~~  ~)_;'~~~~~~~';/  /  /;/  /  /
"""
def glyphs(lines):
    rows=lines.split(';')
    width=max(map(len,rows))
    return e.sprite([row.center(width) for row in rows])
patterns={k:glyphs(s) for k,s in (l.split(' ',1) for l in RAW.splitlines() if l.strip())}
palette=dict(red='d95b4c',lightred='ff8059',green='74b24a',lightgreen='a6ed62',blue='578dde',
 lightblue='83bbff',yellow='facb57',magenta='be68d8',lightmagenta='eaa0fc',cyan='56bbbc',
 lightcyan='9ceded',lightgray='bdc9d5',lightgrey='bdc9d5',darkgray='877f77',white='ece8d9',brown='c08a50',
 etc_gold='edb647',etc_fire='ff742e',etc_magic='c786df',etc_ice='97e5ff',etc_electricity='96cfff',
 etc_earth='ce9358',etc_silver='c7d6e3',etc_tree='8cc059',etc_blood='c04444',etc_holy='fff2a6')
def colour(code):
    return np.array(list(bytes.fromhex(code)),float)
def seed(s):return int.from_bytes(blake2s(s.encode(),digest_size=4).digest(),'big')
def art(k):
    return patterns[k] if k in patterns else ART[k]

patterns.update({k:glyphs(s) for k,s in (l.split(' ',1) for l in r"""
turtle .------.;_/+/##\+#\__;/###/##\####(@>;\##====####/;^^     ^^
dragonman \    /;|\/##\/|;|@##@|;/#vv#\;_/#====#\_;/##|#*#|##\;V/#####\V;|#|=|#|___/;|#| |##=-';^^^ ^^^
scarab \   /;._\@_@/_ ;/##\|/##\;=/###*###\=;-\##|##/-;\/###\/;V
wormling \@ @/;\_/;.#~.;/##\###\____;\__#\######/;~~~~~~~~~
golem __;[#+#];|@#@|;___|=|___;[###/+\###];|##|#*#|##|;|__|===|__|;[#]|###|[#];[##] [##];[==] [==]
mummy .---.;/=====\;|@===@|;\===-/;_/====\_;<===/##|;|##\===/;/====|;|#| |#|;=== ===
centaur .--.;(@ @);/###\;|/+\|;/###\______;/##########\~;|##/----\##|;|#|     |#|;==      ==
naga /\;/@@\;\vv/;_/##\_;/#|##|#\;V\##/V;\#\;__/##/__;(~==###==~)
ash .*. ;/\/\/\;~#*#++#~;~====~
""".strip().splitlines())})
def humanoid(n,g,shape,flags,h):
    magic=bool(re.search('mag|wizard|priest|lich|witch|sorcer|shaman|mancer|warlock|hexer|acolyte|druid|conjurer|caster|invoker|annihilator',n))
    heavy='fighter' in flags or bool(re.search('guard|knight|warrior|sentinel|captain|warden|defender|champion|juggernaut',n))
    demon=g in '123456&' or bool(re.search('demon|devil|oni|fiend|minotaur|gargoyle',n))
    helm=[' .---. ',r' _/^\_ ',' .===. ',r' /^^^\ ',' _---_ ',r' /===\ '][h%6]
    if magic:helm='  /^\\  '
    if heavy:helm=' [=+=] '
    if 'unique' in flags or 'royal' in n or 'lord' in n:helm=' \\|*|/ '
    if demon:helm='\\_/^\\_/'
    face='|@---@|' if heavy else '(@ ^ @)'
    if g in 'goeK' or 'elf' in n:face='<@ ^ @>'
    if 'cyclops' in n or n=='polyphemus':face='(##@##)'
    if n in ('jeremiah','barachi'):face='(@)~(@)'
    if n=='vv':helm=' /+*+\\ '
    jaw=' \\v-v/ ' if demon or g in 'ogKT' else [' \\_-_/ ',' \\_=_/ ',' \\###/ ',' \\_o_/ '][h//9%4]
    if 'lich' in n or 'skeletal' in n:jaw=' |iii| '
    front=[helm,face,jaw]
    if n in ('two-headed ogre','ettin'):front=[r+' '+r for r in front]
    crest='*+xo=^<>~'[h//6%9]
    rows=front+['__/###\\__','/#|#'+crest+'#|#\\','|#|===|#|','V/#####\\V']
    rows+=[' /#|#|#\\ ','/##|#|##\\','=========' ] if magic else [' /##^##\\ ',' |#| |#| ',' === === ']
    width=max(map(len,rows))
    rows=[r.center(width) for r in rows]
    if 'winged' in shape:
        wing=[' /|','/#|','|#/','/#/','|#/','\\/ ','   ','   ','   ','   ']
        rows=[w+r+w[::-1].translate(str.maketrans('/\\','\\/')) for w,r in zip(wing,rows)]
    elif magic or 'archer' in n or heavy:
        side=[' ','*','o','|','|','|','|','|','|','|'] if magic else list('  (|(|(   ') if 'archer' in n else list('   /##\\|  ')
        rows=[a+' '+r for a,r in zip(side,rows)]
    return e.sprite(rows)

def family(n,g,s):
    base=dict(zip(('rat','goblin','orc','ribbon worm','kobold','jackal','bat','adder','frilled lizard','jelly','bombardier beetle','jumping spider'),'rgowKhbSlJBs'))
    if n in base:return '!'+base[n]
    for pat,key in RULES:
        if re.search(pat,n):return key
    if s.startswith('humanoid'):return 'person'
    return {'quadruped':'!h','quadruped_winged':'dragon','quadruped_tailless':'bear','bat':'!b','bird':'bird','orb':'orb','snake':'!S','fish':'fish','snail':'shell','spider':'!s','arachnid':'!s','insect':'!B','insect_winged':'bee','centipede':'centipede','fungus':'shroom','plant':'nettle','naga':'naga','centaur':'centaur','blob':'!J','misc':'octopus'}[s]

RULES=[
 ('^ice statue$','iceidol'),('obsidian statue','obelisk2'),('orange crystal statue','zotstatue'),
 ('^ballistomycete$','ballisto'),('deathcap|sleepcap','deathcap'),('^toadstool$|burstshroom','toad'),
 ('iguana|komodo','iguana'),('basilisk','basilisk'),('^seismosaurus$','longneck'),('drake$|wyvern','drake'),
 ('^vine stalker|fleshcrafter|undertaker|god wrath avatar|blizzard demon|hierophant|worldbinder','person'),
 ('orb guardian|polterguardian','golem'),('poltergeist|unseen horror','ghost'),('hypnotail','!l'),
 ('globe of annihilation|screaming refraction','gem'),('quicksilver elemental','vortex'),
 ('flesh cage','cage'),('putrid mouth|ancient zyme','fang'),('flesh$|curse toe','!J'),
 ('abomination|ugly thing|thrashing horror|chaos spawn','mutant'),('chonchon','skull'),
 ('^bush$','bush'),('^plant$','fern'),('briar','briar'),('withered plant','withered'),('oklob sapling','sapling'),('oklob','oklob'),
 ('demonic plant','evil_tree'),('lotus|flower','lotus'),('alderking|mangrove|animated tree|thorn hunter','treant'),
 ('vine|tentacle','tentacle'),('mushroom|ballistomycete$|fungus|toadstool|sleepcap|deathcap','shroom'),
 ('statue|roxanne|ushabti','statue'),('obelisk','obelisk'),('pillar','pillar'),('spire|turret','spire2'),('block of ice|barricade','slab'),
 ('nettle','nettle'),('hydra','hydra'),('turtle|mountainshell','turtle'),('frog|toad|ribbit','frog'),('rat$|quokka','!r'),
 ('elephant|hellephant|nellie','elephant'),('yak|catoblepas|apis|hog|swine|sheep','bull'),('crab','crab'),
 ('^felid|natasha','cat'),('alligator|crocodile','croc'),('lizard|iguana|komodo|basilisk|seismosaurus$','!l'),
 ('draconian|tiamat','dragonman'),('sphinx|hippogriff|manticore','sphinx'),('dragon|drake|lindwurm|wyvern','dragon'),
 ('spider|redback|tarantella|culicivora|broodmother','!s'),('scorpion','scorpion'),('centipede','centipede'),('scarab','scarab'),
 ('butterfly|moth','moth'),('^dart slug','wormling'),('worm|wurm|leech','!w'),('eel','fish'),('serpent|anaconda|python|cobra','cobra'),
 ('eye|ophan','eye'),('brain|telencephalon','brain'),('skull|murray','skull'),('walking .*tome','book'),
 ('golem|crystal guardian|mannequin|training dummy|platinum paragon|sentinel$','golem'),('mummy|khufu|menkaure','mummy'),
 ('ghost|wraith|phantom|phantasmal|spectre|shadow$|soul$|spectral thing|banshee','ghost'),
 ('maelstrom|vortex|twister|air elemental|wellspring|water elemental','vortex'),('foxfire|flame|fire elemental|inferno|orb of fire|ember|wisp','flame'),
 ('boulder$|earth elemental|iron elemental','boulder'),('prism|jade$','gem'),('egg$','pod'),('weapon|blade$','sword'),
 ('machine|mortar|cannon|dynamo|armoury|inspector','machine'),('walking alembic','flask'),('sawblade|tesseract','gear'),
 ('armour$','armour'),('scrap|debris','ash'),('zombie|simulacrum|erica|draugr|shadow puppet|spectator','person'),
 ('flesh|horror|abomination|kraken|octopode|starspawn|ugly thing|chaos spawn','octopus')]
def detail(a,h):
    # Alternate scales, coat, ribs and carapace. Preserve negative space and face.
    b=a.copy()
    y,x=np.indices(a.shape)
    b[(a==35)&((x*(h%3+1)+y*(h//5%4)+h%13)%(4+h%4)==0)]=b'+=o:~-^'[h//19%7]
    return b

@lru_cache(None)
def creature(id):
    name,g,s,size,tint,flags,ident=db.species[id]
    n=name.lower();h=seed(ident)
    k=family(n,g,s)
    a=humanoid(n,g,s,flags,h) if k=='person' else e.SPR[k] if k.startswith('!') else art(k)
    if k.startswith('!') and n in ('rat','goblin','orc','jackal','bat','adder','frilled lizard','kobold','jelly','jumping spider','ribbon worm','bombardier beetle'):
        return a,np.array(e.COLORS[k]),*e.SIZES[k],k
    if k=='statue' and n!='statue':
        a=a.copy();a[a==43]=64
    if 'unique' in flags and k not in ('person','eye','skull','orb'):
        a=np.vstack([e.sprite(['\\|*/'.center(a.shape[1])]),a])
    ht=dict(tiny=.26,little=.33,small=.42,medium=.53,large=.65,giant=.76)[size]
    ht=min(ht,{'bush':.34,'fern':.34,'withered':.32,'briar':.26,'!l':.36,'croc':.32,'!s':.38,'!r':.26,'shell':.34,'tentacle':.51,'shroom':.39,'lotus':.31}.get(k,.76))
    if k in ('oklob','statue','treant','dragon','hydra'):ht=max(ht,.58)
    wd=min(1.34,max(.32,ht*a.shape[1]/a.shape[0]))
    c=colour(palette.get(tint,['83bddd','d493ba','98c5aa','e2b265','c991df'][h%5]))
    if 'unique' in flags:c=c*[1.06,.94,1.02]
    if 'tailed' in s:c=c*[.97,1.08,.92]
    if k in ('bush','fern','nettle','treant'):c=colour('83c956')
    if k=='withered':c=colour('ad8954')
    return detail(a,h),c*(.94+.01*(h%14)),ht,wd,k

ITEM_RULES=[
 ('orbs of power','orb'),('carrion','corpse'),('gizmo','gear'),
 ('assassin centipede','centipede'),('player invis desc','ghost'),('arm orb|^orb$|^orb of zot','orb'),
 ('falchion|scimitar','sword'),('dagger|athame','needle'),('trident|trishula','trident'),('spear|glaive|partisan|lajatang','pole'),
 ('hammer|club','maul'),('^ring of','band'),('^book of','tome'),('^missiles$','quiver'),
 ('^orb of zot|^orbs$','orb'),('scroll|parchment','scroll'),('potion|phial|bottle','flask'),('amulet|pendant|necklace','pendant'),
 ('ring of|jewellery|finger','ring'),('book|codex|compendium|folio|manual|analects|memoranda|treatise|grimoire|encyclopedia|sojourn|necronomicon|great wizard|deck of','book'),
 ('wand|rod','wand'),('staff|staves','staff'),('talisman|bauble|charms','pod'),('gem|jewel','gem'),('gold','coin'),('rune','rune'),
 ('helmet|hat|cap$','cap'),('boots|barding','boots'),('gloves|gauntlet','gloves'),('cloak|scarf|robe|skin','cloak'),
 ('shield|buckler','shield'),('mail|scales|armour|plate|arm_|armours|body','armour'),
 ('skeleton|bones','bones'),('corpse','corpse'),('net$','net'),('stone$|rock$','boulder'),('boomerang','horn2'),
 ('bow|sling|arbalest|hand cannon','bow'),('missile|dart|javelin','arrow'),('axe|bardiche|halberd','axe'),
 ('flail|hammer|mace|club|whip|morningstar|scourge|eveningstar','mace'),('spear|trident|glaive|staff|scythe|partisan|trishula|lajatang','staff'),
 ('blade|sword|weapon|rapier|athame|dagger|wpn','sword'),('horn','horn2'),('mirror','shield'),('ziggurat','pyramid'),
 ('eggplant','lotus'),('spiders','pod'),('voucher','scroll'),('vane|tremor|tambourine','gear'),('damage','flame'),('detected item','gem')]
SYMBOLS=dict(zip(')[:!?$(|/="%}{',['sword','armour','book','flask','scroll','coin','arrow','staff','wand','ring','pendant','corpse','chest','orb']))
TONES=['d58a56','cd6688','83d6ab','8ebce2','c197ea','eee299','77d1db','e1b476']
def emblem(a,h):
    a=a.copy()
    if not a.shape[0]:return a
    ys,xs=np.where(np.isin(a,[35,42,43,64,126,111]))
    if len(xs):
        j=len(xs)//2
        a[ys[j],xs[j]]=b'*+xo:~^=!%$&<>?'[h%15]
    return a
@lru_cache(None)
def item(name):
    n=name.lower()
    base=db.data['artefacts'].get(n,'').replace('_',' ')
    key=SYMBOLS.get(name)
    if not key:
        key=next((k for pattern,k in ITEM_RULES if re.search(pattern,base or n)),'chest')
    h=seed(n)
    a=art(key)
    tone={'coin':'ffcf45','scroll':'e6ce94','bones':'ddd6c0','corpse':'a96b68','sword':'bccce6','armour':'9cb3c4','bow':'bb8051','axe':'aabfd5','staff':'c59661'}.get(key,TONES[h%8])
    if base:tone='f6c465'
    height=.32 if key in ('staff','sword','bow','axe','mace','wand') else .23
    if key in ('coin','ring','net','bones','corpse'):height=.15
    return emblem(detail(a,h),h),colour(tone)*(.92+.001*(h%157)),height,min(.62,max(.22,height*a.shape[1]/a.shape[0])),key

SPECIAL={
 'granite_statue':('statue','aca69f'),'metal_statue':('statue','91b5ca'),'orcish_idol':('idol','c3a266'),'zot_statue':('zotstatue','c78cfa'),
 'tree':('tree','77bb54'),'mangrove':('mangrove','75a75d'),'demonic_tree':('evil_tree','b65454'),'petrified_tree':('snag','afa79b'),
 'fountain_blue':('fountain2','69c4eb'),'fountain_sparkling':('fountain','a3ebed'),'dry_fountain':('dry','b39976'),
 'fountain_blood':('fountain2','dc5459'),'fountain_eyes':('eye','c485db'),'enter_shop':('stall','e7b35c'),'abandoned_shop':('gate','978267'),
 'trap_alarm':('bell','f4a747'),'trap_net':('net','c8a581'),'trap_pressure_plate':('plate','bd9764'),'shaft':('pit','917956'),
 'trap_zot':('zotstatue','de73ac'),'trap_archmage':('spire2','c388f3'),'trap_tyrant':('crown','ef9251'),'trap_harlequin':('gear','f084ae'),
 'trap_devourer':('oklob','d95847'),'trap_shadow':('ghost','8a82bb'),'trap_shadow_dormant':('ghost','696792'),
 'trap_teleport':('vortex','70bddf'),'trap_teleport_permanent':('vortex','a1e6df'),'trap_dispersal':('prism','de91df'),
 'trap_dispersal_inactive':('prism','958e92'),'trap_mechanical':('spike','bd956e'),'web':('web','ccdae7'),
 'cache_of_meat':('corpse','c77365'),'cache_of_fruit':('cache','c0d661'),'cache_of_baked_goods':('cache','e6ad54'),
 'runelight':('orb','75dadd'),'orb dais':('orb','e6bc64'),'stone_arch':('arch','c0ae92'),'spike_launcher':('machine','d97657'),
 'purified_mutation_catalyst':('flask','84f0bb'),'mould_patch':('shroom','8fcd80'),'ice_thorns':('shard','93deff'),
 'binding_sigil':('plate','ce79dc'),'malign_gateway':('rift','df73a8'),'passage of golubria':('rift','8caef7'),
 'teleporter':('vortex','62ddd1'),'transporter':('prism','72d0d1'),'transporter_landing':('plate','86ddd6'),
 'expired_portal':('arch','766d6e'),'explore_horizon':('rift','737c92'),'travel_trail':('plate','648e94'),
 'dragon_vein_air':('shard','bacaff'),'dragon_vein_earth':('shard','ca9a5a'),'dragon_vein_fire':('shard','f46e41'),'dragon_vein_ice':('shard','67d8e6')}
SIGNS={'zin':'=','the_shining_one':'*','kikubaaqudgha':'X','yredelemnul':'Y','xom':'?','vehumet':'V','okawaru':'+','makhleb':'M','sif_muna':'S','trog':'T','nemelex_xobeh':'%','elyvilon':'&','lugonu':'L','beogh':'B','jiyva':'~','fedhas':'f','cheibriados':'@','ashenzari':'#','dithmenos':'D','gozag':'$','qazlal':'Q','ru':'R','uskayaw':'U','hepliaklqana':'H','wu_jian':'W','ignis':'!','ecumenical':'o','pakellas':'P'}
@lru_cache(None)
def feature(name):
    h=seed(name)
    tone=TONES[h%len(TONES)]
    if name in SPECIAL:k,tone=SPECIAL[name]
    elif 'altar' in name:k='altar'
    elif 'hatch' in name:k='hatch'
    elif 'stair' in name:k='up' if 'up' in name else 'down';tone='ffbe5e' if k=='up' else '56dbdc'
    elif name=='exit_dungeon':k='up';tone='ffc65a'
    elif 'fountain' in name:k='dry'
    elif 'trap' in name:k='spike'
    else:k='portal' if not name.startswith('exit_') else 'arch'
    a=art(k).copy()
    if k=='altar':a[a==64]=ord(SIGNS.get(name[6:],'?'))
    if k in ('portal','arch'):
        sign=name.split('_',1)[-1][:2].upper()
        mid=a.shape[1]//2
        a[1,mid-1:mid+1]=list(sign.encode('ascii'))
        tone=TONES[h%8]
    if k in ('up','down'):
        a[-1,0:len(name.split('_')[-1]) if name.endswith('_i') or name.endswith('_ii') or name.endswith('_iii') else 1]=43
    ht=.21 if 'trap' in name or k in ('plate','pit','net','web','up','down','hatch','shroom','cache') else .47
    if k in ('tree','evil_tree','mangrove','snag','arch','portal','statue','idol','zotstatue'):ht=.65
    return detail(a,h),colour(tone)*(.95+.001*(h%107)),ht,min(1.18,max(.42,ht*a.shape[1]/a.shape[0])),k
@lru_cache(None)
def cloud(n):
    tone='a7baca'
    for pat,t in [('flame|ember|blast','fa8544'),('acid|poison|noxious|pestilence','92c74a'),('frost|vapour','8addf8'),('chaos|magic|purple|mutagen','d38ef8'),('smoke|ink|gloom|bat','868397'),('gold|spark|thunder','ebce76')]:
        if re.search(pat,n):tone=t;break
    k=next((key for p,key in [('smoke|dust|ink','smoke'),('flame|ember|blast','ember'),('poison|acid|fumes|pestilence','gas'),('thunder|spark','storm'),('rain|condensation','droplets')] if re.search(p,n)),'cloud')
    tone={'blue smoke':'5085d6','grey smoke':'9299a3','black smoke':'635e69','purple smoke':'aa6dc4','acidic fog':'d2dc52','salt':'f9f5d9',
          'rust':'ce7946','blessed fire':'ffce76','magnetised fragments':'8ea3c4','spectral mist':'98e0bf','bats':'977197',
          'seething chaos':'f770a4','ink':'695da4','foul pestilence':'969b45','poison gas':'63d854','excruciating misery':'c46061'}.get(n,tone)
    if n=='blessed fire':k='ember'
    a=art(k).copy()
    h=seed(n)
    a[a==126]=ord('~:*o~+.'[h%7])
    if n=='bats':a=glyphs('vVv     vVv;  vVv vVv ;vVv   vVv')
    return a,colour(tone)*(.93+.001*(h%141)),.37,1.12,'cloud'
@lru_cache(None)
def model(key):
    tag,value=key.split(':',1)
    if tag=='actor':return creature(int(value))
    if tag=='loot':return item(value)
    if tag=='cloud':return cloud(value)
    return feature(value)

