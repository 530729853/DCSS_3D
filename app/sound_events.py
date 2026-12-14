"""Translate confirmed Crawl snapshots into music states and one-shot events."""
import re
from entities import species
from combat_fx import outgoing

REGIONS={}
for track,names in {
 'ii_vault':'D|Dungeon','ii_temple':'Temple','ii_lair':'Lair|Forest',
 'ii_orc':'Orc|Orcish Mines','ii_elf':'Elf|Elven Halls','ii_swamp':'Swamp',
 'ii_shoals':'Shoals','ii_treasury':'Vaults|Vault|Blade','ii_crypt':'Crypt|Tomb|Necropolis|Necrop',
 'ii_hell':'Hell|Vestibule','ii_abyss':'Abyss','ii_zot':'Zot|Realm of Zot',
 '蛇穴':'Snake|Snake Pit','蜘蛛巢穴':'Spider|Spider Nest','史莱姆坑':'Slime|Slime Pits',
 '地牢深层':'Depths','万魔殿':'Pan|Pandemonium','几何城堡':'Zig|Ziggurat',
 '集市':'Bazaar','冰洞':'IceCv|Ice Cave','火山':'Volcano','下水道':'Sewer',
 '巫师实验室':'WizLab|Wizlab','迪斯铁城':'Dis','烈焰地狱':'Geh|Gehenna',
 '寒冰地狱':'Coc|Cocytus','冥暗地狱':'Tar|Tartarus','藏骨堂':'Ossuary',
 '试炼场':'Gauntlet|Arena|Crucible','堡垒':'Bailey','荒芜之地':'Desolation|Desol|Gulch',
 '宝藏密室':'Trove'
}.items():
    for name in names.split('|'):REGIONS[name.casefold()]=track

