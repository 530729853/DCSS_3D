"""Handle keyboard and mouse events on interactive screens. Restore console modes on exit."""
import ctypes as ct
from ctypes import wintypes as wt
import sys,time,re
if sys.platform=="win32":import msvcrt
from collections import deque

class Key(ct.Structure):
    _fields_=[('down',wt.BOOL),('repeat',wt.WORD),('vk',wt.WORD),('scan',wt.WORD),
              ('char',wt.WCHAR),('control',wt.DWORD)]
class Mouse(ct.Structure):
    _fields_=[('x',wt.SHORT),('y',wt.SHORT),('buttons',wt.DWORD),('control',wt.DWORD),('flags',wt.DWORD)]
class Payload(ct.Union):
    _fields_=[('key',Key),('mouse',Mouse)]
class Record(ct.Structure):
    _fields_=[('kind',wt.WORD),('data',Payload)]
VK={0x26:'\x1b[A',0x28:'\x1b[B',0x27:'\x1b[C',0x25:'\x1b[D',0x24:'\x1b[H',0x23:'\x1b[F',
    0x21:'\x1b[5~',0x22:'\x1b[6~',0x2e:'\x1b[3~',0x08:'\x7f',**{111+i:'F'+str(i) for i in range(1,9)}}

class Input:
    def __init__(self,api,output,send):
        self.api,self.output,self.send=api,output,send
        self.handle=wt.HANDLE(msvcrt.get_osfhandle(sys.stdin.fileno()))
        self.mode=wt.DWORD()
        self.active=False
        self.queue=deque()
        self.escape=''
        self.until=0
        self.last_click=-1.
    def enable(self):
        if self.active:return
        if not self.api.GetConsoleMode(self.handle,ct.byref(self.mode)):return
        if not self.api.SetConsoleMode(self.handle,(self.mode.value|0x90)&~0x40):return
        self.active=True
        self.send('\033[?1006h\033[?1003h')
    def close(self):
        if not self.active:return
        self.active=False
        self.api.SetConsoleMode(self.handle,self.mode.value)
        self.send('\033[?1003l\033[?1006l')
        self.queue.clear()
        self.escape=''
    def pointer(self,kind,x,y):
        if kind=='move' and self.queue and self.queue[-1][0]=='move':self.queue.pop()
        self.queue.append((kind,x,y))
    def feed(self,k):
        if not self.escape and k!='\x1b':
            self.queue.append(('key',k,0));return
        self.escape+=k
        self.until=time.monotonic()+.04
        if self.escape in ('\x1b','\x1b[','\x1bO'):return
        if self.escape.startswith('\x1b[<'):
            m=re.fullmatch(r'\x1b\[<(\d+);(\d+);(\d+)([mM])',self.escape)
            if m:
                b,x,y=map(int,m.groups()[:3])
                if m[4]=='M':
                    if b&64:self.queue.append(('key','wheel-down' if b&1 else 'wheel-up',0))
                    else:self.pointer('click' if b==0 else 'move',x-1,y-1)
                self.escape=''
            elif len(self.escape)>32:self.escape=''
            return
        if self.escape.startswith('\x1b[') and k.isdigit():return
        code=self.escape.replace('\x1bO','\x1b[')
        functions={'\x1b['+s:'F'+str(i+1) for i,s in enumerate('PQRS')}
        functions.update({'\x1b['+str(n)+'~':'F'+str(i+1) for i,n in enumerate((11,12,13,14,15,17,18,19))})
        self.queue.append(('key',functions.get(code,code),0))
        self.escape=''
    def read(self,lobby):
        n=wt.DWORD()
        records=(Record*128)()
        if self.api.GetNumberOfConsoleInputEvents(self.handle,ct.byref(n)) and n.value:
            if self.api.ReadConsoleInputW(self.handle,records,min(n.value,128),ct.byref(n)):
                for r in records[:n.value]:
                    if r.kind==1:
                        k=r.data.key
                        if not k.down:continue
                        s=VK.get(k.vk,k.char)
                        if s and s!='\0':
                            for _ in range(min(32,k.repeat)):self.feed(s)
                    elif r.kind==2:
                        m=r.data.mouse
                        if m.flags==4:
                            self.queue.append(('key','wheel-up' if ct.c_short(m.buttons>>16).value>0 else 'wheel-down',0))
                        # Windows reports a second press at the same coordinates
                        # as DOUBLE_CLICK, even when the menu has just changed.
                        elif m.flags==1 or (m.flags in (0,2) and m.buttons==1):
                            info=(ct.c_short*11)()
                            self.api.GetConsoleScreenBufferInfo(self.output,ct.byref(info))
                            self.pointer('move' if m.flags==1 else 'click',m.x-info[5],m.y-info[6])
        return self.next_event(lobby)
    def next_event(self,lobby):
        if self.escape and time.monotonic()>self.until:
            if self.escape=='\x1b':self.queue.append(('key','\x1b',0))
            self.escape=''
        while self.queue:
            kind,x,y=self.queue.popleft()
            if kind=='key':
                lobby.point(-1,-1)
                return x
            hit=lobby.point(x,y)
            if kind=='click' and hit and time.monotonic()-self.last_click>.22:
                self.last_click=time.monotonic()
                if hasattr(self,'sound'):self.sound('点击')
                self.queue=deque(e for e in self.queue if e[0]=='key')
                return hit
        return ''

class LinuxInput(Input):
    def __init__(self,api,output,send):
        import codecs
        self.send=send
        self.active=False
        self.queue=deque()
        self.escape=''
        self.until=0
        self.last_click=-1.
        self.decode=codecs.getincrementaldecoder('utf8')('replace').decode

    def enable(self):
        if not self.active:
            self.send('\033[?1006h\033[?1003h')
            self.active=True

    def close(self):
        if self.active:
            self.send('\033[?1003l\033[?1006l')
            self.active=False
            self.queue.clear()
            self.escape=''

    def read(self,lobby):
        import select,os
        if select.select([0],[],[],0)[0]:
            data=os.read(0,4096)
            if not data:raise EOFError
            for k in self.decode(data):
                if k=='\x03':raise KeyboardInterrupt
                self.feed('\r' if k=='\n' else k)
        return self.next_event(lobby)
