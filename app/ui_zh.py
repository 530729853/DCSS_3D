"""Shared interface messages for the inventory, game log and prompts."""
import re

PHRASES = dict(line.split('|',1) for line in """Uppercase letters only, please.|请使用大写字母。
Uppercase only|请用大写字母
Uppercase|大写
Lowercase|小写
Unknown command. (For a list of commands type ??.)|未识别的指令。按 ?? 查看指令列表。
Nothing quivered!|没有设置快捷使用的物品！
Unarmed|空手
You aren't carrying any scrolls.|你没有携带卷轴。
You aren't carrying any potions.|你没有携带药水。
You aren't carrying any wands.|你没有携带魔杖。
You don't have any scrolls.|你没有卷轴。
You don't have any potions.|你没有药水。
You don't have any unidentified items.|你没有未鉴定的物品。
You have no unidentified items.|你没有未鉴定的物品。
You cannot read scrolls while confused!|混乱时无法阅读卷轴！
You cannot read scrolls while silenced!|沉默时无法阅读卷轴！
You can't read scrolls in your current state!|当前状态无法阅读卷轴！
You can't read scrolls while silenced!|沉默时无法阅读卷轴！
You can't read scrolls while confused!|混乱时无法阅读卷轴！
You can't use that!|这件物品无法使用！
You can't equip that.|无法装备这件物品。
You are too berserk!|狂暴时无法这样做！
You can't do that while berserk!|狂暴时无法这样做！
You can't do that while confused!|混乱时无法这样做！
You cannot move.|你无法移动。
You can't move!|你无法移动！
You are caught in a web!|你被蛛网困住了！
You are held in a net!|你被网住了！
You are constricted.|你被缠住了。
You are unable to move.|你无法移动。
You don't have enough time.|时间不足。
You are too injured to fight recklessly!|伤势过重，不能再贸然战斗！
There are no items here.|这里没有物品。
You see nothing there.|那里什么也看不见。
There are no visible monsters within range!|范围内没有可见的怪物！
You have nothing you can fire or use right now.|当前没有可发射或使用的物品。
No target in view!|视野内没有目标！
Not enough magic.|魔力不足。
Target out of range.|目标超出范围。
That would be overly suicidal.|这样做太危险了。
You can't reach that far!|距离太远，够不到！
You can't see any susceptible monsters within range!|范围内没有能受此效果影响的可见怪物！
You don't have a spell assigned to that letter.|这个字母没有对应的法术。
You don't have a spell assigned to that item.|该物品没有关联法术。
You have no spells to cast.|你没有可施放的法术。
You see no monsters in sight!|视野内没有怪物！
You feel more experienced.|你的经验增加了。
You feel a strange sense of stasis.|你感到一阵奇异的停滞。
You feel strangely unstable.|你感到身体有些不稳定。
You feel stable.|你恢复了稳定。
You hear a loud clanging noise!|你听到一声响亮的金属撞击声！
You hear a grinding noise.|你听到一阵研磨声。
You hear a distant blaring wail.|远处传来刺耳的哀号。
You enter a shaft!|你掉进了竖井！
You fall into a shaft!|你掉进了竖井！
You feel yourself pulled downwards!|你感到自己被向下拉去！
You are now level|你已升至等级
You have gained the following mutation:|你获得了以下变异：
You have lost the following mutation:|你失去了以下变异：
You have gained a new ability:|你获得了新能力：
You have lost your religion!|你失去了信仰！
You have no religion.|你没有信仰。
Do you really want to quit?|确定要退出吗？
Unknown command, not repeating.|未识别的指令，已停止重复。
Unknown command.|未识别的指令，请检查按键大小写。
Invalid command|无效指令
Invalid choice|无效选项
Invalid selection|无效选择
Invalid key|无效按键
Invalid input|输入无效
No such ability.|没有这项能力。
No such spell.|没有这个法术。
No such item.|没有这件物品。
You can't read that!|这件物品无法阅读！
You can't drink that!|这件物品不能饮用！
You can't drink.|你现在无法喝药。
You cannot read scrolls in your current state!|你现在的状态无法阅读卷轴！
You cannot read scrolls.|你无法阅读卷轴。
You can't do that in your present form.|当前形态无法这样做。
You can't equip that in your current form.|当前形态无法装备它。
You can't wear that.|你无法穿戴这件物品。
You can't wear anything.|你无法穿戴装备。
You can't wear armour!|你无法穿戴护甲！
You can't wield any weapon.|你无法持用武器。
You can't wear any headgear with your large horns!|你的角太大，无法戴头盔！
You can't do that yet.|现在还不能这样做。
Sorry, you can't do that.|你无法这样做。
You can't do that.|你无法这样做。
You aren't carrying anything.|你身上没有物品。
You aren't wearing any armour!|你没有穿戴护甲！
You have nothing to quiver.|没有可设为快捷使用的物品。
You don't have anything to inscribe.|没有可题字的物品。
You can't go down here!|这里不能下楼！
You can't go up here!|这里不能上楼！
You can't go that way.|此路不通。
You can't see that place.|你看不到那个位置。
You don't know any spells.|你还没学会法术。
You don't know that spell.|你没学过这个法术。
You don't have enough magic to cast that spell.|魔力不足，无法施放该法术。
You don't have enough magic.|魔力不足。
You have no spells to memorise.|没有可以记忆的法术。
You are confused.|你陷入了混乱。
You are too confused!|你太混乱了！
You are poisoned.|你中毒了。
You feel sick.|你感到恶心。
You feel better.|你感觉好些了。
You are no longer poisoned.|你的毒解了。
You feel less confused.|你恢复了清醒。
You feel yourself slow down.|你的速度慢了下来。
You feel yourself speed up.|你的速度加快了。
You feel very mighty all of a sudden.|你突然感到浑身充满力量。
You feel a little less mighty now.|你的力量增强效果减弱了。
You are no longer berserk.|狂暴状态结束了。
A red film seems to cover your vision as you go berserk!|你陷入狂暴，眼前一片血红！
You feel yourself moving faster!|你的动作变快了！
You feel mighty!|你感到浑身充满力量！
You feel a strong urge to attack something.|你迫切地想要发起攻击。
You feel your anger nearly subside.|你的怒火即将平息。
You are exhausted.|你精疲力尽了。
You can now go berserk at will.|你现在可以主动进入狂暴。
You can now call upon Trog for regeneration and willpower.|你现在可以使用特罗格之手，加速恢复并增强意志。
You can now call in reinforcements.|你现在可以使用战友助阵，召来援军。
Trog will now gift you melee weapons as you gain piety.|随着虔诚提升，特罗格会赐予你近战武器。
You are no longer corroded.|腐蚀效果结束了。
Nothing happens.|什么也没有发生。
Okay, then.|已取消。
Okay.|好的。
Huh?|无法识别输入，请检查按键大小写。
You have nothing to pick up.|这里没有可拾取的物品。
There is nothing here to pick up.|这里没有可拾取的物品。
No item to drop.|没有可丢弃的物品。
Your inventory is full.|背包已满。
You are not carrying that.|你没带这件物品。
You aren't carrying that.|你没带这件物品。
Save game and exit?|保存游戏并退出吗？
Are you sure you want to leave the Dungeon? This will make you lose the game!|确定要离开地牢吗？这会导致本局失败！
Are you sure you want to abandon this character?|确定要放弃这个角色吗？
Are you sure you want to fizzle?|确定要让法术失效吗？
Are you sure?|确定吗？
Really quit without saving?|确定要退出且不保存吗？
Really quit?|确定要退出吗？
You have an existing game under this name; really overwrite?|同名存档已存在，确定覆盖吗？
Do you want to play this combination?|使用这个组合开始游戏吗？
Are you done? (press y or Y to confirm)|选择完成了吗？按 y 或 Y 确认。
There are friendlies around; are you sure you want to hurt them?|附近有友方单位，确定要伤害它们吗？
Really attack|确定要攻击
Really walk into|确定要走进
Really step into|确定要踏入
Really step onto|确定要踏上
Are you sure you want to leave|确定要离开
Press ? for a list of commands and other information.|按 ? 查看指令列表和其他信息。
Press Esc to close, arrows/pgup/pgdn to scroll.|按 Esc 关闭，用方向键或 PgUp/PgDn 滚动。
Press any key to continue.|按任意键继续。
Press any key to exit.|按任意键退出。
Press Enter to continue.|按回车继续。
Press SPACE to continue.|按空格继续。
You can later reread messages with Ctrl-P.|可按 L 回看消息。
--more--|--空格继续--
Welcome back|欢迎回来
You have gained a level!|你升级了！
Your experience leads to an increase in your attributes!|你的经验使你可以提升一项属性！
Increase (S)trength, (I)ntelligence, or (D)exterity?|选择属性 [S] 力量 [I] 智力 [D] 敏捷
You have reached level|你已升至等级
You feel stronger.|你变强了。
You feel clever.|你更聪明了。
You feel agile.|你更敏捷了。
You start putting on your armour.|你开始穿戴护甲。
You start removing your armour.|你开始脱下护甲。
You finish putting on|你穿好了
You finish taking off|你脱下了
You are now empty-handed.|你现在空着双手。
You are empty-handed.|你现在空着双手。
You are now wielding|你现在手持
You have identified|你鉴定出了
You read|你阅读了
You hear a shout!|你听到一声喊叫！
You hear a shout for help!|你听到一声呼救！
You hear a distant slurping noise.|你听到远处传来啜饮声。
You see here|这里有
You enter a teleport trap!|你踏入了传送陷阱！
You suddenly lose the ability to move!|你突然动弹不得！
You can move again.|你又能行动了。
You die...|你死了……
You have escaped!|你逃出了地牢！
You don't currently have any abilities.|你现在没有可用能力。
Ability - do what?|使用哪项能力？
Cost|消耗
Failure|失败率
Instant|瞬发
Build terrain|建造地形
Set terrain to build|选择建造的地形
Clear terrain to floor|将地形清为空地
toggle between ability selection and description.|切换能力选择与说明
describe selected|查看选中项详情
equip|装备
unequip|卸下
wield|持用
wear|穿戴
gear slots|装备栏位
Gear|装备
Hand Weapons|手持武器
armour|护甲
jewellery|首饰
potions|药水
scrolls|卷轴
wands|魔杖
missiles|投掷物
talismans|变形护符
miscellany|杂物
evocables|可唤起物品
go to first with|跳至首项按
Adjust which item?|要调整哪件物品的快捷键？
Zap which item?|使用哪支魔杖？
Equip or unequip which item?|要装备或卸下哪件物品？
Equip which item?|要装备哪件物品？
Unequip which item?|要卸下哪件物品？
Wield or unwield which item (- for none)?|要持用或放下哪件物品？按 - 空手。
Wield which item (- for none)?|要持用哪件物品？按 - 空手。
Wear or take off which item?|要穿上或脱下哪件物品？
Wear which item?|要穿戴哪件物品？
Read which item?|要阅读哪件物品？
Drink which item?|要喝哪瓶药水？
Evoke which item?|要唤起哪件物品？
Take off which piece of armour?|要脱下哪件护甲？
Remove which piece of jewellery?|要取下哪件首饰？
Inscribe which item?|要给哪件物品题字？
Identify which item?|要鉴定哪件物品？
to view known items|查看已知物品
Enchant which item?|要给哪件物品附魔？
Quiver which item?|要把哪件物品设为快捷使用？
Drop what?|要丢弃什么？
What do you want to examine?|要查看什么？
What do you want to remember?|要记住什么？
Enter name of item (or ITEM spec)|输入物品名称或生成参数
Which item class (ESC to exit)?|选择物品类别（Esc 退出）
ESC to exit|Esc 退出
Esc to abort|Esc 取消
for none|不选""".splitlines())

