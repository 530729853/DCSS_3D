"""Present Crawl's skill menu. Percentages and changes always come from the game."""
import re
from lobby import GOLD,PALE,AQUA,MUTED,HOT,RAIL,LINE

NAMES=dict(zip('Fighting|Short Blades|Long Blades|Axes|Maces & Flails|Polearms|Staves|Ranged Weapons|Throwing|Armour|Dodging|Shields|Stealth|Unarmed Combat|Spellcasting|Conjurations|Hexes|Summonings|Necromancy|Forgecraft|Translocations|Alchemy|Fire Magic|Ice Magic|Air Magic|Earth Magic|Invocations|Evocations|Shapeshifting'.split('|'),
 '格斗 短刃 长刃 斧技 钉锤与连枷 长柄武器 棍杖 远程武器 投掷 护甲 闪避 盾牌 潜行 徒手格斗 施法 塑能 妖术 召唤 死灵术 锻造术 移位术 炼金术 火系魔法 冰系魔法 气系魔法 土系魔法 祈祷 唤物 变形术'.split()))
METRICS={'Train':'经验占比','Cost':'升级成本','Target':'目标等级','Progr':'升级进度','Points':'技能点数'}
STATES={'+':('普通','重点',AQUA),'*':('重点','暂停',GOLD),'-':('暂停','普通','afc2d4')}
def menu(line):
    return re.search(r'Skill\s+Level\s+(\w+)\s+Apt',line)

def draw(d,screen,lines,w,h,x,y,put,button):
    metric=menu(lines[0])[1]
    if not d.root:put(2,0,'人物  /  设置训练目标',GOLD,n=w-18)
    options=lines[22]
    def active(word):
        return word in options and screen.buffer[22][options.index(word)].fg=='brightwhite'
    auto=active('auto')
    locked='[/]' not in options
    target='[a-z]' in lines[21]
    editing=target and not screen.cursor.hidden
    title='均衡训练' if locked else '自动分配' if auto else '手动分配'
    hint=('经验由种族天赋统一分配。' if locked else
          '按近期使用情况分配，普通技能也可能暂时分不到经验。' if auto else
          '普通技能平分经验，重点技能占两份，暂停技能不分经验。')
    put(2,4,title,GOLD)
    put(14,4,hint,PALE)
    if not locked and not target:button(w-18,4,16,'/','切到'+('手动' if auto else '自动')+' (/)')
    info='点击整行或按对应键    普通 → 重点 → 暂停 → 普通    修改立即生效'
    if locked:info='所有技能同步成长，无法单独分配经验。'
    if target:info='选择要设定目标的技能，输入等级后按回车确认。达到目标后停止训练。'
    pitch=(w-3)//2
    width=pitch-1
    label=METRICS.get(metric,metric)
    for side in range(2):
        a=2+pitch*side
        put(a,7,' 键  技能',MUTED,RAIL,width)
        for pos,s in [(16,'等级'),(22,'训练'),(28,label),(width-5,'资质')]:
            put(a+pos,7,s,MUTED,RAIL,5 if getattr(d,'english',False) else len(s)*2)
        for j in range(1,18):
            t=lines[j][39*side:39*(side+1)]
            if not t[2:].strip():continue
            b=j+7
            key=t[2]
            name=t[6:22].strip()
            name=({'Maces & Flails':'Maces/Flail','Ranged Weapons':'Ranged','Unarmed Combat':'Unarmed','Fire Magic':'Fire','Earth Magic':'Earth','Ice Magic':'Ice','Air Magic':'Air','Translocations':'Transloc.'}.get(name,name) if getattr(d,'english',False) else NAMES.get(name,name))
            level=t[22:27].strip()
            value=t[27:34].strip()
            apt=lines[j][34+39*side:41+39*side].strip()
            state,nxt,fg=STATES.get(t[4],('固定','',MUTED))
            hot=x+a<=d.pointer[0]<x+a+width and d.pointer[1]==y+b
            selected=editing and screen.cursor.y==j and screen.cursor.x//39==side
            if key.isalnum() and not editing and not locked:
                d.hits.append((x+a,y+b,width,'item:'+key))
                if hot and nxt and not target:info=f'{name}    {state} → {nxt}' if getattr(d,'english',False) else f'{name}    当前为{state}训练    点击切换为{nxt}训练'
            if selected:
                info=f'{name}    输入目标等级（最高 27）    回车确认    Esc 取消'
                value+='_'
            bg=HOT if selected or hot else RAIL if j%2 else '102134'
            put(a,b,' '+key,AQUA,bg,width)
            put(a+5,b,name,PALE,bg,11)
            green='green' in screen.buffer[j][39*side+24].fg
            put(a+16,b,level.rjust(4),'92e38c' if green else PALE,bg,5)
            put(a+22,b,'均分' if locked else state,fg,bg,5)
            if metric=='Train':
                value=value or '0%'
                if width>=50 and value.rstrip('%').isdigit():
                    n=width-40
                    size=max(1,round(int(value[:-1])*n/100)) if value.endswith('%') and value!='0%' else 0
                    put(a+33,b,'━'*n,'45647a',bg,n)
                    if size:put(a+33,b,'━'*min(n,size),fg,bg,min(n,size))
            put(a+28,b,value,GOLD if selected else fg if metric=='Train' else AQUA,bg,5 if metric=='Train' else 7)
            put(a+width-5,b,apt.replace(' ',''),PALE,bg,5)
    put(2,5,info,GOLD if target else AQUA)
    if editing:
        for i,k in enumerate('1234567890.'):button(2+5*i,26,4,k,k)
        button(58,26,11,'\x08','退格')
        button(70,26,16,'\r','确认目标',True)
    else:
        controls=[(k,s) for k,s in (('*','显示全部' if active('useful') else '仅看实用'),('_','看基础等级' if active('enhanced') else '看加成等级'),('!','切换数据'),('=','设置目标'),('-','清空目标')) if f'[{k}]' in ''.join(lines[21:24])]
        if not target:
            for i,(k,s) in enumerate(controls):button(2+17*i,26,16,k,f'{s} ({k})')
        elif '[-]' in lines[21]:button(2,26,24,'-','清除所选目标 (-)')
    put(2,28,'资质越高，升级所需经验越少。绿色等级含关联技能加成。',MUTED)
    put(2,29,'经验占比由游戏计算。想集中培养一项，可切到手动，设为重点并暂停其他技能。' if not locked else hint,PALE)
    if target or locked:
        put(2,h-1,'Esc 返回    F3 英文原文',MUTED)
        return
    put(2,h-1,'按键对应技能，数字也可选技能    点击上方标签切页    Esc 返回    F3 英文原文',MUTED)
