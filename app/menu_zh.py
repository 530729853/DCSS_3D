"""Localized DCSS console panels. All keys and game inputs stay native."""
import json,re
from pathlib import Path
from wcwidth import wcswidth
data=json.loads(Path(__file__).with_name('menu_text_zh.json').read_text('utf8'))
spells=data['spells']
abilities=data['abilities']
abilities.update({'Build terrain':'构建地形','Set terrain to build':'设置要构建的地形','Clear terrain to floor':'将地形恢复为地板'})
gods=dict(zip('Ashenzari|Beogh|Cheibriados|Dithmenos|Elyvilon|Fedhas|Gozag|Hepliaklqana|Ignis|Jiyva|Kikubaaqudgha|Lugonu|Makhleb|Nemelex Xobeh|Okawaru|Pakellas|Qazlal|Ru|Sif Muna|The Shining One|Trog|Uskayaw|Vehumet|Wu Jian|Xom|Yredelemnul|Zin'.split('|'),
'阿申扎里 贝奥格 切布里亚多斯 迪斯梅诺斯 埃利维隆 费达斯 戈扎格 赫普利亚克纳 伊格尼斯 吉依瓦 基库巴库德加 卢戈努 玛克莱布 内梅莱克斯·佐贝 奥卡瓦鲁 帕凯拉斯 卡兹拉尔 鲁 希芙·穆娜 闪耀者 特罗格 乌斯卡约 维赫梅特 武剑会 佐姆 伊雷德伦努尔 辛'.split()))
branches=dict(zip('Dungeon|Temple|Orcish Mines|Elven Halls|Lair|Swamp|Shoals|Snake Pit|Spider Nest|Slime Pits|Vaults|Crypt|Tomb|Hell|Dis|Gehenna|Cocytus|Tartarus|Zot|Abyss|Pandemonium|Ziggurat|Gauntlet|Bazaar|Trove|Necropolis|Sewer|Ossuary|Bailey|Ice Cave|Volcano|Gulch|Wizlab|Depths|Desolation|Arena|Arena?|Crucible'.split('|'),
'地牢 神殿 兽人矿坑 精灵大厅 野兽巢穴 沼泽 海岸 蛇穴 蜘蛛巢穴 史莱姆坑 宝库 地下墓穴 陵墓 地狱 迪斯铁狱 烈焰地狱 寒冰地狱 冥暗地狱 佐特领域 深渊 万魔殿 几何城堡 试炼迷宫 集市 宝藏密室 死灵城 下水道 藏骨堂 要塞 冰洞 火山 峡谷 巫师实验室 深境 荒芜之地 竞技场 竞技场？ 熔炉'.split()))
branches.update({'D':'地牢','Orc':'兽人矿坑','Elf':'精灵大厅','Snake':'蛇穴','Spider':'蜘蛛巢穴','Slime':'史莱姆坑','Vault':'宝库','Pan':'万魔殿','Zig':'几何城堡','Geh':'烈焰地狱','Coc':'寒冰地狱','Tar':'冥暗地狱','WizLab':'巫师实验室'})
schools=dict(zip('Conjuration Hexes Summoning Necromancy Translocation Forgecraft Fire Ice Air Earth Alchemy Spellcasting Poison Transmutation Charms'.split(),
'咒法 妖术 召唤 死灵 易位 锻造 火焰 寒冰 空气 大地 炼金 施法 毒素 变形 魅惑'.split()))
schools.update({'Conjurations':'咒法','Translocations':'易位','Hex':'妖术','Forge':'锻造','Transloc':'易位','Conj':'咒法','Summ':'召唤','Necro':'死灵','Alch':'炼金'})
general={**gods,**branches,**schools,**abilities,**{k:v[0] for k,v in spells.items()}}
general.update({'Dungeon Overview and Level Annotations':'地牢分支与楼层标记','Branches':'分支','Altars':'神坛','Shops':'商店','Portals':'传送门','Annotations':'楼层标记','Exclusions':'禁行区','Travel exclusions':'禁行区','Transporters':'传送装置','Runes':'符文','Other levels':'其他楼层','Shops and Portals':'商店与传送门','Level Annotations':'楼层标记','Bazaar':'集市','Other':'其他','Entrance':'入口','Unknown':'未知','Not Found':'尚未发现','Unvisited':'尚未探索','Weapon':'武器','Armour':'护甲','Jewellery':'首饰','Book':'书籍','Magic Scroll':'魔法卷轴','General':'杂货','Distillery':'药剂','Antique':'古董','Food':'食物','Gadget':'装置','Scroll':'卷轴','Wand':'魔杖','Potion':'药水','Assorted Antiques':'各类古董','Books':'书籍','Weapons':'武器','Instant':'瞬发','None':'无','Minor':'少量','Major':'大量','Piety':'虔诚','Gold':'金币','Permanent':'永久','Exhaustion':'疲惫','Delay':'延迟','Very loud':'很响','Almost silent':'几乎无声','Extremely loud':'极响','Silent':'无声','Quiet':'轻微','Loud':'响亮','Moderate':'中等','Very quiet':'很轻','Deafening':'震耳欲聋','AC':'护甲','EV':'闪避','SH':'格挡','Will':'意志','Power':'威力','Damage':'伤害','Accuracy':'命中','Range':'射程','Noise':'噪声','Defences':'防御','Resists':'抗性','Type':'学派','Failure':'失败率','Level':'等级','Cost':'消耗','Fail':'失败率','School':'学派','Schools':'学派','max':'最高','collision':'碰撞','and':'与','or':'或','help':'帮助','exit':'退出','search':'搜索','Memorise':'记忆','Describe':'描述','Hide':'隐藏','Show':'显示','Spells':'法术','Your spells':'已学法术','Ability':'特殊能力','Abilities':'特殊能力','Invocations':'祈祷','Divine Abilities':'神授能力'})
terms={k.casefold():v for k,v in general.items()}
pattern=re.compile(r"(?<![a-zA-Z])(?:"+'|'.join(map(re.escape,sorted(terms,key=len,reverse=True)))+r")(?![a-zA-Z])",re.I|re.ASCII)
def sub(s):
    return pattern.sub(lambda m:m[0] if m[0].lower()=='d' else terms[m[0].casefold()],s)