PHRASES.update(dict(line.split('|',1) for line in """There are no victims visible. Siphon anyway?|视野内没有可汲取的目标，仍要汲取吗？
Replace your current stack?|要替换当前牌堆吗？
There's fewer than three cards, still triple draw?|剩余的牌不足三张，仍要三选一吗？
Keep equipping yourself?|继续穿戴装备吗？
Keep transforming yourself?|继续变形吗？
Keep imbuing your servitor?|继续向侍从传授法术吗？
Keep disrobing?|继续脱下护甲吗？
Keep removing your equipment?|继续卸下装备吗？
You can't see anything, release a tremorstone anyway?|视野内没有目标，仍要释放震颤石吗？
You can't see anything. Try to condense clouds anyway?|视野内没有目标，仍要尝试凝聚云雾吗？
There's no one hasty visible. Invoke Slouch anyway?|视野内没有高速目标，仍要发动懒惰神力吗？
Your vengeful prayer will end if you leave here. Continue?|离开这里会结束复仇祷告，继续吗？
There are no visible enemies. Unleash your apocalypse anyway?|视野内没有敌人，仍要发动天启吗？
You can't see any enemy this would conceal you from. Use anyway?|视野内没有能被此效果蒙蔽的敌人，仍要使用吗？
Still begin transforming?|仍要开始变形吗？
Enter transporter anyway?|仍要进入传送器吗？
You will be unable to climb back up again until you either destroy or join the power ruling this place. Continue?|除非摧毁或加入统治这里的势力，否则将无法原路返回。要继续吗？
If you enter this portal you might not be able to return immediately. Continue?|进入这座传送门后可能无法立即返回。要继续吗？
If you enter this portal, the magical contamination on the other side will temporarily mutate you thrice. Continue?|门后的魔法污染会让你暂时变异三次。要继续吗？
Put travel exclusion on door? (Y/n)|把这扇门设为禁行区吗？
Casting this now could dangerously contaminate you. Continue?|现在施法可能造成严重的魔法污染。继续吗？
You might harm nearby allies! Ignite poison anyway?|可能伤害附近的盟友！仍要点燃毒素吗？
You can't see anything there. Cast anyway?|那里看不到任何东西，仍要施法吗？
You can't see a target there. Cast anyway?|那里没有可见目标，仍要施法吗？
You cannot see any enemies that you can affect. Speak a word of chaos anyway?|视野内没有能受到影响的敌人，仍要说出混沌之言吗？
This transformation would significantly lower your maximum hit points. Transform anyway?|这次变形会大幅降低生命上限。仍要变形吗？
Becoming undead will pull you out of death's doorway! Transform anyway?|变成亡灵会解除死亡之门！仍要变形吗？
Leaving this form will destroy all of your potions of mist! Transform anyway?|离开当前形态会摧毁所有迷雾药水！仍要变形吗？
This isn't a valid feature mimic. Create it anyway?|这种地形拟态无效，仍要创建吗？
Force level to be mappable?|强制允许绘制本层地图吗？
Warning: this is an encompass vault not designed for this location; placing it with &P may result in crashes and save corruption. Continue?|警告！这座整层建筑不适合当前位置，强行放置可能导致崩溃或存档损坏。继续吗？
Is already a randart; wipe and re-use?|这已经是随机神器，要清除属性并重新生成吗？
Try making this Trove use an item (or a different item)?|尝试改用其他物品开启宝藏密室吗？
Make this portal take your piety?|要把虔诚设为传送门的代价吗？
Run diagnostic on inventory?|检查背包中的物品吗？
Run diagnostic on floor?|检查地上的物品吗？
The barbs in your skin will harm you if you move. Continue?|移动会让皮肤里的倒刺造成伤害。继续吗？
You cannot afford this item; travel there anyway? (y/N)|金币不足，仍要前往商店吗？
To do this, you must remove one of the following items:|必须先卸下以下一件装备。
(? for menu, Esc to cancel)|按 ? 打开菜单，Esc 取消。
Purchase which blessing?|要购买哪种赐福？
Fund which merchant?|要资助哪位商人？
Adjust which item?|要调整哪件物品的快捷键？
Increase (s)trength, (i)ntelligence, or (d)exterity?|请选择要提升的属性。
Retreat in which direction?|要向哪个方向撤退？
Pick up how many?|要拾取多少？
Drop how many?|要丢弃多少？
Delete which waypoint? (* - delete all, Esc - exit)|删除哪个路标？星号删除全部，Esc 退出。
Assign waypoint to what number?|分配哪个路标编号？
What species would you like to be now?|要变成哪个种族？
What summon longevity (1 to 6)?|召唤持续时间为多少？可选 1 到 6。
What action should Xom take? (Blank = any)|兹姆要采取什么行动？留空随机。
Which skill (by name)?|请输入技能名称。
Which monster by name?|请输入怪物名称。
Which rune (ESC to exit)?|选择符文，Esc 退出。
Which item class (ESC to exit)?|选择物品类别，Esc 退出。
Make which kind of shop?|要创建哪类商店？
Which form (ESC to exit)?|选择形态，Esc 退出。
Which field (Esc to exit)?|选择字段，Esc 退出。
Change which field (ESC to exit)?|选择要修改的字段，Esc 退出。
Which summon type (ESC to exit)?|选择召唤类型，Esc 退出。
Edit which duration (ESC to exit)?|选择要调整的持续效果，Esc 退出。
What kind of item would you like to get acquirement stats on (ESC to exit)?|选择要统计的物品类别，Esc 退出。
Shift-Dir - straight line|Shift 加方向键沿直线瞄准
Q - select action|Q 选择动作
v - describe|v 查看详情
. - travel|句号前往
Make the monster (S)hout or (T)alk?|让怪物喊叫还是说话？
(A)ttack or (D)efence?|模拟进攻还是防御？
(C)reate, create (T)emporary, or (L)oad bones file?|创建、临时创建或载入幽灵文件？
How much gold?|金币数量是多少？
How many heads?|头部数量是多少？
How many iterations?|要模拟多少次？
Number of repetitions?|重复多少次？
To what level?|调整到多少级？
New value?|新数值是多少？
Enter command to be repeated:|输入要重复的命令。
Use which ability? (? or * to list)|使用哪项能力？按 ? 或 * 查看列表。
Cast which spell? (? or * to list)|施放哪个法术？按 ? 或 * 查看列表。
Confirm with . or Enter, or press ? or * to list all spells.|按句号或回车施放，按 ? 或 * 查看全部法术。
Where to?|要去哪里？
Save game and return to main menu?|保存游戏并返回主菜单吗？
Are you sure you want to leave the Dungeon?|确定离开地牢吗？
Enter anyway?|仍要进入吗？
Continue?|继续吗？
Use anyway?|仍要使用吗？
Open it anyway?|仍要打开吗？
Cast it anyway?|仍要施法吗？
Attack anyway?|仍要攻击吗？
Breathe anyway?|仍要吐息吗？
Stomp anyway?|仍要践踏吗？
Pray anyway?|仍要祈祷吗？
This could place you under penance!|这可能招致神罚！
This would place you under penance!|这会招致神罚！""".splitlines()))

def prompts(s):
    for pat,repl in (
        (r"\bYou (?:aren't carrying any|don't have any|are not carrying any|have no) ([^.!?\n]+)([.!])",r'你没有\1\2'),
        (r'You cannot read scrolls while ([^!]+)!',r'处于\1状态时无法阅读卷轴！'),
        (r'Confirm with "([^"]+)"',r'输入“\1”确认'),
        (r'Unknown command: ([^.\n]+)\.',r'未识别的指令 “\1”，请检查按键大小写。'),
        (r'\b(?:Uppercase|uppercase) ([A-Z])\b',r'大写 \1'),
        (r'\bYou have reached level (\d+)!',r'你已升至 \1 级！'),
        (r'Your (.+?) skill increases to ([\d.]+)!',r'你的\1技能提升至 \2！'),
    ):
        s=re.sub(pat,repl,s)
    return s
