"""Local DCSS 0.35.0 Windows console translation front end. F2 toggles original."""
from pathlib import Path
import os,sys,re,time,ctypes,threading,queue
from functools import lru_cache
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'deps'))
if os.name=="nt":
    import msvcrt
    from winpty import PTY
import pyte
from wcwidth import wcswidth as width

words=dict(line.split('=',1) for line in (HERE/'zh.txt').read_text(encoding='utf-8-sig').splitlines() if '=' in line)
for line in (HERE/'monsters.txt').read_text(encoding='utf-8-sig').splitlines():
    if '=' not in line:continue
    name,value=line.split('=',1)
    for prefix in ('The ','the ','a ','an ','A ','An ',''):
        words.setdefault(prefix+name,value)
pattern=re.compile(r'(?<![a-zA-Z])(?:'+'|'.join(map(re.escape,sorted(words,key=len,reverse=True)))+r')(?![a-zA-Z])')
@lru_cache(maxsize=8000)
def translate(text):
    if text.startswith(('(c) Copyright','http','www.')):return text
    if text in words:return words[text]
    if text.startswith('_') and text[1:] in words:return '_'+words[text[1:]]
    text=re.sub(r'\b([a-zA-Z0-9_-]+) the (?=[A-Z])',r'\1 · ',text)
    text=re.sub(r'\b(?:a|an) (?=[+-]\d)', '',text)
    result=pattern.sub(lambda m:words[m.group()],text)
    result=re.sub(r'(?<= - )an? (?=[\u4e00-\u9fff])','',result)
    return result

palette='black red green brown blue magenta cyan white'.split()
def color(name,back=False):
    n=40 if back else 30
    if name.startswith('bright'):n+=60;name=name[6:]
    if name in palette:return str(n+palette.index(name))
    if re.fullmatch('[a-f0-9]{6}',name):return ('48' if back else '38')+';2;'+';'.join(map(str,bytes.fromhex(name)))
    return '49' if back else '39'
@lru_cache(maxsize=1024)
def style(f,b,bold,reverse,underline,italics):
    return '\033[0;'+color(f)+';'+color(b,True)+(';1' if bold else '')+(';7' if reverse else '')+(';4' if underline else '')+(';3' if italics else '')+'m'
def fmt(c):return style(c.fg,c.bg,c.bold,c.reverse,c.underscore,c.italics)

def row(buffer,w,zh):
    # Preserve the original grid, including coloured map glyphs and key labels.
    units=[(buffer[x].data,fmt(buffer[x])) for x in range(w) if buffer[x].data]
    line=''.join(c for c,_ in units)
    if zh and re.search('[a-zA-Z]{2}',line):
        for m in reversed(list(re.finditer(r'\S(?:.*?\S)?(?= {2,}| *$)',line))):
            i,j=m.span()
            old=m[0]
            if not re.search('[a-zA-Z]{2}',old):continue
            if re.fullmatch(r'[.#@%~+^<>:0-9a-zA-Z]+',old) and any(c in old for c in '.#@~'):continue
            new=translate(old)
            if new==old:continue
            n=width(old)-width(new)
            while n<0 and j<len(units) and units[j][0]==' ' and j+1<len(units) and units[j+1][0]==' ':
                j+=1;n+=1
            if n<0:continue
            # Keep the shortcut and the item/character in their own colours.
            prefix=re.match(r'^(?:[\w*+%?!#] [+\-*] |[^ ]{1,6}: |[\w]\) )',old)
            k=len(prefix[0]) if prefix and new.startswith(prefix[0]) else 0
            units[i+k:j]=[(new[k:]+' '*n,units[i+k][1])]
    last=None
    out=[]
    for c,attr in units:
        if attr!=last:out.append(attr);last=attr
        out.append(c)
    return ''.join(out)

