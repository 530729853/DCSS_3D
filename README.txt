DCSS 3D v1.1
Portable edition for Windows and Linux x86-64
============================================================

QUICK START

Windows 10 or 11 (64-bit)
  Double-click DCSS_3D.cmd to open the lobby.
  Press F3 or click English in the lobby. The game remembers your choice.
  Enter a new name to create a character, select a save to resume, or
  choose the tutorial for a guided introduction.

  Classic.cmd opens the separate Chinese console edition of DCSS.
  To resume the Estate character EmberVale, open a terminal in this
  folder and run .\DCSS_3D.cmd --estate

Linux x86-64
  Open a terminal in DCSS_3D_v1.1 and run one of these commands.

  bash DCSS_3D.sh                    Open the lobby
  bash DCSS_3D.sh --estate           Start or resume EmberVale
  bash DCSS_3D.sh "/path/Hero.cs"    Import a copy of a DCSS 0.35 save

  The first launch verifies and extracts linux/runtime.tar.gz. Allow
  about 300 MB of extra space. The filesystem must support executable
  files and symbolic links. The script uses tar, gzip, sha256sum and flock.

Keep the whole folder together in a writable location. Both editions
include Python, NumPy and DCSS. You can play offline. The first launch
can take several seconds while Crawl builds its cache and reads the map.

The first-person view uses DCSS wizard mode to read level geometry.
These runs are unscored. You may see unexplored terrain and receive
special prompts, including the option to revive. For regular scoring
on Windows, start Classic.cmd. Pressing F2 during a 3D run changes
the view and controls only. The run remains in wizard mode.


TERMINAL AND DISPLAY

Use a monospaced font, an English keyboard layout and a UTF-8 terminal
with ANSI color and Chinese glyph support. Mouse input requires SGR
mouse events. Keyboard controls work without a mouse.

Allow at least 90 columns by 32 rows. The preferred view is 235 by 56
with eight extra rows for information. The view adapts to the available
space. Below 120 columns the lobby hides the animated entrance.

On Windows, double-clicking uses your default terminal. Running
.\DCSS_3D.cmd from an open terminal keeps the current window.
F5 shrinks the font, F6 enlarges it and F7 restores the target size.
Windows Terminal needs focus and its default Ctrl+minus, Ctrl+plus and
Ctrl+0 bindings. Other terminals use their own zoom shortcuts.

The camera passes through the entrance on a new game, resume or tutorial.
Stairs and a confirmed dungeon exit have their own transitions. To skip
these animations on a slow connection, set DCSS_NO_TRANSITIONS=1.
For example, on Linux run DCSS_NO_TRANSITIONS=1 bash DCSS_3D.sh


LOBBY AND CHARACTER CREATION

Choose a seeded game, one of five tutorial lessons, Hints Mode, Dungeon
Sprint, instructions, the arena or high scores. The first lesson starts
facing east. Press w to advance. Click Continue or press Space to dismiss
a hint without spending a turn. After a lesson, return to the lobby to
choose another. Leaving the dungeon still requires confirmation.

Hover over a species or background for details. Scroll through the list
and click to select. Space switches which list comes first. Tab reuses
the previous combination when available. Type a name or use the random
name option at the final naming step. If a name already exists, go back
and change it to protect the old save.

In the instructions, use 1 through 7 or the arrow keys to change topics.
In the arena, choose a preset and press Enter, or type teams in English.
F8 opens the project notes, GDS credits and licensing information.
F4 opens audio settings in the lobby. Enter or Esc returns to the lobby.


FIRST-PERSON CONTROLS

Keys are case-sensitive. Lowercase z strafes left. Uppercase Z casts.

  w / s         Move forward / backward
  a / d         Turn left / right
  z / c         Strafe left / right
  Arrow keys    Move and turn
  Space         Attack an adjacent target
  .             Wait one turn
  e             Use the stairs or entrance underfoot
  < / >         Go up / down
  ,             Pick up an item
  o             Auto-explore
  Tab           Take one step toward an enemy or attack once
  X             Open the map
  i             Open inventory, including potions
  I             Inspect your character and equipment
  m             Manage skill training
  A             View abilities and mutations
  B             Open spells, the spell library and special abilities
  Z             Cast a memorized spell
  L             Read message history and check runes
  F1            Show controls
  F2 or backtick  Toggle the classic view and key bindings
  F3            Switch between English and Chinese
  F4            Read the current level again
  Q             Save and exit. Press uppercase Y if asked to confirm.

IMPORTANT: In classic view, uppercase S saves and exits. Uppercase Q
abandons the character. Lowercase q drinks a potion in classic view
and requests a save and exit in first person.

Walk into a door to open it or an enemy to attack. On the map, click
a visible tile or move the cursor with the arrows. Selecting a tile
does not move your character. Press Enter to travel or Esc to cancel.
The camera follows at about eight tiles per second. Esc stops travel.
Crawl interrupts travel when it detects danger.

Select a spell with Z, aim with the arrows, confirm with Space or cancel
with Esc. Targeting keeps the first-person view with a map inset.
Moving or turning can interrupt
the casting animation without adding a turn. FAIL means the spell failed.
NO MP means you need more magic points.

At a death prompt, uppercase Y ends the run and uppercase N revives the
character in place. Space, Enter and Esc leave the decision open.
For other prompts, follow the displayed keys. Use uppercase S, I or D
when choosing an attribute. Space or Enter advances message pages.


