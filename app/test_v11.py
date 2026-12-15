"""Regression checks for localized 0.35 messages and nested menus."""
import unittest
import re
import textwrap
import math
import play
import combat_fx
import feedback
import interaction
import localize
import shop


class Regression(unittest.TestCase):
    def test_transformed_player(self):
        rows=[' '*90 for _ in range(32)]
        rows[2]=' '*37+'Health: 14/40'
        rows[8]=' '*37+'Noise: 0   Time: 1640.7'
        for glyph in '@bpD#W':
            rows[10]=' '*16+glyph+' '*73
            rows[-1]='_ZVIEW1|D:4|floor|END|Gang|0/1/106'
            self.assertEqual(play.marker(rows)[2],'D:4')
            self.assertTrue(play.map_hud(rows))
            rows[-1]='Really walk into a trap?'
            self.assertIsNone(play.marker(rows))
            self.assertEqual(play.event_lines(rows),[rows[-1]])
        rows[2]=''
        self.assertFalse(play.map_hud(rows))
        self.assertIsNone(play.marker(rows))

    def test_spores_and_polymorph(self):
        lines=['Robin throws something at you!', 'The goblins go into a battle-frenzy!',
               'The goblin goes into a battle-frenzy!', 'The sleepcap releases spores at you.',
               'You are engulfed in a cloud of soporific spores!', 'You fall asleep.']
        for msg in lines+['You wake up.','You are engulfed in a cloud of dizzying spores!',
                'You no longer feel able to rampage towards enemies.',
                'You feel ready to rampage towards enemies.', 'Your transformation is almost over.',
                'Your third eye opens! You can see so much more now....',
                'Your +0 boots of rampaging meld into your body.',
                'Your +0 boots of rampaging unmeld from your body.',
                'Bat Fly','Teeth','Robin (wand, polearm)','4 goblins (1 launcher, strong)',
                'a +0 war axe (melded)','You are more poisoned.']:
            with self.subTest(msg=msg):
                self.assertNotRegex(localize.translate(msg),'[a-zA-Z]')
        panel=play.popup(lines+['--more--'],True,90,24,1,1)
        self.assertIn('催眠孢子云',panel)
        self.assertIn('你睡着了',panel)
        self.assertNotRegex(re.sub(r'\033\[[0-9;?]*[a-zA-Z]','',panel),'[a-zA-Z]')

    def test_encounter_text(self):
        text='甲'*44+'头盔、长棍和变形魔杖。'
        wrapped=list(play.item_zh.wrap(text,86))
        self.assertEqual(''.join(wrapped),text)
        self.assertTrue(all(play.wcswidth(line)<=86 for line in wrapped))
        raw=(play.c.GAME/'dat/database/montitle.txt').read_text('utf8')
        titles=re.findall(r'^.+ title\n+(.+)',raw,re.M)
        self.assertEqual(len(titles),88)
        for title in titles:
            for subject in ('He is','She is','They are','It is'):
                msg=f'You encounter {title}. {subject} wielding a +0 trident, wearing a +0 helmet and carrying a wand of polymorph.'
                with self.subTest(title=title,subject=subject):
                    rows=textwrap.wrap(msg,89)
                    full=localize.message(msg,'Gang')
                    self.assertNotRegex(full,r'[A-Za-z]')
                    self.assertIn('手持+0 三叉戟，穿戴+0 头盔，携带变形魔杖',full)
                    self.assertEqual(''.join(map(localize.translate,play.event_zh.joined(rows))).replace(' ',''),
                                     full.replace(' ',''))
        rows=['You rampage towards the sleepcap!',
              'You encounter Robin of the Strong Arm. They are wielding a +0 trident, wearing a +0',
              'helmet and carrying a wand of polymorph.','--more--']
        for width,height in [(90,24),(144,36)]:
            panel=play.popup(rows,True,width,height,1,1)
            display=re.sub(r'\033\[[0-9;?]*[a-zA-Z]','',panel)
            self.assertNotRegex(display,'[a-zA-Z]')
            for word in ('你冲向催眠菇','强臂罗宾','三叉戟','头盔','变形魔杖'):
                self.assertIn(word,display)
        for msg in ['You encounter a goblin. It is wielding a +0 club and carrying a +0 sling.',
                    'He is wielding a +0 sling and carrying a +3 spectral quarterstaff.',
                    'It is wearing an embroidered robe and a +4 helmet.',
                    'She is wielding a +2 short sword of distortion and quivering curare-tipped darts.',
                    "Robin's bangles clink loudly.",'The goblin completely misses you.',
                    'Robin says, "Kneel, worm!"']:
            self.assertNotRegex(localize.translate(msg),'[A-Za-z]')

    def test_tab_bearings(self):
        game=play.Game.__new__(play.Game)
        game.x,game.y=48,42
        game.combat=combat_fx.Combat()
        for d,(dx,dy) in enumerate(play.e.DIRECTIONS):
            game.face(dx,dy)
            self.assertEqual(game.direction,d)
            self.assertAlmostEqual(game.state[2],d)
        game.face(-2,-1)
        self.assertAlmostEqual(game.state[2],math.atan2(-1,-2)*4/math.pi%8)
        self.assertEqual(game.direction,5)
        before=game.state
        self.assertEqual(game.key_for('\t'),'\t')
        self.assertEqual(game.auto_origin,(48,42))
        self.assertEqual(game.state,before)
        game.key_for('d')
        self.assertIsNone(game.auto_origin)
        self.assertEqual(game.state,(48,42,6))

    def test_portal_notices(self):
        data=play.c.GAME/'dat'
        defaults=(data/'dlua/lm_tmsg.lua').read_text('utf8')
        count=0
        for path in (data/'des/portals').glob('*.des'):
            src=path.read_text('utf8')
            block=re.search(r'initmsg\s*=\s*\{(.*?)\}',src,re.S)
            if not block:continue
            count+=1
            with self.subTest(portal=path.stem):
                parts=re.findall(r'"([^"]*)"',block[1])
                announcement=parts[0]+' '+''.join(parts[1:])
                lines=[parts[0],*textwrap.wrap(''.join(parts[1:]),89),'--more--']
                display=['']*32
                display[2]=' '*37+'Health: 33/33'
                display[21:21+len(lines)-1]=lines[:-1]
                display[-1]=' --more--'
                self.assertEqual(play.event_lines(display),lines)
                self.assertNotRegex(localize.translate(announcement),'[a-zA-Z]')
                for guide in ('','notice'):
                    panel=play.popup(lines if not guide else lines[:-1],True,90,24,1,1,guide=guide)
                    self.assertIn('限时入口',panel)
                    self.assertIn('继续 (空格)',panel)
                    self.assertNotRegex(re.sub(r'\033\[[0-9;?]*[a-zA-Z]','',panel),'[a-zA-Z]')
                for field in ('finalmsg','disappear'):
                    match=re.search(field+r"""\s*=\s*((?:["'][^"']+["'](?:\s*\.\.\s*)?)+)""",src)
                    if match:
                        msg=''.join(re.findall(r"""["']([^"']+)["']""",match[1]))
                        self.assertNotRegex(localize.translate(msg.replace('$F{The}','The portcullis')),'[a-zA-Z]')
                verb=re.search(r"verb = '([^']*)'",src)[1]
                noun=re.search(r"noisemaker = '([^']+)'",src)[1]
                ranges=re.search(r'ranges = \{(.*?)\n\s*\}\s*\n',src if 'ranges = {' in src else defaults,re.S)
                tones=re.findall(r"\d+,\s*'([^']*)'",ranges[1])
                self.assertEqual(len(tones),5)
                for tone in tones:
                    for where in ('a very distant {}','a distant {}','a {} nearby','a {} very nearby','a {}'):
                        msg='You hear the '+tone+verb+' of '+where.format(noun)+'.'
                        self.assertNotRegex(localize.translate(msg),'[a-zA-Z]')
        self.assertEqual(count,11)

    def test_messages(self):
        cases=[
            ("LOW HITPOINT WARNING", "生命垂危"),
            ("The ball python constricts you.", "缠紧了你"),
            ("The ball python looks weaker.", "虚弱"),
            ("The arrow completely misses the dart slug.", "完全没有击中"),
            ("You block the rat's attack.", "挡住了老鼠的攻击"),
            ("You furiously retaliate!", "奋起反击"),
            ("Your headbutt misses the rat.", "头槌没有击中"),
            ("You have 8 tentacles available for constriction.", "触手 8 条"),
            ("You recover from your berserk rage.", "狂暴状态结束"),
            ("Found four items.", "4 件物品"),
            ("As you open the gate, it creaks loudly!", "吱嘎声"),
            ("The bat leaves your sight.", "离开了你的视野"),
            ("Key pressed, stopping explore.", "中止自动探索"),
            ("You pick up a book of Flames and begin reading...", "火焰之书，开始阅读"),
            ("You pick up a manual of Axes and begin studying.", "斧系技能手册，开始研习"),
            ("Put on or remove which piece of jewellery?", "戴上或取下"),
            ("...and a larval oxfire beast leaps out!", "幼生蛮牛火焰异兽"),
        ]
        for source,expected in cases:
            with self.subTest(source=source):
                self.assertIn(expected,localize.translate(source))

    def test_openings(self):
        path=play.c.GAME/'dat/database/miscname.txt'
        src=[s for b in path.read_text('utf8').split('%%%%') if b.strip().startswith('welcome_spam')
             for s in b.strip().splitlines()[1:] if s.strip()]
        self.assertEqual(len(src),len(feedback.OPENING))
        for s,(_,expected) in zip(src,feedback.OPENING):
            with self.subTest(source=s):
                sample=s.removeprefix('@welcome_spam@ ').replace('@_great_adj_@','great')
                sample=sample.replace('@_halloween_things_@','ghosts and spectres').replace('@_lowly_@','frog')
                self.assertEqual(localize.translate(sample),expected)

    def test_history(self):
        messages=['ZOBJJSSACaC1CafQ|','_ZVIEW17|D:1|end|','||||','Press: ? - help, Shift-Dir',
                  'Aim: a ball python (constricting you,','chance to affect: 64%)',
                  'The ball python looks weaker.']
        self.assertEqual(feedback.clean(messages),messages[-1:])

    def test_return(self):
        scroll=['A parchment of Pain','','Stash search prefixes: book']+['']*29
        self.assertEqual(shop.page(scroll,'shop_spell'),'shop_detail')
        self.assertEqual(interaction.classify(['Quiver which action?','',''],'aim',False),'picker')
        self.assertEqual(interaction.classify(['','','Health: 13/19'],'manual',False),'')

if __name__=='__main__':
    unittest.main()
