"""Native terrain and ASCII snapshots share one coordinate-preserving scene adapter."""
from functools import lru_cache
from pathlib import Path
import re,json
import numpy as np
import plans as m
from plans import e,PLACES,PALETTES,ART,ROOT
from native import BRANCHES,MAX

LONG='dungeon temple orcish_mines elven_halls lair swamp shoals snake_pit spider_nest slime_pits vaults crypt tomb depths hell dis gehenna cocytus tartarus zot abyss pandemonium ziggurat gauntlet bazaar trove necropolis sewer ossuary bailey ice_cave volcano gulch wizlab desolation arena xom_arena crucible'.split()
IDS={name.lower():i for names in (LONG,BRANCHES,[p.name for p in PLACES]) for i,name in enumerate(names)}
def style(value):
    if str(value).isdigit() and 1<=int(value)<=len(PLACES):return int(value)-1
    key=str(value).split(':')[0].lower().replace(' ','_')
    if key not in IDS:raise ValueError('未知风格 '+str(value))
    return IDS[key]

@lru_cache(None)
def templates():
    names={}
    base=ROOT.parents[1]/'stone_soup-console-0.35/dat/des'
    groups={
      'serial':(39,'aquarium bayou column_ruins corridors curves demonic forest glass gnoll_camp ice library magic_research park rivers sigils subway undead window'),
      'arrival':(57,'simple small large twisted'),
      'variable':(61,'ambush arcadia d_encompass float geyser grated_community large_abstract large_themed lemuel_castle mini_features mini_monsters polyominoes the_bubble the_grid wad_woods winding_woodlands'),
      'builder':(77,'layout_caves layout_cc layout_cellular layout_city layout_delve layout_forest layout_geoelf_castle layout_geoelf layout_grids layout_halls layout_loops layout_overlapping_boxes layout_pan_divisions layout_pools layout_vaults layout')}
    for folder,(start,files) in groups.items():
        for i,name in enumerate(files.split(),start-1):
            f=base/folder/(name+'.des')
            if f.exists():
                for key in re.findall(r'(?m)^NAME:\s*([^\s]+)',f.read_text(encoding='utf8',errors='replace')):
                    # Mixed collections need a semantic match, not one arbitrary room.
                    if name not in ('mini_features','mini_monsters','large_themed','float','large_abstract','d_encompass'):
                        names[key]=i
    for i,k in enumerate('kobold orc bee morgue jelly mythical_zoo magic_class demon_pit'.split(),92):
        names['special_room_'+k]=i
    return names

RULES=[
 ('wander_arrival_estate',59),('aquarium',39),('bayou',40),('column_ruin',41),('corridor',42),('curve',43),
 ('demonic',44),('forest',45),('glass',46),('gnoll_camp',47),('serial_ice',48),('library',49),('research',50),
 ('park',51),('river',52),('sigil',53),('subway|station',54),('undead|cemetery',55),('window',56),
 ('ambush',61),('winery',62),('crystal_cross',63),('gazebo',64),('geyser',65),('grated',66),('octagon',67),
 ('seaside',68),('castle',69),('crystal_room|glass_column',70),('hive',71),('polyomino',72),('bubble',73),
 ('the_grid',74),('wad_woods',75),('woodlands',76),('geoelf_castle',83),('altar_in_water',101),
 ('cage|fetters',103),('conservatory',108),('burn_book|trog_book',111),('mirror',112),
 ('altar|overflow|ecumenical',102),('armoury|smith',106),('potion|apothecary',107),('parchment|book_shop',105),
 ('shop',25),('trap',109),('rats_in_the_wall',110)]
@lru_cache(None)
def local_style(name,default):
    if name=='none' or name.startswith('uniq_'):return default
    if name in templates():return templates()[name]
    for pattern,k in RULES:
        if re.search(pattern,name,re.I):return k-1
    return default

def decode(layer):
    if not layer['rows'] or len(set(map(len,layer['rows'])))!=1:raise ValueError('地图行宽不一致')
    return np.array([[layer['legend'][c] for c in row] for row in layer['rows']])

