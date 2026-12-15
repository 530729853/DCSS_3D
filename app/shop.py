"""First-person overlay for the native 0.35 store. All prices and choices come from Crawl."""
import re
from dashboard import at, PAPER, RAIL, HOT, GOLD, PALE, AQUA, MUTED
import localize as zh
import item_zh,menu_zh

STOCK=re.compile(r'^\s*([a-z])\s+([-+$*])\s+(\d+) gold\s+(.+)')
TYPES={'Jewellery':'首饰','Armour':'护甲','Weapon':'武器','Antique Armour':'古董护甲','Antique Weapon':'古董武器','Book':'书籍','Magic Scroll':'魔法卷轴','General':'杂货','Assorted Antiques':'古董店','Distillery':'药剂店'}
def title(name):
    owner,sep,kind=name.partition("'s ")
    if not sep:return zh.translate(name)
    for key in sorted(TYPES,key=len,reverse=True):
        if kind==key or kind.startswith(key+' '):
            return owner+' 的'+TYPES[key]+('店' if not TYPES[key].endswith('店') else '')
    return owner+' 的'+zh.translate(kind)

def page(lines,previous):
    if lines[0].strip().startswith('Welcome to ') and any('buy|examine items' in x for x in lines):
        return 'shop'
    if 'Health:' not in lines[2] and previous in ('shop','shop_detail','shop_spell'):
        if any('Stash search prefixes:' in x or 'Menu/colouring prefixes:' in x for x in lines):return 'shop_detail'
        if lines[0].strip() in menu_zh.spells:return 'shop_spell'

def message(s):
    s=re.sub(r'You have (\d+) gold pieces?( and a voucher)?\.',lambda m:'持有 '+m[1]+' 金币'+(' 和一张购物券' if m[2] else ''),s)
    for pattern,result in (
        (r'After the purchase, you will have (\d+) gold pieces?\.',r'购后剩余 \1 金币'),
        (r'You are short (\d+) gold pieces? for the purchase\.',r'还差 \1 金币'),
        (r'Purchasing will use your shop voucher and (\d+) gold pieces?\.',r'需使用购物券和 \1 金币'),
        (r'Purchase items(.*?) for (\d+) gold\?',r'花费 \2 金币购买\1商品吗？'),
        (r'This will use your shop voucher\.',r'会消耗购物券。'),
        (r"You don't have enough money\.",'金币不足。'),
        (r' in shopping list','清单中的'),(r' in your shopping list','清单中的')):
        s=re.sub(pattern,result,s)
    return zh.translate(s)

def draw(dash,lines,cols,rows,detail,focus=None):
    dash.hits.clear()
    en=dash.english
    tr=lambda s:s if en else zh.translate(s)
    out=[]
    if detail:
        spell=lines[0].strip() in menu_zh.spells
        data={} if en else item_zh.detail_rows(lines,zh.translate,shop=not spell) or {}
        text=[data.get(i,line.rstrip()) for i,line in enumerate(lines)]
        text=[s for s in text if s.strip()]
        w=min(96,cols)
        x=(cols-w)//2
        y=(rows-len(text)-1)//2 if rows>len(text) else 0
        for j,s in enumerate(text):
            out.append(at(x,y+j,' '*((w-90)//2)+s,GOLD if not j else PALE,PAPER,w))
            if not spell and (m:=re.match(r'\s*([A-Za-z]) - ',s)):dash.hits.append((x,y+j,w,m[1]))
        if len(text)<rows:out.append(dash.button(x,y+len(text),w,'\x1b','Back (Esc)' if en else '返回商品 (Esc)' if spell else '返回商店 (Esc)'))
        return ''.join(out)

    name=lines[0].strip()[11:].split('! What')[0]
    footer=' '.join(lines[-2:])
    examine='examine item' in footer.split('buy|examine items')[-1]
    stock=[]
    notes=[]
    for index,line in enumerate(lines[1:-2],1):
        if not line.strip():continue
        m=STOCK.match(line.rstrip())
        if m:stock.append((*m.groups(),index))
        else:notes.append(line.strip())
    purse=re.search(r"You have (\d+) gold"," ".join(notes))
    question=next((s for s in notes if re.search(r'\([yY]/[nN]\)',s)),None)
    w=min(100,cols)
    h=min(rows,max(13,len(stock)+len(notes)+5))
    x=(cols-w)//2
    y=(rows-h)//2
    for j in range(h):out.append(at(x,y+j,'',PALE,PAPER,w))
    def put(i,j,s,fg=PALE,bg=PAPER,n=None):
        out.append(at(x+i,y+j,s,fg,bg,n or w-i))
    def button(i,j,n,k,s):
        out.append(dash.button(x+i,y+j,n,k,s))
    put(0,0,'  '+(name if en else title(name)),GOLD,RAIL)
    put(w-24,0,('EXAMINE' if examine else 'PURCHASE') if en else ('查看商品' if examine else '选购商品'),AQUA,RAIL,12)
    if not question:button(w-12,0,12,'\x1b','Esc Exit' if en else 'Esc 离开')
    pad=int(h>=len(stock)+len(notes)+4)
    if pad:put(0,1,'  KEY     GOLD    ITEM' if en else '  按键    金币    商品',MUTED)
    for j,(key,mark,cost,item,index) in enumerate(stock,1+pad):
        active=mark=='+'
        hot=x<=dash.pointer[0]<x+w-14 and dash.pointer[1]==y+j and not question
        bg=HOT if hot or index==focus else '213544' if mark!='-' else PAPER
        label=f'  {key} {mark} {cost:>7}    '+(item if en else item_zh.item_name(item,zh.translate))
        color=MUTED if purse and int(cost)>int(purse[1]) else PALE
        put(0,j,label,GOLD if active else AQUA if mark=='$' else color,bg,w-14)
        saved=mark=='$'
        if not question:
            dash.hits.append((x,y+j,w-14,key))
            action=('Unlist' if saved else 'List') if en else ('移出清单' if saved else '加清单')
            button(w-14,j,14,key.upper(),key.upper()+' '+action)
    for j,s in enumerate(notes,h-len(notes)-1):
        put(0,j,' '+(s if en else message(s)),GOLD if s==question else AQUA,RAIL)
    if question:
        button(0,h-1,w//2,'y','Yes (y)' if en else '确认购买 (y)')
        button(w//2,h-1,w-w//2,'n','No (n)' if en else '取消 (n)')
    else:
        order=re.search(r'sort \(([^)]+)',footer)
        sort=order[1] if order else ''
        button(0,h-1,23,'!',('! Buy' if examine else '! Examine') if en else ('! 切换到选购' if examine else '! 切换到查看'))
        button(24,h-1,24,'/',('/ Sort · '+sort) if en else '/ 排序 · '+{'type':'类型','price':'价格','name':'名称','default':'默认'}.get(sort,tr(sort)))
        if '[Enter]' in footer:
            label='查看商品' if examine else '购买清单商品' if 'buy shopping list' in footer else '购买已选商品'
            button(49,h-1,w-49,'\r','Enter '+(footer.split('[Enter]')[1].split('[')[0].strip() if en else label))
        else:put(49,h-1,'Click an item or press its key' if en else '点击商品或按小写字母选购    F3 中英',MUTED)
    return ''.join(out)