MENUS AND COMBAT

Click a category, then a tab, or press its displayed number. Esc goes
back one level. In lists that use letters or numbers for selection,
click the tabs to change pages. Some controls collapse in narrow windows.

Character (I)
  Cyan slots hold equipment, gold slots are empty, and gray or purple
  slots are unavailable, occupied or melded. Click gear for details.
  Press 5 for attributes, resistances and regeneration, or 1 to return.

Skills (m) and mutations (A)
  Click a skill row to cycle through normal, focused and paused training.
  Automatic mode follows recent use. Manual mode uses training weights.
  Press / to switch modes and * to show all skills. To set a target,
  choose the skill, type a level and press Enter. In the mutations list,
  select a lettered entry to see its effects and unlock requirements.

Inventory (i) and magic (B)
  Use the left and right arrows or Tab to move between equipment,
  potions, scrolls, and wands or miscellaneous items. Select an item
  with Enter or its letter. The spell library opens in memorization
  mode. Press Tab to switch to descriptions. Search by English name.
  Some Chinese descriptions are abridged. F3 shows the English text.

Religion
  Stand on an altar and press > to pray. Press ! to cycle through the
  overview, powers and punishments. When joining is available, press
  J or Enter to worship. Use I then 4, or ^, to inspect your religion.
  B then 3 shows divine abilities. More dots indicate a higher piety cost.

Enemies and damage
  Click the information icon, health bar, HP number or enemy list entry
  to inspect a creature without taking a turn. Use < and > to page
  through the list. Enter or Esc closes it. For the original description,
  press x, move the cursor onto the monster and press v.

  Bars show six wound levels. Orange numbers show confirmed HP loss,
  capped at the target's remaining HP. Uncertain values are omitted.
  MISS, BLOCK, RESIST, IMMUNE and 0 describe the result of an attack.
  Red numbers above your health bar show net HP loss this turn. DODGE
  and BLOCK indicate that you evaded or blocked an attack.

The bundled DCSS 0.35.0 engine resolves turns. The front end reads the
console and updates visible terrain after actions such as digging.
Models share silhouettes and equipment is drawn by category. Check the
inventory for exact items. Transparent walls, traps and some effects
are approximate. If the view falls out of sync, press F4 or use F2 to
complete the action in classic view and switch back.


MUSIC AND SOUND

In the lobby, press F4. Use Up and Down to select lobby or combat music.
Use Left and Right to adjust by five percentage points, or click a bar.
M toggles mute. R resets the selected setting to 80%. Settings are saved
in music-volume.txt and combat-volume.txt. Action and interface effects
play independently. SSH sessions are silent. Linux uses paplay or aplay
for local sound. If neither program is available, playback is disabled.

Only one music track plays at a time. Event music takes over the same
channel. When it ends, the current scene determines which track resumes.
Lobby music continues through character creation. In play, music follows
the dungeon branch, nearby threats, combat, critical health, rest and
the escape with the Orb of Zot. Actions and game messages trigger sound
effects. Hovering is silent. Potion sounds use two CC0 recordings by
qubodup. See app/music/licenses for audio sources and permissions.

Keep app/music intact. The clip IDs in assets.csv correspond to entries
in bank.json. The audio is stored in game.pcm. No extra decoder is needed.


SAVES, IMPORTS AND BACKUPS

On Windows, drag a saved DCSS 0.35 .cs file onto DCSS_3D.cmd after closing
the original game. On Linux, pass the file path to the launcher as shown
above. The game works on a separate copy. Importing identical content
resumes that copy. Changed content creates another folder. Never open
the same character in two processes.

  game/characters/saves           Lobby characters
  game/estate/saves               EmberVale
  game/import_<hash>/saves        Imported characters
  stone_soup-console-0.35/saves   Separate classic console saves

To remove a lobby character, select it and press Del or click Delete.
Confirm with uppercase Y or the confirmation button. Enter or Esc cancels.
The backup remains under game/characters/deleted_saves. To restore it,
close the game, put the .cs file back in game/characters/saves and put
its camera JSON back in game/characters. Avoid overwriting a newer save.

For migration, close the game and copy the entire DCSS_3D_v1.1 folder,
including game. Keep the launchers with the rest of the package.


COMPONENTS AND LICENSES

  app/                         First-person interface, renderer and data
  stone_soup-console-0.35/      DCSS engine, game data and console files
  runtime/                     Windows CPython 3.14.5 and NumPy 2.5.5
  linux/runtime.tar.gz         Linux runtime and engine
  linux/sources.txt            Linux component sources
  game/                        Local saves and cache, created on demand

Keep the original dat directory intact. Crawl loads maps in dat/des/test
during startup. The model data in app/models.json comes from
https://github.com/crawl/crawl/tree/0.35.0/crawl-ref/source

DCSS licensing and credits are in stone_soup-console-0.35/LICENSE and
stone_soup-console-0.35/docs/CREDITS.txt. See runtime/LICENSE.txt for
CPython and runtime/Lib/site-packages/numpy-2.5.5.dist-info/licenses for
NumPy. The corresponding dist-info folders under
stone_soup-console-0.35/zh_console/deps cover pywinpty, pyte and wcwidth.