def norm(s):
    return re.sub(r'[\W_]+','',s.casefold())
quotes={norm(k):v for k,v in data['quotes'].items()}
def quote_rows(lines):
    start=next((j+1 for j,r in enumerate(lines) if r.strip().startswith('_______')),None)
    if start is None:return {}
    while start<len(lines) and not lines[start].strip():start+=1
    end=next((j for j in range(start,len(lines)) if re.search(r'\(=\)adjust|\(i\)nscribe|--more--|\(m\)emorise|\[Esc\]|\[Space\]',lines[j])),len(lines))
    text=norm(' '.join(lines[start:end]))
    if not text:return {}
    matches=[v for k,v in quotes.items() if text.startswith(k) or len(text)>=22 and k.startswith(text)]
    if not matches:return {}
    return fill(start,end,'「'+matches[0]+'」')
def fill(a,b,text):
    out={i:'' for i in range(a,b)}
    i=a
    for ch in text:
        if i>=b:break
        if wcswidth(out[i]+ch)>90:
            i+=1
            if i>=b:
                out[b-1]=out[b-1][:-1]+'…'
                break
        out[i]+=ch
    return out

def overview(line):
    s=line.strip()
    if s.startswith('Branches:'):return '分支    [G] 前往    [?/b] 查看分支介绍'
    if s.startswith('Altars:'):return '神坛    [_] 前往    [?/g] 查看神明介绍'
    if s.startswith(('Shops:','Portals:','Annotations:','Exclusions:','Transporters:')):
        if s.startswith('Shops:'):return '商店    [$] 前往    黄色表示古董店'
        line=re.sub(r'\(press (.*?) to reach them.*?\)',r'按 \1 前往',s)
    # Keep level codes and player annotations usable as travel destinations.
    if re.match(r'^[\w]+:\d+\b',s):return s
    result=''
    for m in re.finditer(r'\S(?:.*?\S)?(?= {2,}| *$)',line):
        t=m[0]
        if result:result+=' '*max(2,m.start()-wcswidth(result))
        value=re.sub(r'^D(?=[ :])','地牢',sub(t))
        result+=value
    return result

def is_list(head):
    return head.startswith(('Your spells (','Spells (','Ability -','Abilities -','Cast which spell','Your abilities','Abilities (','Which spell to cast'))
