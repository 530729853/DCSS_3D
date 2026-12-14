"""Read native DCSS 0.35 terrain in an isolated wizard copy. No monster data."""
from pathlib import Path
import sys,re,json,time,tempfile,shutil,threading
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import encounter
DEST=ROOT/'floors'
BRANCHES='D Temple Orc Elf Lair Swamp Shoals Snake Spider Slime Vaults Crypt Tomb Depths Hell Dis Geh Coc Tar Zot Abyss Pan Zig Gauntlet Bazaar Trove Necropolis Sewer Ossuary Bailey IceCv Volcano Gulch WizLab Desolation Arena Arena? Crucible'.split()
MAX=[15,1,2,3,5,4,4,4,4,5,5,3,3,4,1,7,7,7,7,5,7,1,27]+[1]*15
def target(n,level=1):
    if not 1<=n<=38 or not 1<=level<=MAX[n-1]:raise ValueError((n,level))
    return BRANCHES[n-1]+':'+str(level)
def path(n,level=1):
    return DEST/f'{n:02}-{level:02}.json'

class CopySession(encounter.Engine):
    """Open only a private copy. Never target a live save directory."""
    def __init__(self,source):
        self.tmp=tempfile.TemporaryDirectory(dir=ROOT,prefix='snapshot_',ignore_cleanup_errors=True)
        work=Path(self.tmp.name)
        (work/'saves').mkdir()
        shutil.copyfile(source,work/'saves/EmberVale.cs')
        (work/'init.txt').write_text(encounter.CONFIG,encoding='ascii')
        self.screen=encounter.CrawlScreen(90,32)
        self.lock=threading.Lock()
        self.seq=0
        self.changed=time.monotonic()
        self.pty=encounter.winpty.PTY(90,32)
        self.pty.spawn(str(encounter.GAME/'crawl.exe'),cmdline=' -rc init.txt -wizard -name EmberVale -extra-opt-last save_dir=saves',cwd=str(work))
        self.reader=threading.Thread(target=self.pump,daemon=True)
        self.reader.start()
        try:
            rows=self.wait(lambda r:'Health:' in r[2] and '@' in r[10],45)
            self.prompt='*WIZARD*' not in rows[0]
            if self.prompt:
                rows=self.wait(lambda r:'wizard' in ''.join(r).lower(),key='&')
                if 'Confirm with "wiz"' in ''.join(rows):
                    self.wait(lambda r:'*WIZARD*' in ''.join(r),key='wiz\r')
                elif '(Y/N)' in ''.join(rows) or 'sure' in ''.join(rows):
                    self.wait(lambda r:'*WIZARD*' in ''.join(r),key='Y')
        except Exception:
            self.close()
            raise

    def close(self):
        super().close()
        # The Windows console can release database handles after the last PTY read.
        for _ in range(12):
            if not Path(self.tmp.name).exists():break
            time.sleep(.1)
            self.tmp.cleanup()

class Reader:
    def __init__(self,source=None):
        self.g=CopySession(source or ROOT.parent/'Encounter.cs')
        try:self.g.wait(lambda r:'interpreter' in ''.join(r),key='\x14' if self.g.prompt else '&\x14')
        except Exception:
            self.g.close()
            raise
        self.first=True
    def cmd(self,text,timeout=12):
        r=self.g.wait(lambda r:any(s.strip()=='>' for s in r[21:]),key=text+'\r',timeout=timeout)
        lines='\n'.join(v.strip() for v in r[21:])
        if 'repl:1:' in lines:raise RuntimeError(lines)
        return lines
    def read(self,n=None,level=1):
        dest=target(n,level) if n else None
        if dest and not(self.first and dest=='D:1'):
            self.cmd('debug.goto_place("'+dest+'") debug.generate_level()',35)
        self.first=False
        lines=self.cmd('local x,y=you.pos() crawl.mpr("LOC"..you.where().."|"..x.."|"..y.."|END")')
        branch,x,y=re.search(r'LOC([^|"]+)\|(\d+)\|(\d+)\|END',lines).groups()
        if dest and (branch.split(':')[0].lower()!=dest.split(':')[0].lower() or (':' in branch and branch!=dest)):raise ValueError((dest,branch))
        data=dict(branch=branch,version='0.35')
        if dest is None or dest=='D:1':data['start']=[int(x),int(y)]
        self.cmd('abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!$%&()*+,-./:=?@[]^_{}"')
        self.cmd('function sym(s) if not code[s] then local i=#defs+1 defs[i]=s code[s]=abc:sub(i,i) end return code[s] end')
        self.cmd('function tile(x,y) return dgn.feature_name(dgn.grid(x,y)) end')
        self.cmd('function zone(x,y) local v=dgn.vault_at(x,y) if v then return dgn.name(v:map()) end return "none" end')
        self.cmd('function row(y) local s="" for x=0,79 do s=s..sym(cell(x,y)) end crawl.mpr("MAP"..string.format("%02d",y)..s) end')
        for label,fn in [('terrain','tile'),('zones','zone')]:
            self.cmd('defs={} code={} cell='+fn)
            rows=[]
            for start in range(0,70,7):
                lines=self.cmd(f'for j={start},{start+6} do row(j) end')
                for y0 in range(start,start+7):
                    a=re.search(rf'^MAP{y0:02}(\S{{80}})$',lines,re.M)
                    if not a:raise ValueError(lines)
                    rows.append(a[1])
            legend={}
            for k in range(1,90,5):
                lines=self.cmd(f'for i={k},{k+4} do if defs[i] then crawl.mpr("DEF"..code[defs[i]].."|"..defs[i].."|END") end end')
                legend.update(re.findall(r'DEF(.)\|([^|"\n]+)\|END',lines))
                if set(''.join(rows))<=legend.keys():break
            if not set(''.join(rows))<=legend.keys():raise ValueError(legend)
            data[label]={'rows':rows,'legend':legend}
        return data
    def close(self):
        self.g.pty.write('\x1b')
        time.sleep(.12)
        self.g.close()

