"""UI regression checks against the bundled console layout."""
import re
import unittest
from types import SimpleNamespace
import play
import interaction
import localize
import pyte
from dashboard import Dashboard
from wcwidth import wcswidth

def screen(*lines):
    return list(lines)+['']*(32-len(lines))

class Interface(unittest.TestCase):
    def test_dock(self):
        d=Dashboard()
        for d.english in (False,True):
            for cols in range(90,236):
                width=cols-min(37,cols-53)-2
                output=d.dock(0,0,width)
                labels=[s.strip() for s in re.split(r'\033\[[\d;]*[mH]',output) if s.strip()]
                self.assertEqual(len(labels),8)
                self.assertEqual(len(d.hits),8)
                for (x,y,size,key),label in zip(d.hits,labels):
                    self.assertIn(key,label)
                    self.assertEqual(label.count('('),label.count(')'))
                    self.assertLessEqual(wcswidth(label),size)
                    self.assertLessEqual(x+size,width)

    def test_confirmation(self):
        d=Dashboard()
        for d.english in (False,True):
            lines=screen('Choose an item to acquire','a - 838 gold pieces')
            interaction.draw(d,lines,'acquire',90,32,None)
            self.assertIn('a',[h[-1] for h in d.hits])
            lines[2]='Acquire this item? (y/N)'
            interaction.draw(d,lines,'acquire',90,32,None)
            self.assertEqual({h[-1] for h in d.hits},{'y','n','\x1b'})

    def test_nested(self):
        for heading,kind in [('Identify which item?', 'picker'),('Enchant which armour?', 'picker'),
                             ('Choose an item to acquire','acquire'),('Your spells (forget)','forget')]:
            self.assertTrue(interaction.secondary(screen(heading)))
            self.assertEqual(interaction.classify(screen(heading),'',False),kind)
        for heading,kind in [('The floor.','location'),('Lookup information about','lookup'),
                             ('Interlevel Travel (D:1)','travel_help'),('Searching the stash-tracker','search_help')]:
            self.assertEqual(interaction.classify(screen(heading),'',False),kind)
        self.assertEqual(interaction.before_game(screen('Initialization log:'),''),'arena_log')

    def test_lists(self):
        d=Dashboard()
        for group,tab,heading in [('X',2,'Visible Monsters (select to target)'),
                                  ('X',2,'Visible Features (select to view)'),
                                  ('i',2,'Items not yet recognised:'),('i',1,'Unequip which item?')]:
            s=pyte.Screen(90,32)
            pyte.Stream(s).feed('\r\n'.join([heading]+[c+' - a rat' for c in 'abcdefghijklmnopqrstuvwxyz']))
            d.open(group,tab)
            d.observe(screen('Initial menu'))
            d.observe(s.display)
            self.assertTrue(d.root)
            for d.english in (False,True):
                for rows in (32,36,37):
                    d.compact(SimpleNamespace(),s,90,rows)
                    keys=[k for x,y,w,k in d.hits if y<rows]
                    for key in ('item:a','item:z','\x1b','\x1b[6~'):
                        self.assertIn(key,keys)

    def test_events(self):
        for msg,word in [('You fall into a shaft and drop 2 floors!','2 层'),
                         ('Your Shields skill increases to level 4!','盾牌'),
                         ('You are caught in a web!','蛛网'),
                         ('Spend multiple turns changing equipment while a goblin is nearby?','多个回合')]:
            self.assertIn(word,localize.message(msg,'Test'))
        for tail in ('place is true...', "Zot, you'll be a failure."):
            self.assertNotIn(tail,localize.message(tail+' Press ? for a list of commands and other information.','Test'))

    def test_monster_dialogue(self):
        rows=['The killer bee stings you. x2','You encounter Pikel, Merchant of Souls and a lemure.',
              'The killer bee buzzes angrily. Bes Kemwar writhes about, and something',
              'writhes within you. Your spellpower is reduced.','--more--']
        for text in [localize.message(' '.join(rows[:-1]),'Gang'),play.popup(rows,True,90,24,1,1)]:
            text=re.sub(r'\033\[[0-9;?]*[a-zA-Z]','',text)
            self.assertNotRegex(text,'[a-zA-Z]')
            for phrase in ('蜇了你','灵魂商人和劣魔','嗡嗡叫','蠕动','法术威力'):
                self.assertIn(phrase,text)
        msg='You encounter 2 orcs, an orc wizard and Robin of the Strong Arm.'
        self.assertIn('兽人、兽人法师和强臂罗宾',localize.translate(msg))
        self.assertIn('stings you',play.popup(rows,False,90,24,1,1))

    def test_monster_templates(self):
        import monster_events as events
        for phrase in events.EVENTS:
            msg=phrase if phrase.startswith(('You ','Your ','Living ','Blessed ','Something ','A ')) else 'The rat '+phrase
            self.assertNotRegex(localize.translate(msg),'[a-zA-Z]',msg)
        for verb in events.ATTACKS:
            for target in ('you','the rat'):
                self.assertNotRegex(localize.translate('The killer bee '+verb+' '+target+'.'),'[a-zA-Z]')
        self.assertIn('喷吐火焰',localize.translate('The dragon breathes fire at you.'))

    def test_travel_meters(self):
        from dashboard import filled_cells
        g=play.Game.__new__(play.Game)
        g.state=(20,20,0)
        g.clock='37.0'
        g.travel_clock='38.0'
        g.hptext,g.mptext='9/10','5/6'
        g.visible_meters=None
        rows=screen('','','Health: 10/10','Magic: 6/6')
        rows[8]='Time: 38.0'
        rows[10]=' '*16+'@'
        g.viewport=rows[:]
        self.assertTrue(g.travel_frame(rows))
        self.assertEqual(g.visible_meters,('10/10','6/6'))
        self.assertEqual((g.hptext,g.mptext),('9/10','5/6'))
        self.assertEqual(filled_cells(g.visible_meters[0],36),36)
        self.assertIn('10/10',play.hud_meters(g,1,1,54))
        rows[3]='Magic:'
        rows[2]='Health: 8/10'
        self.assertTrue(g.travel_frame(rows))
        self.assertEqual(g.visible_meters,('8/10','6/6'))

if __name__=='__main__':unittest.main()
