# Arrow Shooter

**Arrow Shooter** is an accessible, sound-first 2D directional bug-shooting game for **Windows**, **Linux and Sona**, and **Android**, built with **NVGT (NonVisual Gaming Toolkit)** and designed for blind and sighted players.

## Features

- **Pure arrow-key, Enter, and Arrow Bomb gameplay**: Move and aim Up, Down, Left, or Right with the arrow keys, hold Shift + Arrow to turn in place, press or hold Enter to shoot triple high-power arrows at double-time speed, and press B, F, or Ctrl + Enter to launch explosive Arrow Bombs.
- **3D HRTF and 2D spatial audio**: Every bug buzzes, clicks, or rumbles in real time around you on a 21x21 garden grid, with distinct sounds for footsteps, fence bumps, bowstring release, arrow flight, arrow bombs and explosions, hits, splats, power-ups, boosts, radar pings, and wave fanfares.
- **Target alignment tick**: Optional gentle harmonic tick alerts you when a bug is lined up straight in front of your bow, rising in pitch as the bug gets closer.
- **5 Bug types and Boss waves**: Beetles, Flies, Wasps, Armored Tank Beetles, and the Swarm Queen Boss on every 5th wave.
- **In-game items, power-ups, and 4 modes**: Health Potion, Medkit, Arrow Bomb Crate, Rapid Quiver, Piercing Arrows, and Power Boost (double damage, arrow speed, score, and faster movement) across Easy, Normal, Hard, and Practice Arena modes.
- **Full screen reader support on every system**: Speaks menus, status checks, radar distances, and wave announcements through NVDA (or JAWS, Narrator) on Windows, Linda (or Orca) on Sona and Linux, and TalkBack on Android. Falls back to SAPI, speech-dispatcher, or the phone's voice when no screen reader runs. On Android the game detects TalkBack every second, queues startup and menu speech without cutting off, adapts tap and compound-swipe gestures for TalkBack, and fires full double-time bursts on every tap. Plus an interactive **Learn Game Sounds** menu.
- **Touch gestures**: With TalkBack on, double tap to select or fire a double-time burst, double tap and hold then swipe to move, and use compound swipes (up-down for Arrow Bombs, down-up for items, left-right for health, right-left for score). Pause TalkBack for instant 1/2/3-finger gestures. See README.txt for the full list.
- **Spoken power-ups and items**: When an item appears the game says what it is and where. Press Q to hear it again.

## Controls

- **Arrow keys (Up, Down, Left, Right)**: Walk in that direction and aim your bow.
- **Shift + Arrow key**: Turn in place without stepping.
- **Enter**: Shoot three high-speed, high-power arrows side by side at double time; hold Enter to fire even faster.
- **B, F, or Ctrl + Enter**: Launch an explosive Arrow Bomb (4.5-step blast radius).
- **Space or R**: Radar ping (plays a ping from the nearest bug, speaks where it is, and how many bugs are in the garden).
- **Q**: Speak where the nearest item or power-up is and how long it stays.
- **C / H / S**: Speak Coordinates and facing / Health, bombs, and power-ups / Score, wave, and combo.
- **T**: Toggle target alignment tick.
- **Tab**: Toggle 3D HRTF headphone mode.
- **Minus / Equals (or Page Down / Page Up)**: Adjust master volume.
- **P or Escape**: Pause / Pause menu.

## Installing

- **Windows**: download `ArrowShooter-Windows.zip` from the latest GitHub Release, extract it, and run `ArrowShooter.exe`. NVDA reads the game.
- **Android**: download `ArrowShooter.apk` from the latest release and open it to install. TalkBack reads the game seamlessly without cutting off announcements, a single TalkBack double-tap selects menu items or fires a double-time burst, and TalkBack-safe compound swipes launch Arrow Bombs and check items or status. The phone's own voice takes over within 1 second if TalkBack is off or paused.
- **Sona**: run `sona/install-local.sh` in this folder. Arrow Shooter appears in the menu under Games, and Linda reads it.
- **Other Linux**: download `ArrowShooter-Linux.tar.gz`, extract it, and run `./ArrowShooter`. On NixOS, use `nix-build` instead.

## Building from Source

Requires **NVGT 0.90** (`https://nvgt.dev`).

```bash
# Run automated logic tests
nvgt tests/test_game_logic.nvgt

# Compile the Windows, Linux and Android versions
nvgt -c -pwindows arrow_shooter.nvgt
nvgt -c -plinux arrow_shooter.nvgt
nvgt -c -pandroid arrow_shooter.nvgt   # needs the Android SDK (ANDROID_HOME)

# Check that the Linux build speaks through Linda's speak service
# (private test setup: nothing reaches your screen, speakers or screen reader)
nix-build
nix-shell -p 'python3.withPackages(p:[p.pygobject3])' dbus xvfb pulseaudio xdotool speechd --run tests/linux_speech_check.sh
```

Note for Android: NVGT 0.90 passes an empty argument to `aapt2`, which then fails with "failed to open file". Put a small `aapt2` in front of the real one that drops empty arguments.

To regenerate the 39 synthesized WAV sound files using Python 3:

```bash
python3 tools/generate_sounds.py
```

## License

GNU Affero General Public License v3.0 (AGPL-3.0). See [LICENSE](LICENSE).
