"""First sightings and equipment lists in Crawl 0.35."""
from pathlib import Path
import re

def titles(names):
    # Use the same proper names as the HUD, even when the shipped Chinese
    # database transliterates a unique differently or lacks its title.
    path=Path(__file__).resolve().parents[1]/'stone_soup-console-0.35/dat/database'
    def read(file):
        return dict(re.findall(r'^(.+) title\n+(.+)',file.read_text('utf8'),re.M))
    source=read(path/'montitle.txt')
    zh=read(path/'zh/montitle.txt')
    forms={
        'Agnes':'漫游者@','Aizul':'失职的守卫@','Arachne':'流亡者@','Azrael':'无尽烈焰@',
        'Boreas':'北风之子玻瑞阿斯','Cassandra':'命途多舛的先知@','Cerebov':'@，火与钢的恶魔领主',
        'Crazy Yiuf':'开悟的@','Dissolution':'@，吉瓦的大祭司','Duvessa':'@，多万的妹妹',
        'Dowan':'@，杜维莎的哥哥','Erolcha':'狡猾的@','Eustachio':'华丽的@','Fannar':'冷酷的@',
        'Gastronok':'笨重的@','Geryon':'地狱守门人@','Gloorx Vloq':'@，黑暗恶魔领主',
        'Goji':'隐形者@','Grunn':'受罚者@','Ignacio':'@，痛苦大师','Ilsuiw':'潮汐女巫@',
        'Josephina':'冰巫妖@','Lom Lobon':'@，禁忌知识的恶魔领主','Maggie':'自负的@',
        'Margery':'屠龙者@','Menkaure':'尘土王子@','Mennas':'@，辛的代言人',
        'Mlioglotl':'@，无形的恐怖','Nergalle':'@，亡者传说的守护者','Nessos':'半人马神射手@',
        'Nobody':'@，无人哀悼者的怨念','Parghit':'强大的@','Pargi':'温顺的@',
        'Snorg':'饕餮的@','Sprozz':'发明家兼养蜂人@','Terence':'老兵@','Tiamat':'龙主化身@',
        'Urug':'兽人弩炮@','Vashnia':'纳迦精英射手@','Wiglaf':'矮人枪手@',
        "Xak'krixis":'皇家远征队炼金术士@','Xtahua':'古老的@','Zenata':'@，希扎的追寻者',
    }
    return {title.casefold():forms.get(key,zh.get(key,'@')).replace('@',names.get(key.casefold(),key))
            for key,title in source.items()}

_gear=re.compile(r'\b(?:(It|He|She|They) (?:is|are) |(?<!You )(?:is|are) )'
                 r'((?:wielding|wearing|carrying|quivering) [^.!?\n]+)')
_verbs={'wielding':'手持','wearing':'穿戴','carrying':'携带','quivering':'备投'}
_looks=dict(zip(
    'embroidered dyed decorated jeweled encrusted bloodstained warped pitted smoking blackened translucent iridescent shimmering fine ancient ornate scorched frozen gilded'.split(),
    '刺绣 染色 装饰华美的 镶宝石的 镶嵌饰物的 染血的 扭曲的 布满凹痕的 冒烟的 熏黑的 半透明的 虹彩 闪光的 精致的 古老的 华丽的 烧焦的 结冰的 镀金的'.split(),strict=True))
_appearance=re.compile(r'(?<![a-zA-Z])('+'|'.join(_looks)+r') ')

def equipment(m):
    subject={'It':'它','He':'他','She':'她','They':'对方',None:''}[m[1]]
    body=re.sub(r'(?:,\s*(?:and )?| and )(?=(?:wielding|wearing|carrying|quivering) )','，',m[2])
    body=re.sub(r'(?:, and | and |, )(?=(?:an? |the |[+-]?\d))','、',body)
    body=re.sub(r'\b(wielding|wearing|carrying|quivering) (?:an? |the )?',lambda v:_verbs[v[1]],body)
    body=re.sub(r'、(?:an? |the )','、',body)
    body=body.replace('a pair of ','一双').replace('pair of ','一双').replace(' of magic resistance','（魔法抗性）')
    body=_appearance.sub(lambda m:_looks[m[1]],body)
    return subject+body

def prepare(s):
    s=_gear.sub(equipment,s)
    s=re.sub(r'\bYou (?:rampage|charge|rush|lunge) (?:towards?|at) (?:the )?', '你冲向',s)
    s=re.sub(r'\bYou rampage (?:through|into) (?:the )?', '你猛冲撞向',s)
    s=re.sub(r'\bYou (?:pounce|leap) (?:on|at|towards?) (?:the )?', '你扑向',s)
    s=re.sub(r'\bYou hear a shout!','你听到一声呼喊！',s)
    s=re.sub(r"\bRobin's bangles clink loudly\.",'罗宾的手镯叮当作响。',s)
    s=s.replace("Robin's horned helmet rattles.",'罗宾的角盔咔嗒作响。')
    s=s.replace('Robin laughs in a distinctly smug fashion.','罗宾得意洋洋地笑了。')
    s=s.replace('Robin flexes a bicep menacingly.','罗宾示威般地亮了亮臂膀。')
    s=s.replace('Robin lets out a smug laugh.','罗宾得意地大笑。')
    s=s.replace('Robin points at you. "Kill!"','罗宾指着你喊道：“杀！”')
    s=s.replace('Robin calls out, "Let\'s celebrate! Time for a feast!"','罗宾喊道：“来庆祝吧！开宴了！”')
    return re.sub(r'A pitiful ([^"!]+?) like you will never find the ORB!',r'像你这样可怜的\1永远找不到宝珠！',s)

def continues(tail,line):
    return bool(re.match(r'(?:You (?:encounter|rampage|charge|rush|lunge|leap)\b|(?:It|He|She|They)(?:$| (?:is|are)\b))',tail)
                or re.search(r'\b(?:wielding|wearing|carrying|quivering)\b',tail)
                or re.match(r'(?:and )?(?:wielding|wearing|carrying|quivering) ',line))