def menu_line(s):
    if s.startswith('Select a spell to forget'):return '选择要遗忘的法术    [?] 帮助    [!] 切换法术数据    [Esc] 退出'
    s=s.replace('Your spells (forget)','选择遗忘的法术')
    if s=='Invocations -':return '神授能力'
    if s.startswith('Select a spell to describe'):return '选择法术查看详情    [?] 帮助    [!]/[I] 切换法术数据'
    if 'Memorise|Describe' in s:return '[Tab] 记忆 / 描述 / 隐藏 / 显示   [Ctrl-F] 搜索   [?] 帮助   [Esc] 退出'
    if 'toggle between ability' in s:return '[?] 切换使用能力与查看详情'
    s=re.sub(r'(\d+) spell levels? left',r'剩余法术等级：\1',s)
    s=s.replace('Ability - do what?', '使用哪项能力？').replace('Ability - describe what?', '查看哪项能力？')
    s=s.replace('Ability - describe which?', '查看哪项能力？')
    return sub(s)
def columns(line,ability_list=False):
    if any(t in line for t in ('toggle between','Select a spell','Memorise|Describe','spell level')):return menu_line(line.strip())
    result=''
    for m in re.finditer(r'\S(?:.*?\S)?(?= {2,}| *$)',line):
        s=m[0]
        prefix=re.match(r'^[A-Za-z] [*+\-] ',s)
        if prefix and ability_list and s[4:] in abilities:
            z=prefix[0]+abilities[s[4:]]
        else:z=prefix[0]+menu_line(s[4:]) if prefix else menu_line(s)
        result+=' '*max(1 if result else 0,m.start()-wcswidth(result))+z
    if re.match(r'^\s*[A-Za-z] [*+\-] ',line) and re.search(r'\d+%',line[61:68]):
        parts=re.match(r'^(.*?)\s+(\d+%)(\s+\d+)?\s*$',result)
        if parts and parts[3] and wcswidth(parts[1])<62:
            result=parts[1]+' '*(62-wcswidth(parts[1]))+parts[2]+(' '*(9-len(parts[2])))+parts[3].strip()
    return result
def spell_note(s):
    if s.startswith('Resists:'):
        res={'rF':'火焰抗性','rC':'寒冷抗性','rElec':'电抗','rPois':'毒抗','rNeg':'负能量抗性','rCorr':'腐蚀抗性'}
        return re.sub(r'\b(rF|rC|rElec|rPois|rNeg|rCorr)\b',lambda m:res[m[1]],sub(s))
    if s.startswith('Cooldown:'):return s.replace('Cooldown:','冷却：').replace('turns','回合').replace('max power','威力上限')
    if s.startswith('Noise: A bit loud'):return s.replace('Noise: A bit loud','噪声：稍响')
    if s.startswith('Miscasting this spell causes magic contamination'):
        msg='施法失败会造成魔法污染'
        extra=s.partition(' and also ')[2].rstrip('.')
        if extra:
            kinds={'irresistible':'无法抵抗','draining':'吸能','fire':'火焰','cold':'寒冷','electric':'电击','poison':'毒素','physical':'物理','acid':'酸蚀'}
            extra=re.sub(r'deals up to (\d+) ([a-z]+) or ([a-z]+) damage',lambda m:f'造成至多 {m[1]} 点伤害（{kinds.get(m[2],m[2])}或{kinds.get(m[3],m[3])}）',extra)
            extra=re.sub(r'deals up to (\d+) irresistible damage',r'造成至多 \1 点无法抵抗的伤害',extra)
            extra=re.sub(r'deals up to (\d+) (draining|fire|cold|electric|poison) damage',lambda m:'造成至多 '+m[1]+' 点'+{'draining':'汲取','fire':'火焰','cold':'寒冷','electric':'电击','poison':'毒素'}[m[2]]+'伤害',extra)
            for old,new in [('either ',''),('poisons you','使你中毒'),('anchors you in place','将你定在原地'),(' or ','或'),('slows you','使你减速'),('confuses you','使你混乱'),('drains you','汲取你的生命'),('freezes you','将你冻结'),('burns you','灼伤你')]:extra=extra.replace(old,new)
            msg+='，还可能'+extra
        return msg+'。'
    m=re.match(r'With your current stats and equipment, training (.+?) to ([\d.]+) would reduce your failure rate to (\d+%)\. This would take about ([\d.]+) XLs?\.',s)
    if m:
        label='与'.join(sub(name.removesuffix(' Magic')) for name in m[1].split(' and '))
        return f'按当前属性和装备，将{label}练至 {m[2]} 级可把失败率降至 {m[3]}，约需提升 {m[4]} 个角色等级。'
    if m:=re.match(r'You cannot reach a failure rate of (\d+%) for this spell by training only its schools',s):
        return f'仅训练所属学派无法将此法术的失败率降至 {m[1]}。'
    if s.startswith("You aren't experienced enough"):return '你的等级还不足以施放这个法术。'
    if s.startswith('This spell would have no effect right now because you can'):return '视野内没有可受影响的敌人，此时施放不会生效。'
    if '(m)emorise' in s:return '[m] 记忆此法术'
    return sub(s)

