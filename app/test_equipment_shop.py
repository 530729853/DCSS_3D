"""Run with runtime/python.exe -X utf8 -B app/test_equipment_shop.py."""
import re
import textwrap
import unittest

import play
import item_zh
import localize
import shop
from dashboard import Dashboard


class EquipmentShopTest(unittest.TestCase):
    def test_database_egos(self):
        database=play.c.GAME/'dat/descript/egos.txt'
        count=0
        for entry in database.read_text('utf8').split('%%%%'):
            if not entry.strip():continue
            name,body=entry.strip().split('\n',1)
            full,short=re.match(r'(.+?) \((.*?)\)',name).groups()
            label="'Of "+full+"': " if 'armour ego' in name else short.capitalize()+':     '
            body=' '.join(body.split('{{')[0].split())
            with self.subTest(name=name):
                self.assertIn(short.lower(),item_zh.TAGS)
                variants=[body]
                if full=='pain':
                    variants.append(body+' Trog prevents you from unleashing this effect.')
                for variant in variants:
                    lines=['a - an item.','']+textwrap.wrap(label+variant,78,break_on_hyphens=False)
                    lines+=['','(w)ear, (d)rop, (=)adjust, or (i)nscribe.']
                    data=item_zh.detail_rows(lines,localize.translate)
                    result=''.join(data.get(i,lines[i]) for i in range(2,len(lines)-2))
                    self.assertIn(item_zh.descriptions()[variant],result)
                    self.assertNotRegex(result,'[a-zA-Z]{3}')
            count+=1
        self.assertEqual(count,80)

    def test_talisman(self):
        base=next(k for k in item_zh.descriptions() if k.startswith('A small charm bearing the likeness'))
        for suffix,expected in [(', but be warned - creatures perceived this way will perceive you back.','也能看到你'),
                                (' (but your own vision is already as long as possible).','视野已达上限')]:
            lines=['d - a vision talisman.','']+textwrap.wrap(base+suffix,88)+[
                '__________','     Skill   Glimmer Dmg','Cur   0.0        1d3',
                'Int: +3             LoS: +1             SInv: +','Melds: Helmet, Gloves, Ring',
                '__________','Your skill:    0.0; use (s) to set 7.0 as a target for Shapeshifting.',
                '','(p)ut on, (d)rop, (=)adjust, or (i)nscribe.']
            data=item_zh.detail_rows(lines,localize.translate)
            result=''.join(data.get(i,line) for i,line in enumerate(lines))
            for term in [expected,'微光伤害','1d3','视野: +1','训练目标设为 7.0']:
                self.assertIn(term,result)
            self.assertNotRegex(result,'[a-zA-Z]{2}')

    def test_shop(self):
        lines=['']*32
        lines[0]="Welcome to Equdwarn's Jewellery Shop! What would you like to do?"
        lines[1]=' a +  260 gold   a ring of magical power (unknown)'
        lines[-3]='You have 10000 gold pieces. After the purchase, you will have 9740 gold pieces.'
        lines[-2]='[Esc] exit    [!] buy|examine items   [a-g] mark item for purchase'
        lines[-1]='[/] sort (price)   [Enter] buy marked items   [A-G] put item on shopping list'
        self.assertEqual(shop.page(lines,'view'),'shop')
        dash=Dashboard()
        for width,height in [(90,32),(235,64)]:
            frame=shop.draw(dash,lines,width,height,False)
            for term in ('首饰店','魔力戒指','购买已选商品','9740'):self.assertIn(term,frame)
            self.assertEqual({hit[-1] for hit in dash.hits},{'a','A','!','/','\r','\x1b'})
            for x,y,w,k in dash.hits:
                dash.point(x+w-1,y)
                self.assertEqual(dash.hit(),k)
        lines[-4]='Purchase items for 260 gold?  (y/N)'
        self.assertIn('确认购买',shop.draw(dash,lines,90,32,False))
        self.assertEqual([hit[-1] for hit in dash.hits],['y','n'])


if __name__=='__main__':unittest.main()