MAGIC='空间/施法'
STEP_GAIN=1.0  # Approved steps already include the level adjustment.
NOTICES={
 '技能提升':r'Your .{1,45} skill (?:increases|gained|reached)|Your skill (?:in|at) .+ increases',
 '学习法术':r'You (?:finish memorising|memorise|have learned the spell|learn the spell)|added to your memory',
 '获得天赋':r'You (?:can now|have gained the ability|gain the ability|have evolved)',
 '发生变异':r'You (?:mutate|feel (?:extremely |very )?strange|gain a mutation|lose a mutation)|\[mutagenic glow\]',
 '触发陷阱':r'You (?:trigger|activate|step on|fall into) [^.!]*trap|A (?:net|shaft) (?:drops|opens)|You are caught in (?:a|the) web',
 '生命恢复':r'You feel (?:much )?better|Your wounds heal|You are healed|HP restored',
 '负面状态解除':r'You (?:are no longer (?:poisoned|confused|paralysed|slowed)|feel less confused|feel yourself speed up|can move again)',
 '发现隐秘入口':r'Found (?:a|an) [^.!]*(?:portal|gateway to a bazaar|entrance to (?:a |an )?(?:sewer|ossuary|ice cave|volcano|bailey|wizard.s laboratory|gauntlet))',
 '限时传送门关闭':r'(?:portal|gateway|entrance) [^.!]*(?:closes|vanishes|disappears|collapses|is gone)',
 '发现宝藏':r'Found [^.!]*(?:treasure|hoard|cache of gold)|You discover a treasure',
 '立誓信奉':r'You (?:have )?become a worshipper|You kneel at the altar of|You join the worship of',
 '神明赐福':r'(?:grants you a gift|blesses (?:you|your)|accepts your (?:prayer|offering)|divine gift|sends you a gift)|A gift from ',
 '神明惩罚':r'divine retribution|punishes you|You feel the wrath of|You are placed under penance',
 '背弃神明':r'You (?:have )?(?:abandon|renounce|forsake) (?:your|the|[A-Z])|You have lost your religion',
}
class Director:
    def __init__(self,audio):
        self.audio=audio
        self.cue=audio.cue
        self.prev=None
        self.mode=0
        self.changed=0
        self.encircled=False
        self.pending=''
        self.action=''

    def step(self,g):
        self.pos=(g.x,g.y)
        if not g.audio_stats.get(3):
            self.cue('浅水' if g.feature in ('shallow_water','deep_water') else '石板',0,STEP_GAIN)

    def sync(self,g):
        if self.audio.ended:return
        now,advanced,loss,text,target,impact=g.audio_frame
        if self.prev is g.audio_frame:return
        first=self.prev is None
        self.prev=g.audio_frame
        floor=g.world.branch
        region=floor.split(':')[0].casefold()
        base=REGIONS.get(region,'ii_vault')
        if g.work.name=='estate' and floor=='D:1':base='ii_manor'
        s=g.audio_stats
        pos=(g.x,g.y)
        if first:
            self.floor=floor
            self.stats=s
            self.pos=pos
            self.old={}
            self.sleep=set()
            self.slots=g.worn_slots
            g.audio_history={k:list(g.saved_view.get('audio',{}).get(k,[])) for k in ('areas','unique')}
        history=g.audio_history
        changed=self.floor!=floor
        old=self.stats
        def delta(i):return s.get(i,0)-old[i] if i in s and i in old else 0
        cue=self.cue
        if advanced:text=self.pending+' '+text
        self.pending=''
        act,self.action=self.action,''
        if first or not advanced:text=''
        def has(pattern):return re.search(pattern,text,re.I)
        if changed:
            self.encircled=False
            if region not in history['areas'] and region not in ('d','dungeon'):
                cue('初见新分支')
            if has(r'You (?:fall|are sucked) (?:through|down)|shaft opens'):cue('闪现')
        if region not in history['areas']:history['areas'].append(region)
        if s.get(2):base='携珠逃亡'
        hp,maximum=(list(map(int,re.findall(r'-?\d+',g.hptext)))+[1,1])[:2]
        maximum=max(1,maximum)
        sleeping={p for p in g.mobs if p in g.asleep or {'休眠','未察觉','游荡'}.intersection(g.conditions.get(p,()))}
        active=set(g.mobs)-sleeping
        tier=max((g.resists.get(p,(0,))[0] for p in active),default=0)
        for p in g.mobs:
            ident=g.actors[p]
            name,_,_,_,_,flags,_=species[ident]
            if 'unique' in flags and ident not in history['unique']:
                history['unique'].append(ident)
                if not first:cue('具名强敌现身')
            if not changed and p in self.sleep and p in active and self.old.get(p)==ident and (
                    'unique' in flags or g.resists.get(p,(0,))[0]>=3):
                cue('远古强敌苏醒')
        killed=has(r'\bYou (?:kill|destroy|blow up|annihilate) ([^.!]+)')
        if delta(23):cue('立誓信奉' if s[23] else '背弃神明')
        if delta(24)>0:cue('学习法术')
        if delta(25)+289*delta(26)>0:cue('技能提升')
        if delta(17):cue('发生变异')
        if delta(18)>0:cue('神明惩罚')
        if delta(22)>0:cue('触发陷阱')
        if any(delta(i)<0 for i in (19,20,21)):cue('负面状态解除')
        if advanced:
            if not changed:
                distance=max(abs(a-b) for a,b in zip(pos,self.pos))
                if has(r'You blink[.!]'):cue('闪现')
                elif has(r'You (?:teleport|are teleported)|Your surroundings (?:suddenly |seem slightly )?different|Your surroundings suddenly seem different'):
                    cue('闪现')
                elif distance==1 and not has('You are (?:knocked|pulled|dragged)'):
                    self.step(g)
            if delta(3)>0:cue('闪现')
            if has(r'You (?:push |pull )?open (?:the |a )?[^.!]*door|door (?:creaks|swings) open'):
                cue('开门')
                if has('creak|squeak'):cue('木门吱呀')
            if has(r'You close (?:the |a )?[^.!]*door'):cue('关门')
            if delta(14)+289*delta(15)>0 or has(r'You now have \d+ gold piece'):cue('金币')
            if delta(8)>0:cue('取得神器')
            elif delta(9)>0:cue('装备')
            elif delta(10)>0:cue('普通物品')
            if not has(r'You drop |You (?:sell|throw) '):
                if delta(11)<0 or has(r'You (?:drink|quaff) '):cue('喝药')
                if delta(12)<0 or has(r'As you read the scroll|You read a scroll'):cue('阅读卷轴')
                if delta(13)<0 or has(r'You zap |wand crumbles to dust'):cue(MAGIC)
            for letter,(slot,melded) in g.worn_slots.items():
                if not melded and letter not in self.slots:
                    cue('佩戴饰品' if slot==7 else '穿戴盔甲' if 2<=slot<=6 else '更换装备')
            if has('You put on (?:a |the |an |your )?.*(?:ring|amulet)'):cue('佩戴饰品')
            if has('You are now empty-handed|You finish taking off'):cue('更换装备')
            for key,pattern in NOTICES.items():
                if has(pattern):cue(key)
            if delta(5)>0:cue('角色升级')
            elif delta(16)>0 or has(r'You (?:gain|feel more) experience'):cue('获得经验',.46,.45)
            if s.get(6) and not old.get(6):cue('中毒')
            if old.get(6) and not s.get(6):cue('负面状态解除')
        elif not first and re.search(r"You (?:can't|cannot|don't have|have no) |There is nothing (?:here|to)|Nothing to pick up",g.audio_frame[3]):
            cue('操作失败')
        if delta(1)>0:cue('集齐三枚符文' if old[1]<3<=s[1] else '取得符文')
        if delta(2)>0:cue('夺得佐特宝珠')
        fought=self.combat(g,now,advanced,text,target,impact,killed)
        if len(active)>=3:self.encircled=True
        if self.encircled and not g.mobs:
            if killed and not any('unique' in species[i][5] and species[i][0].casefold() in killed[1].casefold() for i in self.old.values()):cue('解除围困')
            self.encircled=False
        if not first and not changed and not advanced and s==old and pos==self.pos and self.old=={p:g.actors[p] for p in g.mobs} and sleeping==self.sleep:
            return
        risk=bool(active or loss>0 or fought or s.get(6))
        if s.get(4) or risk and hp<=maximum*(.4 if self.mode==4 else .25):mode=4
        elif len(active)>=3 or tier>=3 or loss>=maximum*.22:mode=3
        elif active or (fought and not killed) or (loss>0 and not s.get(6)):mode=2
        elif g.mobs:mode=1
        elif act=='5' and advanced:mode=6
        elif self.mode in (2,3,4) or killed:mode=5
        elif self.mode==5 and now-self.changed<10:mode=5
        elif self.mode==6 and not advanced:mode=6
        else:mode=0
        if changed and not risk and not g.mobs:mode=0
        if mode!=self.mode or first or mode==6 and act=='5':
            if mode==4 and self.mode!=4:cue('危险警告')
            self.changed=now
        self.mode=mode
        self.audio.scene=(base,mode,self.changed)
        self.stats,self.pos,self.floor,self.slots=s,pos,floor,g.worn_slots
        self.old={p:g.actors[p] for p in g.mobs}
        self.sleep=sleeping


    def combat(self,g,now,advanced,text,target,impact,killed):
        cue=self.cue
        spell=g.spell_fx
        casting=spell.start==now
        when=0
        if casting and spell.result in ('low','fail'):cue('操作失败')
        if not advanced:return False
        def has(pattern):return re.search(pattern,text,re.I)
        shot=has(r'\bYou (?:shoot|fire|sling|launch|throw) ')
        melee=has(r'\bYou (?:(?:barely|closely|completely|furiously|violently|partially|quickly) )?(?:miss|hit|slash|puncture|stab|strike|punch|whip|bite|claw|scratch|maul|pummel|crush|slice|chop|impale|pierce|skewer|bludgeon|smash|gouge|mangle|attack)\b')
        result=outgoing(text)
        if casting and impact:
            cue(MAGIC)
            when=max(0,impact-now)
        elif shot or melee or target and (killed or result or any(h[2]==now+.14 for h in g.combat.hits)):
            cue('发射' if shot else '挥动')
            when=.21 if shot else .14
        if killed:
            victim=killed[1].casefold()
            if any('unique' in species[i][5] and species[i][0].casefold() in victim for i in self.old.values()):
                cue('击败重要敌人',when+.2)
        return bool(shot or melee or killed or has(r'misses you|You block|hits you') or casting and impact and spell.target in self.old)
