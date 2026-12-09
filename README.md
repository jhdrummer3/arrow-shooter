# Arrow Shooter

**Arrow Shooter** is an accessible, sound-first 2D directional bug-shooting game for **Windows**, built with **NVGT (NonVisual Gaming Toolkit)** and designed for blind and sighted players.

## Features

- **Pure arrow-key and Enter gameplay**: Move and aim Up, Down, Left, or Right with the arrow keys, hold Shift + Arrow to turn in place, and press Enter to shoot arrows.
- **3D HRTF and 2D spatial audio**: Every bug buzzes, clicks, or rumbles in real time around you on a 21x21 garden grid, with distinct sounds for footsteps, fence bumps, bowstring release, arrow flight, hits, splats, power-ups, radar pings, and wave fanfares.
- **Target alignment tick**: Optional gentle harmonic tick alerts you when a bug is lined up straight in front of your bow, rising in pitch as the bug gets closer.
- **5 Bug types and Boss waves**: Beetles, Flies, Wasps, Armored Tank Beetles, and the Swarm Queen Boss on every 5th wave.
- **Power-ups and 4 modes**: Health Potion, Rapid Quiver, and Piercing Arrows across Easy, Normal, Hard, and Practice Arena modes.
- **Full screen reader and TTS support**: Speaks menus, status checks, radar distances, and wave announcements automatically through Windows screen readers (NVDA, JAWS, Narrator) or SAPI speech, plus an interactive **Learn Game Sounds** menu.

## Controls

- **Arrow keys (Up, Down, Left, Right)**: Walk in that direction and aim your bow.
- **Shift + Arrow key**: Turn in place without stepping.
- **Enter**: Shoot an arrow in the direction you face.
- **Space or R**: Radar ping (plays a ping from the nearest bug and speaks its direction and distance).
- **C / H / S**: Speak Coordinates and facing / Health and power-ups / Score, wave, and combo.
- **T**: Toggle target alignment tick.
- **Tab**: Toggle 3D HRTF headphone mode.
- **Minus / Equals (or Page Down / Page Up)**: Adjust master volume.
- **P or Escape**: Pause / Pause menu.

## Playing on Windows

Download `ArrowShooter-Windows.zip` from the latest GitHub Release, extract the folder, and run `ArrowShooter.exe`.

## Building from Source

Requires **NVGT 0.90** (`https://nvgt.dev`).

```bash
# Run automated logic tests
nvgt tests/test_game_logic.nvgt

# Compile portable Windows release bundle
nvgt -c -pwindows arrow_shooter.nvgt
```

To regenerate the 34 synthesized WAV sound files using Python 3:

```bash
python3 tools/generate_sounds.py
```

## License

GNU General Public License v3.0. See [LICENSE](LICENSE).
