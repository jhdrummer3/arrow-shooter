#!/usr/bin/env bash
# Checks that the Linux build speaks through the screen reader's speak service
# (the one Linda answers), in a private test setup: its own runtime folder,
# home, D-Bus session, hidden display (Xvfb :87) and silent sound server.
# Nothing reaches your screen, speakers or the screen reader you are using.
# Run: nix-shell -p 'python3.withPackages(p:[p.pygobject3])' dbus xvfb pulseaudio xdotool speechd --run tests/linux_speech_check.sh
# It tests result/bin/arrow-shooter, so run nix-build first.
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd)
GAME=${GAME:-$HERE/result/bin/arrow-shooter}
if [ -z "${ARROW_PRIVATE:-}" ]; then
  T=$(mktemp -d /tmp/arrowtest.XXXX); mkdir -p "$T/run" "$T/home"; chmod 700 "$T/run"
  unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
  ARROW_PRIVATE=1 XDG_RUNTIME_DIR="$T/run" HOME="$T/home" XDG_CONFIG_HOME="$T/home/.config" \
    GAME="$GAME" T="$T" dbus-run-session -- "$0"; rc=$?
  rm -rf "$T"; exit $rc
fi
case "$XDG_RUNTIME_DIR" in /tmp/arrowtest.*) ;; *) echo "Not in the private setup, stopping."; exit 1;; esac
LOG=$T/spoken.txt; : > "$LOG"
printf 'pcm.!default { type null }\n' > "$T/asound.conf"; export ALSA_CONFIG_PATH=$T/asound.conf
pulseaudio -n --daemonize=no --exit-idle-time=-1 -L module-null-sink -L module-native-protocol-unix >/dev/null 2>&1 & PA=$!
python3 "$HERE/tests/fake_linda.py" "$LOG" & FL=$!
Xvfb :87 -nolisten tcp >/dev/null 2>&1 & X=$!
sleep 2; speech-dispatcher -s -t 0 >/dev/null 2>&1 & SPD=$!; sleep 2
DISPLAY=:87 "$GAME" >/dev/null 2>&1 & G=$!
sleep 4
for k in Return space h q s; do DISPLAY=:87 xdotool key $k; sleep 0.8; done
sleep 1; kill $G $FL $X $SPD 2>/dev/null; sleep 1; kill -9 $G 2>/dev/null; kill $PA 2>/dev/null
fail=0
for want in "Welcome to Arrow Shooter" "Play Game, Normal" "Wave 1" "Health" "arrow bombs" "No power-ups" "Score"; do
  grep -q "SAY: .*$want" "$LOG" && echo "ok: $want" || { echo "MISSING: $want"; fail=1; }
done
[ $fail = 0 ] && echo "Speech check passed." || { echo "Speech check failed. Heard:"; cat "$LOG"; }
exit $fail
