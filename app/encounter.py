"""Private DCSS 0.35 console session for the Estate encounter."""
import sys,time,threading,re,tempfile,shutil,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
GAME=HERE.parent/'stone_soup-console-0.35'
sys.path.insert(0,str(GAME/'zh_console'/'deps'))
import pyte
if sys.platform=="linux":import linux_pty as winpty
else:import winpty

# ncurses scrolls subregions with CSI S/T, which pyte 0.8.2 ignores.
class CrawlStream(pyte.Stream):
    csi = dict(pyte.Stream.csi, S='scroll_up', T='scroll_down')

class CrawlScreen(pyte.Screen):
    def _scroll(self, count, down):
        top, bottom = self.margins or (0, self.lines - 1)
        x, y = self.cursor.x, self.cursor.y
        self.cursor.y = top if down else bottom
        step = self.reverse_index if down else self.index
        for _ in range(min(count or 1, bottom-top+1)):
            step()
        self.cursor.x, self.cursor.y = x, y

    def scroll_up(self, count=1):
        self._scroll(count, False)

    def scroll_down(self, count=1):
        self._scroll(count, True)

CONFIG="""char_set = ascii
show_more = false
default_autopickup = false
view_delay = 0
use_animations =
view_lock_x = true
view_lock_y = true
"""
NAMES={'g':'哥布林','r':'老鼠','h':'豺狼','b':'蝙蝠','S':'蛇','l':'蜥蜴','K':'狗头人','s':'蜘蛛','w':'蠕虫','J':'软泥怪','B':'甲虫','o':'兽人'}
class Engine:
    def __init__(self):
        self.tmp=tempfile.TemporaryDirectory(dir=HERE,prefix='Estate_',ignore_cleanup_errors=True)
        work=Path(self.tmp.name)
        (work/'saves').mkdir()
        shutil.copyfile(HERE/'Encounter.cs',work/'saves/EmberVale.cs')
        (work/'init.txt').write_text(CONFIG,encoding='ascii')
        self.screen=CrawlScreen(90,32)
        self.lock=threading.Lock()
        self.seq=0
        self.changed=time.monotonic()
        self.pty=winpty.PTY(90,32)
        self.pty.spawn(str(GAME/'crawl.exe'),cmdline=' -rc init.txt -name EmberVale -extra-opt-last save_dir=saves',cwd=str(work))
        self.reader=threading.Thread(target=self.pump,daemon=True)
        self.reader.start()
        self.over=False
        self.message=''
        self.mobs={}
        self.loot={}
        self.doors={}
        self.lastlog=[]
        self.x,self.y=45,41
        try:
            rows=self.wait(lambda r:'Health:' in r[2] and '@' in r[10],40)
            self.parse(rows)
        except Exception:
            self.close()
            raise

    def pump(self):
        stream=CrawlStream(self.screen)
        while self.pty.isalive():
            try:data=self.pty.read()
            except (EOFError,OSError):break
            if not data:time.sleep(.005);continue
            with self.lock:
                stream.feed(data)
                self.seq+=1
                self.changed=time.monotonic()

    def wait(self,test,timeout=2,key=''):
        start=time.monotonic()
        before=self.seq if key else -1
        if key:self.pty.write(key)
        while time.monotonic()-start<timeout:
            with self.lock:
                if self.seq>before and time.monotonic()-self.changed>.022:
                    rows=self.screen.display
                    if test(rows):return rows
            time.sleep(.005)
        raise RuntimeError('未能同步 DCSS 画面。请重新启动游戏。')

    def close(self):
        if self.pty.isalive():
            self.pty.write('\x1b\x1bSY')
            self.reader.join(1)
            if self.pty.isalive():
                if sys.platform=='linux':self.pty.close()
                else:subprocess.run(['taskkill','/PID',str(self.pty.pid),'/F'],capture_output=True)
                self.reader.join(1)
        self.tmp.cleanup()

    def parse(self,r):
        self.hp,self.maxhp=map(int,re.search(r'Health:\s*(\d+)/(\d+)',r[2]).groups())
        self.clock=re.search(r'Time:\s*([\d.]+)',r[8])[1]
        self.level=re.search(r'XL:\s*(\d+)',r[7])[1]
        self.stats=[re.search(k+r':\s*(\d+)',r[i])[1] for i,k in [(4,'AC'),(5,'EV'),(6,'SH'),(4,'Str')]]
        self.mobs={}
        self.asleep=set()
        for j,row in enumerate(r[:21]):
            for i,ch in enumerate(row[:33]):
                p=(self.x+i-16,self.y+j-10)
                if ch in "+'":self.doors[p]=ch=='+'
                if ch in '$!?):[|/=%("}':
                    self.loot[p]=ch
                elif ch=='.':
                    self.loot.pop(p,None)
                # Dark grey letters are last-known positions, not live actors.
                if ch.isascii() and ch.isalpha() and self.screen.buffer[j][i].fg!='brightblack':
                    self.mobs[p]=ch
                    if self.screen.buffer[j][i].bg=='blue':self.asleep.add(p)
                    if p in self.doors:self.doors[p]=False
        log=[l.strip(' _') for l in r[21:] if l.strip()]
        old=self.lastlog
        self.lastlog=log
        overlap=max(n for n in range(min(len(old),len(log))+1) if not n or old[-n:]==log[:n])
        self.log=' '.join(log[overlap:])

    def describe(self):
        return '  '.join(NAMES.get(c,c)+('·睡眠' if p in self.asleep else '')
                         for p,c in list(self.mobs.items())[:3]) or '附近未见敌人'

    def act(self,key):
        if self.over:return
        # X in wizard mode reports absolute coordinates without spending a turn.
        # This handles misses, opening a gate, and delayed movement identically.
        assert key in tuple('ljhkyubn.')
        pos=re.compile(r'\((\d+), (\d+)\)')
        rows=self.wait(lambda r:pos.search(r[0]) or 'die...' in ''.join(r) or
                       'Die?' in ''.join(r) or '--more--' in ''.join(r).lower(),key=key+'X')
        if not pos.search(rows[0]):
            if 'die...' in ''.join(rows) or 'Die?' in ''.join(rows):
                self.hp=0
                self.over=True
                self.message='你倒下了。按 R 重新开始'
                return
            rows=self.wait(lambda r:pos.search(r[0]),key=' X')
        self.x,self.y=(int(v)-2 for v in pos.search(rows[0]).groups())
        rows=self.wait(lambda r:'Health:' in r[2] and '@' in r[10],key='\x1b')
        self.parse(rows)