ASCII={'#':'rock_wall',' ':'rock_wall','_':'rock_wall','.':'floor','@':'floor','+':'closed_door',"'":'open_door',
 '<':'stone_stairs_up_i','>':'stone_stairs_down_i','7':'tree','8':'granite_statue','-':'fountain_blue',
 '~':'shallow_water','≈':'deep_water','♣':'tree','§':'lava','^':'trap_alarm','I':'iron_grate','∩':'enter_shop'}
def load_ascii(file,theme=None):
    lines=file.read_text(encoding='utf-8-sig').splitlines()
    branch='D:1'
    if lines and 'Press ? for help' in lines[0]:
        tag=re.search(r'\(([\w?]+(?::\d+)?)\)',lines.pop(0))
        if tag:branch=tag[1]
        while lines and not lines[0].strip():lines.pop(0)
        while lines and not lines[-1].strip():lines.pop()
    if not lines or any('MAP'==s.strip() for s in lines):raise ValueError('请传入已展开的单层字符地图')
    w=max(map(len,lines))
    symbols=np.array([list(row.ljust(w)) for row in lines])
    points=np.argwhere(symbols=='@')
    if len(points)>1:raise ValueError('字符图只能有一个 @ 入口')
    pos=tuple(points[0][::-1]) if len(points) else None
    features=np.array([[ASCII.get(c,'floor') for c in row] for row in symbols])
    return World(features,np.full(features.shape,'none'),branch,pos,theme)

def feature(f):
    if f in ('mud','toxic_bog','unseen','explore_horizon','travel_trail','undiscovered_trap'):return '.',None
    if 'wall' in f or f in ('iron_grate','endless_salt','malign_gateway_wall'):return '#',None
    if 'door' in f:return ("'" if f.startswith(('open','broken')) else '+'),None
    if 'tree' in f or f=='mangrove':return '7','tree'
    if 'statue' in f or f=='orcish_idol':return '8','statue'
    if f.startswith('altar_'):return '&','altar'
    if 'fountain' in f:return '-','fountain'
    if 'shop' in f:return '∩','stall'
    if f.startswith(('exit_','stone_stairs_up','escape_hatch_up')):return '<','up'
    if f.startswith(('stone_stairs_down','escape_hatch_down','abyssal_stair')):return '>','down'
    if f.startswith(('enter_','transit_','transporter','portal','escape_hatch')):return 'O','portal'
    if f=='stone_arch':return 'n','arch'
    if f in ('lava','endless_lava'):return '§',None
    if f in ('deep_water','open_sea'):return '≈',None
    if f=='shallow_water':return '~',None
    if f=='web':return 'x','web'
    if 'trap' in f or f=='shaft':return '^','spike'
    if f.startswith('cache_of_'):return '*','chest'
    if f=='mould_patch':return '*','shroom'
    if f in ('orb dais','runelight'):return '*','orb'
    if f=='purified_mutation_catalyst':return '*','flask'
    if f=='floor':return '.',None
    if f=='decorative_floor':return ':',None
    return '*','rune'

