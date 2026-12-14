"""Run native Crawl inside a private 90x32 terminal."""
import codecs, errno, os, pty, re, shlex, subprocess, termios
from pathlib import Path

class PTY:
    def __init__(self, cols, rows):
        self.size = rows, cols
        self.decoder = codecs.getincrementaldecoder('utf8')('replace')

    def spawn(self, executable, cmdline, cwd):
        game = Path(executable).parent
        root = game.parent / 'linux' / 'runtime'
        usr = root / 'squashfs-root/usr'
        libs = root / 'libs'
        libc = libs / 'lib/x86_64-linux-gnu'
        paths = [libc, libs/'usr/lib/x86_64-linux-gnu', usr/'lib']
        env = dict(os.environ, TERM='xterm-256color', LC_ALL='C.UTF-8',
                   ESCDELAY='40', HOME=cwd, COLUMNS='90', LINES='32')
        for key in ('LD_PRELOAD','LD_LIBRARY_PATH','CRAWL_DIR','CRAWL_RC'):
            env.pop(key, None)
        data = Path(cwd)/'dat'
        if not data.exists():
            data.symlink_to(os.path.relpath(game/'dat', cwd), target_is_directory=True)
        cmdline = cmdline.replace(' -extra-opt-last save_dir=saves','')
        argv = [libc/'ld-linux-x86-64.so.2', '--library-path', os.pathsep.join(map(str, paths)),
                usr/'bin/crawl', '-dir', cwd, *shlex.split(cmdline)]
        master, slave = pty.openpty()
        try:
            termios.tcsetwinsize(slave, self.size)
            self.proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=slave,
                                         stdout=slave, stderr=slave, start_new_session=True)
        except BaseException:
            os.close(master)
            raise
        finally:
            os.close(slave)
        self.master = os.fdopen(master, 'rb+', buffering=0)
        self.pid = self.proc.pid

    def read(self):
        try:
            data = self.master.read(65536)
        except OSError as exc:
            if exc.errno != errno.EIO:
                raise
            data = b''
        if not data:
            self.proc.wait()
            raise EOFError
        return self.decoder.decode(data)

    def write(self, key):
        # ncurses enables application cursor keys (smkx).
        key = re.sub(r'\x1b\[(?=[ABCDFH])', '\x1bO', key)
        self.master.write(key.encode())

    def isalive(self):
        return self.proc.poll() is None

    def close(self):
        if self.isalive():
            self.proc.terminate()
            try:
                self.proc.wait(3)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        self.master.close()
