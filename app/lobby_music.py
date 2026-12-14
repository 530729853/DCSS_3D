"""Stream the lobby score with per-game gain. Never play on an SSH host."""
import os, shutil, subprocess, threading, wave
from pathlib import Path
import numpy as np

TRACK = Path(__file__).resolve().parent / 'music' / 'lobby.wav'
SETTINGS = TRACK.parents[2] / 'music-volume.txt'
DEFAULT = COMBAT_DEFAULT = 80

def relative_gain(level):
    return level / 80 if level <= 80 else 10 ** ((level-80)*3/400)

def convert_old(level, old_default):
    return min(range(101),key=lambda x:abs(relative_gain(x)-level/old_default))

FRAMES = 1323  # 30 ms at 44100 Hz


class Volume:
    def __init__(self, path, old_default=86):
        self.default = DEFAULT
        self.path = path
        self.saved = True
        try:
            raw = path.read_text('ascii').strip()
            if raw.startswith('v2:'):
                self.volume = max(0,min(100,int(raw[3:])))
            else:
                self.volume = convert_old(int(raw),old_default)
        except (OSError, ValueError):
            self.volume = self.default
        self.previous = self.volume or self.default

    def adjust(self, value):
        self.volume = max(0, min(100, value))
        if self.volume:
            self.previous = self.volume
        try:
            self.path.write_text('v2:'+str(self.volume), encoding='ascii')
            self.saved = True
        except OSError:
            self.saved = False

class LobbyMusic(Volume):
    def __init__(self, path=SETTINGS):
        super().__init__(path)
        self.combat = Volume(path.with_name('combat-volume.txt'), old_default=100)
        self.remote = any(k in os.environ for k in ('SSH_CLIENT','SSH_CONNECTION','SSH_TTY'))
        self.enabled = not self.remote
        self.worker = None
        self.player = None
        self.done = threading.Event()

    def update(self, page):
        if page in ('', 'welcome', 'lessonstart'):
            self.stop()
        elif self.enabled and not self.worker:
            self.done.clear()
            self.worker = threading.Thread(target=self.stream, daemon=True)
            self.worker.start()

    def chunks(self, wav):
        last = self.volume
        while not self.done.is_set():
            raw = wav.readframes(FRAMES)
            if not raw:
                wav.rewind()
                continue
            samples = np.frombuffer(raw, dtype='<i2').reshape(-1,2)
            level = self.volume
            # Keep the previous default gain at 80%, with another 3 dB available.
            gain = np.linspace(relative_gain(last), relative_gain(level), len(samples))[:,None] * (86/80)
            last = level
            pcm = samples * gain
            hot = np.abs(pcm) > 30000
            if hot.any():
                peaks = pcm[hot]
                pcm[hot] = np.sign(peaks)*(30000+2767*np.tanh((np.abs(peaks)-30000)/2767))
            yield pcm.astype('<i2').tobytes()

    def stream(self):
        try:
            with wave.open(str(TRACK),'rb') as wav:
                if wav.getparams()[:3] != (2,2,44100) or not wav.getnframes():
                    raise ValueError('Expected stereo PCM16 at 44100 Hz')
                if os.name == 'nt':
                    self.windows(self.chunks(wav))
                else:
                    self.linux(self.chunks(wav))
        except (ValueError, OSError, EOFError, wave.Error, subprocess.SubprocessError):
            if not self.done.is_set():
                self.enabled = False

    def windows(self, chunks):
        import ctypes as c
        class Header(c.Structure):
            _fields_ = [('data',c.c_void_p),('size',c.c_uint32),('recorded',c.c_uint32),
                        ('user',c.c_size_t),('flags',c.c_uint32),('loops',c.c_uint32),
                        ('next',c.c_void_p),('reserved',c.c_size_t)]
        api = c.windll.winmm
        fmt = (c.c_uint16*9)(1,2,44100,0,176400 & 65535,176400 >> 16,4,16,0)
        handle = c.c_void_p()
        def check(code):
            if code: raise OSError(code, 'waveOut')
        check(api.waveOutOpen(c.byref(handle),-1,c.byref(fmt),0,0,0))
        buffers = [c.create_string_buffer(FRAMES*4) for _ in range(3)]
        headers = []
        try:
            for buf in buffers:
                h = Header(c.addressof(buf),len(buf))
                check(api.waveOutPrepareHeader(handle,c.byref(h),c.sizeof(h)))
                headers.append(h)
            for i,data in enumerate(chunks):
                h = headers[i%3]
                while h.flags & 16:  # WHDR_INQUEUE
                    if self.done.wait(.004):return
                c.memmove(h.data,data,len(data))
                h.size = len(data)
                check(api.waveOutWrite(handle,c.byref(h),c.sizeof(h)))
        finally:
            api.waveOutReset(handle)
            for h in headers:
                api.waveOutUnprepareHeader(handle,c.byref(h),c.sizeof(h))
            api.waveOutClose(handle)

    def linux(self, chunks):
        args = (['paplay','--raw','--rate=44100','--channels=2','--format=s16le','--latency-msec=60']
                if shutil.which('paplay') else ['aplay','-q','-t','raw','-f','S16_LE','-c','2','-r','44100','-B','90000'])
        with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL) as proc:
            self.player = proc
            try:
                for data in chunks:
                    proc.stdin.write(data)
            finally:
                proc.terminate()
                self.player = None

    def stop(self):
        if self.worker:
            self.done.set()
            if self.player is not None:
                player = self.player
                if player: player.terminate()
            self.worker.join()
            self.worker = None