def rows(lines,tr):
    head=lines[0].strip()
    if head=='Dungeon Overview and Level Annotations':
        return {i:overview(line) for i,line in enumerate(lines) if line.strip()}
    if head.startswith('Search for what? (regex)') and any('Memorise|Describe' in r for r in lines):
        return {0:lines[0].replace('Search for what? (regex)','搜索法术（正则表达式）  '),**{i:columns(line) for i,line in enumerate(lines) if i and line.strip()}}
    if is_list(head):
        ability_list=head.startswith(('Ability -','Abilities -','Your abilities','Abilities ('))
        return {i:columns(line,ability_list) for i,line in enumerate(lines) if line.strip()}
    if head=='Spell Library':
        helptext=['法术库','[Tab] 或 [!] 依次切换记忆、描述、隐藏和显示。','[Shift-Tab] 反向切换。','[Ctrl-F] 使用正则表达式筛选法术。','[?] 打开帮助。','','法术库默认打开记忆页。按法术对应字母开始记忆。','想先查看法术说明，请按 Tab 切到描述页，再按对应字母。','','在隐藏页按字母可以从记忆和描述页移除该法术。','在显示页按相同字母即可恢复。开启 auto_hide_spells 后，新发现的法术默认隐藏。','','筛选条件会保留至关闭法术库或重新设置。按 Ctrl-F 后直接回车即可清除筛选。']
        return {i:helptext[i] if i<len(helptext) else '' for i in range(len(lines))}
    result=quote_rows(lines)
    lvl=next((i for i,line in enumerate(lines) if line.strip().startswith('Level:') and 'School' in line),None)
    if head in spells and lvl:
        result[0]=spells[head][0]
        result.update(fill(1,lvl,spells[head][1]))
        i=lvl
        while i<len(lines):
            s=lines[i].strip()
            if s.startswith('______'):break
            if not s:i+=1;continue
            j=i+1
            if s.startswith(('Miscasting','With your current','You cannot reach','This spell would','You aren')):
                while not s.endswith('.') and j<len(lines) and lines[j].strip() and not lines[j].startswith('____'):
                    s+=' '+lines[j].strip()
                    j+=1
            text=spell_note(s)
            if text==s:text=tr(s)
            result.update(fill(i,j,text))
            i=j
    elif head in abilities and not lvl:
        result[0]=abilities[head]
        if head in data['ability_text']:
            end=next((i for i,l in enumerate(lines) if l.strip().startswith(('Cost:','This ability','_____','Failure:','[Esc]'))),len(lines))
            result.update(fill(1,end,data['ability_text'][head]))
            for i in range(end,len(lines)):
                line=lines[i].strip()
                if line=='This ability costs:':result[i]='能力消耗'
                elif line=='This ability costs nothing.':result[i]='使用此能力无消耗。'
                elif m:=re.fullmatch(r'Piety\s*:\s*(-+)\s*\(about (.+?) of your maximum possible piety\)',line):
                    result[i]='虔诚  '+m[1]+'  （约为虔诚上限的 '+m[2]+'）'
                elif re.match(r'^(?:Piety|MP|HP|Gold|Cost|Failure)\s*:',line):
                    result[i]=sub(line).replace('MP','魔力').replace('HP','生命')
    return result or None