ART['up']=e.sprite(['  ^  ',' /#\\ ','/###\\','  #  ','  #  ','====='])
ART['down']=e.sprite(['  #  ','  #  ','\\###/',' \\#/ ','  v  ','====='])
class World:
    def __init__(self,features,zones,branch,pos=None,theme=None):
        if features.shape!=zones.shape:raise ValueError('区域尺寸不一致')
        self.branch=branch
        self.index=style(branch) if theme is None else style(theme)
        self.padded=np.pad(features,1,constant_values='rock_wall')
        self.zones=np.pad(zones,1,constant_values='none')
        self.styles=np.full(self.padded.shape,self.index,int)
        for zone in np.unique(zones):
            if zone!='none':self.styles[self.zones==zone]=local_style(zone,self.index)
        self.grid=np.full(self.padded.shape,'.')
        self.props={}
        self.ground=np.full(self.padded.shape,'',dtype='U16')
        for f in np.unique(self.padded):
            mask=self.padded==f
            c,key=feature(f)
            self.grid[mask]=c
            if key:
                for y,x in np.argwhere(mask):
                    size=.27 if key in ('up','down','spike','web') else .76
                    if key=='tree':size=1.
                    self.props[int(x),int(y)]=('feat:'+str(f),size)
        # The original position in a generated debug level may still belong to D:1.
        # Use its entrance, or a clear cell with a long view into the level.
        floors=np.argwhere(self.grid=='.')
        if not len(floors):floors=np.argwhere(np.isin(self.grid,['<','>','~',"'"]))
        if not len(floors):raise ValueError('地图缺少可站立格')
        if pos is not None:
            x,y=map(int,pos)
            if not(0<=y<features.shape[0] and 0<=x<features.shape[1]):raise ValueError('入口坐标越界')
            x+=1;y+=1
        else:
            preferred=np.argwhere(np.char.startswith(self.padded,'exit_'))
            y,x=map(int,preferred[0] if len(preferred) else floors[len(floors)//2])
        if self.grid[y,x] in '#78+':raise ValueError('入口位于实体墙内')
        def score(d):
            u,v=e.DIRECTIONS[d]
            for j in range(1,12):
                if self.grid[y+v*j,x+u*j] in '#78+':return j
                if u and v and (self.grid[y+v*(j-1),x+u*j] in '#+' or self.grid[y+v*j,x+u*(j-1)] in '#+'):return j*.7
            return 12
        d=6 if self.padded[y,x]=='exit_dungeon' else max((6,0,2,4,7,1,3,5),key=score)
        self.start=(x,y,d)
        self.tint=np.zeros((*self.grid.shape,3))
        self.glow=self.tint.copy()
        self.material=np.full(self.grid.shape,'',dtype='U16')
        for idx in np.unique(self.styles):
            cells=self.styles==idx
            style0=PLACES[idx]
            self.tint[cells],self.glow[cells]=PALETTES[style0.palette]
            self.material[cells]=style0.wall
            self.ground[cells]=style0.floor
        self.liquid=np.zeros(self.grid.shape,np.uint8)
        for k,c in enumerate('~≈§',1):self.liquid[self.grid==c]=k
        self.liquid[self.padded=='open_sea']=4
        self.liquid[self.padded=='endless_lava']=5
        self.glass=np.char.startswith(self.padded,'clear_')
        self.metal=np.isin(self.padded,['metal_wall','iron_grate'])
        self.crystal=self.padded=='crystal_wall'
        self.surfaces=np.zeros(self.grid.shape,np.uint8)
        for i,f in enumerate(('mud','toxic_bog','slimy_wall','frigid wall','endless_salt','runed_door','sealed_door','runed_clear_door','sealed_clear_door','decorative_floor','permarock_wall','stone_wall','clear_stone_wall','clear_permarock_wall','closed_clear_door','badly_sealed_door','iron_grate'),1):
            self.surfaces[self.padded==f]=i
        self.soft=np.isin(self.styles,[3,8,33,82])
        self.opened=set()
    def activate(self):
        m.world=self
        m.install(self.index,self.grid,self.props)
        for x,y in self.opened:e.CLOSED[y,x]=False
        return self.start

def load(file,theme=None):
    file=Path(file)
    if file.suffix.lower()=='.txt':return load_ascii(file,theme)
    if file.suffix.lower()!='.json':raise ValueError('支持 DCSS 地形 JSON 或单层 TXT 字符地图')
    data=json.loads(file.read_text(encoding='utf-8-sig'))
    features=decode(data['terrain'])
    zones=decode(data['zones']) if 'zones' in data else np.full(features.shape,'none')
    pos=data.get('start')
    if pos is None and data.get('branch')=='D:1':pos=data.get('position')
    return World(features,zones,data['branch'],pos,theme)
def surfaces(world,chars,rgb,wall,floor,gate,ix,iy,x,y,s,z,depth,t):
    """Resolve each projected sample against its own template rather than the camera cell."""
    gx=np.clip(x.astype(int),0,world.grid.shape[1]-1)
    gy=np.clip(y.astype(int),0,world.grid.shape[0]-1)
    gx[wall]=np.broadcast_to(ix,x.shape)[wall]
    gy[wall]=np.broadcast_to(iy,y.shape)[wall]
    mat=world.material[gy,gx]
    tint=world.tint[gy,gx]
    glow=world.glow[gy,gx]
    local=world.styles[gy,gx]!=world.index
    face=wall&~gate
    fade=np.exp(-.071*np.maximum(0,depth-1))
    # Local rooms retain their actual footprint, including stair and door openings.
    if local.any():
        k=local&~(wall&gate)
        rgb[k]=rgb[k]*.25+tint[k]*np.clip(rgb[k].max(axis=1,keepdims=True)/195,.12,.85)
        k=face&local
        shelf=k&(mat=='book')
        chars[shelf]=np.frombuffer(b'!|i#lI',np.uint8)[(s[shelf]*12).astype(int)%6]
        chars[shelf&((z*4)%1<.15)]=61
        bars=k&np.isin(mat,['metal','bars','wood'])
        chars[bars&((s*6)%1<.23)]=124
        window=k&np.isin(mat,['glass','window','tank','ice'])
        chars[window&((s+z)%1<.1)]=47
        rune=k&np.isin(mat,['rune','web','bone'])&(np.sin(s*12)*np.cos(z*9)>.72)
        chars[rune]=42;rgb[rune]=glow[rune]*.68
        turf=local&floor&np.isin(mat,['moss','sky'])&(np.sin(x*13+y*21)>.45)
        chars[turf]=34;rgb[turf]=[68,132,69]
    pane=face&world.glass[gy,gx]
    chars[pane]=np.where((s[pane]+z[pane])%.5<.1,47,46)
    rgb[pane]=[78,153,189]
    steel=face&world.metal[gy,gx]
    chars[steel]=np.where((s[steel]*6)%1<.35,124,58)
    rgb[steel]=[114,141,165]
    crystal=face&world.crystal[gy,gx]
    chars[crystal]=np.where((s[crystal]-z[crystal])%.5<.1,92,43)
    rgb[crystal]=[134,123,193]
    surf=world.surfaces[gy,gx]
    for code,col in enumerate(((129,87,60),(117,167,58),(100,162,73),(156,210,233),(223,209,178),(178,105,229),(194,95,56),(150,109,209),(173,87,66),(167,138,100)),1):
        hit=(surf==code)&(floor if code in (1,2,10) else wall)
        if hit.any():
            rgb[hit]=np.array(col)*(.34+rgb[hit].max(axis=1,keepdims=True)/315)
            if code<=2:chars[hit]=np.where(np.sin(x[hit]*17+y[hit]*9+t*.6)>0,126,46)
    hard=wall&(surf==11)
    rgb[hard]*=[.74,.79,.85]
    blocks=wall&((surf==12)|(surf==13))
    seams=blocks&(((z*4)%1<.1)|((s*2+np.floor(z*4)*.5)%1<.06))
    chars[seams]=61
    rgb[seams]*=.41
    rgb[wall&(surf==14)]*=[.65,.73,.9]
    rgb[wall&(surf==15)]=[108,181,212]
    chars[wall&(surf==16)&((s+z*2)%1<.24)]=47
    bars=wall&(surf==17)
    gap=bars&((s*6)%1>.24)&((z*4)%1>.14)
    chars[gap]=32
    rgb[gap]=[14,21,27]
    # Anchor small inlays to individual tiles, never to the exhibition's fixed centre.
    ground=world.ground[gy,gx]
    u=x%1-.5;v=y%1-.5
    motif=(np.cos(12*u)*np.cos(12*v)>.70)
    ornament=floor&np.isin(ground,['rug','star','zig','track','web'])&(depth<6)&motif
    chars[ornament]=np.where(ground[ornament]=='web',120,43)
    rgb[ornament]=glow[ornament]*.48
    kind=world.liquid[gy,gx]
    wet=floor&(kind>0)
    if wet.any():
        wave=np.sin(14*y+3*np.sin(5*x+t)+t*2)+.37*np.sin(7*x+y*3-t)
        chars[wet]=np.where(wave[wet]>.33,126,45)
        colors=np.array([[0,0,0],[61,179,211],[36,95,174],[255,88,22],[31,66,136],[206,48,19]])
        rgb[wet]=colors[kind[wet]]*(.78+.29*wave[wet,None])*fade[wet,None]
    stair=floor&np.isin(world.grid[gy,gx],['<','>'])
    if stair.any():
        chars[stair]=61
        rgb[stair]=np.where((world.grid[gy[stair],gx[stair]]=='<')[:,None],[244,182,82],[65,204,232])*(.5+.4*((y[stair,None]*6)%1))
    return world.soft[gy,gx]