GUIDE="""石头汤 0.35.0    |    F1 返回游戏    F2 中文 / 原文

开局  输入英文名，回车。用字母选择种族、职业和装备。
      新手可试牛头人战士。方向键切换主菜单模式，回车确认。

移动  y k u    数字小键盘也可八向移动。走向敌人即攻击。
      h . l    . 等待一回合    5 休息    o 自动探索
      b j n    Tab 自动战斗    x 查看周围    X 大地图

物品  , 拾取    i 背包    d 丢弃    w 持用    W 穿甲    T 脱甲
      q 喝药    r 读卷轴    P 戴首饰    R 摘首饰    f 发射
      Ctrl+F 搜索曾见过的物品    g 拾取

角色  % 角色状态    m 技能    a 能力    A 变异    ^ 神明
      M 记忆法术    z 施法    ? 帮助    ? / 查阅词条

探索  > 下楼    < 上楼    G 跨层旅行    Ctrl+P 消息记录
      Esc 取消    空格 翻页    S 保存并退出    Q 永久放弃角色

注意  按键区分大小写。输入法切至英文。请用 S 存档后退出。
      这是本地显示翻译，未覆盖的文字保留英文。"""
def main(root):
    os.chdir(root)
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    handle=ctypes.c_void_p(msvcrt.get_osfhandle(sys.stdout.fileno()))
    old=ctypes.c_ulong()
    if not kernel.GetConsoleMode(handle,ctypes.byref(old)) or not kernel.SetConsoleMode(handle,old.value|5):
        raise OSError('Please run in Windows Terminal')
    def send(s):sys.stdout.write(s);sys.stdout.flush()
    try:
        send('\033[?1049h\033[?7l\033[?25l\033[2J\033[H正在加载石头汤 0.35.0，请稍候…   F1 操作指南  F2 中英切换')
        w,h=os.get_terminal_size()
        if w<80 or h<24:
            raise SystemExit('请将终端放大到至少 80 列、24 行。')
        w,h=max(80,min(w,160)),max(24,min(h,55))
        p=PTY(w,h)
        p.spawn(str(Path('crawl.exe').resolve()),cwd=str(Path.cwd()))
        frames=queue.Queue()
        def pump():
            try:
                while p.isalive():
                    data=p.read()
                    if data:frames.put(data)
                    else:time.sleep(.008)
            except EOFError:pass
        threading.Thread(target=pump,daemon=True).start()
        screen=pyte.Screen(w,h)
        stream=pyte.Stream(screen)
        zh=True;guide=False;changed=False;prev={};ready=False
        keys={'H':'[A','P':'[B','K':'[D','M':'[C','G':'[H','O':'[F','I':'[5~','Q':'[6~','S':'[3~','R':'[2~','\x0f':'[Z'}
        while p.isalive() or not frames.empty():
            while not frames.empty():
                chunk=frames.get()
                if '\033[6n' in chunk:p.write('\033[1;1R')
                stream.feed(chunk)
                if not ready and any(x.strip() for x in screen.display):ready=True
                changed=True
            if changed and ready:
                if not guide:
                    out=['\033[?25l']
                    for y in range(h):
                        text=row(screen.buffer[y],w,zh)
                        if prev.get(y)!=text:
                            out.append(f'\033[{y+1};1H'+text)
                            prev[y]=text
                    cursor=screen.cursor
                    if not cursor.hidden:out.append(f'\033[{cursor.y+1};{cursor.x+1}H\033[?25h')
                    send(''.join(out))
                changed=False
            if ready:
                cols,rows=os.get_terminal_size()
                nw,nh=min(cols,160),min(rows,55)
                if nw>=80 and nh>=24 and (nw,nh)!=(w,h):
                    w,h=nw,nh
                    screen.resize(lines=h,columns=w)
                    p.set_size(w,h)
                    prev.clear();changed=True
            if not msvcrt.kbhit():
                time.sleep(.012)
                continue
            k=msvcrt.getwch()
            if k in ('\x00','\xe0'):
                n=msvcrt.getwch()
                if n==';':
                    guide=not guide
                    if guide:send('\033[0m\033[?25l\033[2J\033[H'+GUIDE.replace('\n','\r\n'))
                    prev.clear();changed=True
                    continue
                if n=='<':
                    zh=not zh;prev.clear();changed=True
                    continue
                if n not in keys:continue
                k='\x1b'+keys[n]
            if guide:
                guide=False;prev.clear();changed=True
            elif ready:p.write(k)
    finally:
        send('\033[0m\033[?7h\033[?25h\033[?1049l')
        kernel.SetConsoleMode(handle,old.value)

if __name__=='__main__':
    main(HERE.parent)

