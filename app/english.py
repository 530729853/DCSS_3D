"""English presentation for the first-person client. Never translate game input."""
import json,re
from pathlib import Path
from functools import lru_cache

STRINGS=json.loads(Path(__file__).with_name('ui_en.json').read_text('utf-8-sig'))
_parts=re.compile('|'.join(map(re.escape,sorted(STRINGS,key=len,reverse=True))))
def text(s):
    if not re.search('[一-龥]',s):return s
    if s in STRINGS:return STRINGS[s]
    return _parts.sub(lambda m:STRINGS[m[0]],s)

def paragraphs(lines):
    # Crawl hard-wraps messages in the 90-column console, including tutorials.
    if not any(re.search('[一-龥]',s) for s in lines):return lines
    result=[]
    i=0
    while i<len(lines):
        s=lines[i]
        i+=1
        while s and i<len(lines) and s not in STRINGS and any(k.startswith(s) for k in STRINGS):
            tail=lines[i].strip()
            joined=next((s+sep+tail for sep in ('',' ') if any(k.startswith(s+sep+tail) for k in STRINGS)),None)
            if not joined:break
            s=joined
            i+=1
        result.append(text(s))
    return result

def preference(work):
    return (work.parent if work.parent.name=='game' else work)/'language.txt'

def read(work):
    try:return preference(work).read_text('utf8').strip()=='en'
    except (OSError,UnicodeError):return False

def save(work,en):
    try:preference(work).write_text('en' if en else 'zh',encoding='utf8')
    except OSError:return False
    return True

HELP="""Dungeon Crawl Stone Soup    /    First-person controls                      F1 Back

    w / s    Move forward or back          a / d    Turn          z / c    Strafe
    Walk into doors to open them, or into enemies to attack. Space attacks in melee.
    o explores automatically. Tab approaches or attacks an enemy once per press.
    . waits a turn. Use stairs with e, < or >. Pick up with comma.
    I Character    i Inventory    B Magic    X Map    L Log    Z Cast
    Click a monster's name, health bar or [i] for details. Esc closes the card.
    Aim with the arrow keys. Space confirms a spell and Esc cancels it.
    Click a tile on the map and press Enter to travel. Any key interrupts travel.
    Press Q to save and quit. Confirm with uppercase Y if prompted.

    F2 or backtick toggles the classic console and its original controls.
    In classic mode use S to save. Uppercase Q abandons your character!
    F3 switches languages. F4 reloads the current floor in first person.
    {zoom}

    Wizard saves are separate and unranked. Open each character only once."""

GUIDE=[
 ('Movement',['w / s move, a / d turn 45 degrees, z / c strafe.','@ marks your position on the map. * marks your facing.','Walk into doors to open them. Use stairs with e, < or >.']),
 ('Combat',['Move into an enemy or press Space to attack.','Period waits one turn. Rest with 5 when safe.','Aim with f, use arrows to move the cursor and Enter to confirm.','Retreat into corridors. Moving away may provoke an attack.']),
 ('Inventory',['Comma picks up items. Press i for inventory and 2 to manage gear.','Click an item to inspect it and choose an action. Esc goes back.','Drink from inventory. In first person q saves and quits.']),
 ('Magic and religion',['B opens Magic. 1 Spells, 2 Library, 3 Abilities.','Tab switches library modes. Check your chance of failure.','Z casts a spell. Aim with arrows, Space to confirm or Esc to cancel.','Press > on an altar. I then 4 shows your religion.']),
 ('Character',['I opens your character. Inspect your equipment and resistances.','2 Skills, 3 Traits, 4 Religion, 5 Stats.','Choose S, I or D to raise Strength, Intelligence or Dexterity.']),
 ('Map and travel',['X opens the map. Click a tile and press Enter to travel.','o explores automatically and stops at danger.','L shows messages. Press 2 to view runes.','Find the Orb of Zot and bring it back to the surface.']),
 ('Saves and display',['Q saves and exits in first person. Select a save to resume.','F2 opens classic mode. There S saves and Q abandons your game.','F3 switches languages. F4 reloads the current floor.','Use your terminal zoom controls to change resolution.','Wizard games do not count towards high scores.'])]

@lru_cache(None)
def banner():
    glyphs=dict(zip('DUNGE OCRAWL',[
        'e999e','99996','9db99','78b97','f8e8f','00000','69996','78887','e9ea9','69f99','99bf9','8888f']))
    pixels=['  '.join(f'{int(glyphs[c][i],16):04b}' for c in 'DUNGEON CRAWL') for i in range(5)]
    return [[('█' if bit=='1' else ' ',tone,'0c1929') for bit in row]
            for row,tone in zip(pixels,['fff6cc','ffdc8d','ffcf72','f8bc5c','dc8239'])]
