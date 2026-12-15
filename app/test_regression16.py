"""Regression checks for turn ownership, localized text and menu hit regions."""
import unittest
from types import SimpleNamespace
from collections import defaultdict
import play
import localize
import interaction
import menu_zh
import session
from dashboard import Dashboard

def rows(*lines):
    return [s.ljust(90) for s in lines]+[' '*90]*(32-len(lines))

class Regression16(unittest.TestCase):
    def test_level_prompt_with_trail(self):
        g=session.Game.__new__(session.Game)
        g.x,g.y=46,34
        g.state=(46,34,0)
        g.world=SimpleNamespace(grid=defaultdict(lambda:'.'),padded=defaultdict(lambda:'.'))
        r=rows('','','Health: 20/24','Magic: 2/2')
        r[8]='Time: 829.0'.ljust(90)
        r[10]=(' '*16+'@').ljust(90)
        r[11]=(' '*16+chr(96)).ljust(90)
        r[30]=' Increase (S)trength, (I)ntelligence, or (D)exterity?'
        g.viewport=r[:]
        g.clock='827.9'
        for g.travel_clock in ('','829.0'):
            self.assertFalse(g.travel_frame(r))
            self.assertFalse(g.travel_clock)
        d=Dashboard()
        play.popup(play.event_lines(r),True,90,24,1,1,d)
        self.assertEqual({k for x,y,w,k in d.hits},{'S','I','D'})

    def test_lookups(self):
        d=Dashboard()
        for en in (False,True):
            d.english=en
            for group in ['Describe which?', 'Describe which? (CTRL-S to sort by name)']:
                r=rows(group,' D - Dungeon        T - Temple',' 6 - Ice Cave       7 - Volcano',' ! - Gauntlet       " - Arena')
                self.assertEqual(interaction.classify(r,'detail',False),'lookup')
                interaction.draw(d,r,'lookup',90,32,None)
                self.assertEqual([h[-1] for h in d.hits[1:]],list('DT67!"'))
                for x,y,w,k in d.hits:self.assertEqual(d.point(x+w//2,y),k)
        d.english=False
        r=rows('Describe which?',' a - Air magic',' b - Alchemy')
        out=interaction.draw(d,r,'lookup',90,32,None)
        self.assertIn('风系魔法',out)
        self.assertNotIn('a - 能力',out)
        self.assertEqual(interaction.classify(rows('A killer bee.','','Max HP: ~16'),'lookup',False),'detail')
        self.assertEqual(interaction.classify(rows('Seeded DCSS version 0.35.0 (console) character file.'),'system',False),'dump')

    def test_full_search(self):
        for height in (32,33,34,44):
            d=Dashboard()
            r=rows('31 matches: view [toggle: !]',*[f' {c} - [D:1] a club' for c in 'abcdefghijklmnopqrstuvwxyzABCD'],'[Up|Down] select [PgDn|>] page down')
            interaction.draw(d,r,'search',90,height,None)
            keys={k for x,y,w,k in d.hits if 0<=y<height and x+w<=90}
            self.assertTrue({'a','D','!','/','=','\x1b[5~','\x1b[6~','\x1b'}<=keys)

    def test_repeated_hotkeys(self):
        d=Dashboard()
        keys='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZabcdefgh'
        lines=rows('Describe which?',*[f' {a} - First   {b} - Second' for a,b in zip(keys[::2],keys[1::2])],'[Up|Down] select [PgDn|>] page down')
        interaction.draw(d,lines,'lookup',90,32,None)
        self.assertEqual(d.point(4,1),'a')
        self.assertEqual(d.point(18,1),'b')
        self.assertEqual(d.point(4,27),'\x1b[H'+'\x1b[B'*26+'\r')
        self.assertEqual(d.point(18,27),'\x1b[H'+'\x1b[B'*26+'\x1b[C\r')

    def test_cast_and_messages(self):
        g=session.Game.__new__(session.Game)
        g.combat=SimpleNamespace()
        g.log_en=''
        self.assertEqual(g.key_for('Z'),'z')
        g.log_en="You can't see any susceptible monsters within range! (Use Z to cast anyway.)"
        self.assertEqual(g.key_for('Z'),'Z')
        self.assertIn('再按 Z',localize.translate(g.log_en))
        for text in ['You open the large door.', 'The goblin opens the door.', 'Your off-hand punch misses the goblin.',
                     'The frilled lizard unfolds its giant frill.', 'You pick up a parchment of Momentum Strike and begin reading...']:
            self.assertNotRegex(localize.translate(text),'[a-zA-Z]')
        self.assertIn('火焰',menu_zh.spell_note('Miscasting this spell causes magic contamination and also deals up to 39 irresistible or fire damage.'))

if __name__=='__main__':unittest.main()

