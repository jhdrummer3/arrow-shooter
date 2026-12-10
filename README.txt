Arrow Shooter v1.5.0
Accessible Directional Bug-Shooting Audio Game
for Windows (NVDA), Linux and Sona (Linda), and Android (TalkBack)
Built with NVGT (NonVisual Gaming Toolkit)

HOW TO PLAY
-----------
Bugs are invading the 21x21 garden! Listen closely with headphones or stereo
speakers to hear where each bug is buzzing, skittering, or crawling around you.
Use your arrow keys to walk and aim, press Enter for rapid double-time triple
arrows, or press B to blast swarms with an arrow bomb!

CONTROLS
--------
- Up / Down / Left / Right Arrow: Move one step in that direction and aim your bow.
  Hold an arrow key to keep walking smoothly.
- Shift + Arrow Key: Turn in place to aim without taking a step.
- Enter (Return or Numpad Enter): Shoot three high-speed, high-power arrows side
  by side at double time. Hold Enter down to fire even faster.
- B, F, or Ctrl + Enter: Launch an arrow bomb that explodes in a 4.5-step radius,
  blasting nearby bugs.
- Space or R: Radar ping. Plays a sonar ping at the nearest bug, speaks where
  it is, and how many bugs are in the garden.
- C: Speak your current coordinates and facing direction.
- H: Speak your current health, arrow bombs, and active power-up timers.
- Q: Speak where the nearest item or power-up is and how long it stays.
- S: Speak your score, wave number, combo, and remaining bugs.
- T: Toggle the target alignment tick sound on or off.
- Tab: Toggle 3D HRTF headphone spatial audio on or off.
- Minus / Equals (or Page Down / Page Up): Lower or raise master volume.
- P or Escape: Pause the game or open the pause menu.
- Alt + F4: Exit the game.

BUGS
----
- Beetle (1 HP): Steady crawling skitter.
- Fly (1 HP): Fast zigzagging buzz.
- Wasp (2 HP): Aggressive drone that flies straight toward you.
- Tank Beetle (3 HP): Heavy slow armored rumble.
- Swarm Queen Boss (Wave 5, 10, 15...): Heavy boss hum that summons helper flies.

ITEMS AND POWER-UPS
-------------------
Defeated bugs drop items, and extra items appear periodically in the garden.
When one appears, the game says what it is and where, for example "Power Boost
appeared, 3 steps right". Walk onto it within 25 seconds to pick it up, or
press Q to hear where it is:
- Health Potion: Restores 2 health points.
- Medkit: Restores 4 health points (or +50 points at full health).
- Arrow Bomb Crate: Adds 2 arrow bombs (or +50 points when full).
- Rapid Quiver: Boosts firing speed even further for 14 seconds.
- Piercing Arrows: Extra damage and arrows pass through multiple bugs for 14 seconds.
- Power Boost: Doubles arrow damage, arrow speed, score, and boosts walking speed
  and reload speed for 15 seconds.

TOUCH SCREEN AND ANDROID
------------------------
- With TalkBack on:
  - Double tap with one finger: shoot a double-time burst of three rapid triple-arrow volleys! In menus, double tap to choose an item.
  - Double tap and hold with one finger, then swipe up, down, left or right: walk and aim, or browse menus.
  - Swipe up then down in one motion (double tap and hold first): launch an arrow bomb.
  - Swipe down then up in one motion (double tap and hold first): hear where the nearest item or power-up is.
  - Swipe left then right in one motion (double tap and hold first): hear health, arrow bombs, and active power-ups or boosts.
  - Swipe right then left in one motion (double tap and hold first): hear score, wave, and bugs left.
  - Tap and hold with one finger (or double tap and hold): radar ping.
- With TalkBack off or paused:
  - Swipe up, down, left or right with one finger: walk and aim that way. In menus, swipe up, down, left or right to move through choices.
  - Double tap with one finger: shoot a double-time burst of three rapid triple-arrow volleys. In menus, double tap to choose.
  - Swipe with two fingers: turn in place to face that way.
  - Tap and hold with one finger: radar ping.
  - Tap once with two fingers: score, wave and bugs left.
  - Double tap with two fingers: health, arrow bombs, and power-ups or boosts.
  - Tap and hold with two fingers: where the nearest power-up is.
  - Tap once with three fingers: your position and which way you face.
  - Swipe up with three fingers: launch an arrow bomb.
  - Swipe down with three fingers, or the Back button: pause, or go back in a menu.
- Double tap with three fingers, or F12: choose where speech goes: automatic,
  always TalkBack, or always the phone's own voice. Also in Settings, under
  Phone Speech. The game remembers your choice.

PLAYING WITH TALKBACK
---------------------
- Speech and touch controls adapt automatically: while TalkBack is on, the game
  speaks through TalkBack, queues related announcements so startup and menu
  prompts do not cut each other off, and lets a single TalkBack double-tap
  shoot or choose a menu item right away.
- While TalkBack is off or paused, the game checks every 1 second, switches to
  the phone's own voice, and enables quick one-finger swipes and multi-finger
  gestures automatically.
- With TalkBack on, you can also pause TalkBack with its shortcut for quick
  one-finger swipes, then turn TalkBack back on afterwards.
- The Back button always pauses the game (with a Read Full Status option right
  in the pause menu), or goes back in a menu.

SCREEN READERS AND SPEECH
-------------------------
- Windows: the game speaks through NVDA (or JAWS, Narrator and others), and
  uses Windows voices (SAPI) if no screen reader is running.
- Sona and Linux: the game speaks through Linda (or Orca), and uses
  speech-dispatcher if no screen reader is running.
- Android: the game speaks through TalkBack while it is on, and through the
  phone's own voice otherwise. See PLAYING WITH TALKBACK.
You can preview every sound in the "Learn Game Sounds" menu before playing.

INSTALLING
----------
- Windows: download ArrowShooter-Windows.zip from the latest GitHub release,
  extract it, and run ArrowShooter.exe.
- Android: download ArrowShooter.apk from the latest GitHub release and open it
  to install. Allow installing from this source if Android asks.
- Sona: in the game's folder run sona/install-local.sh. It appears in the
  menu under Games.
- Other Linux: download ArrowShooter-Linux.tar.gz, extract it, and run
  ./ArrowShooter.
