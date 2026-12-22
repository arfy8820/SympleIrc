#!/bin/bash
# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

# The desktop session, run inside dbus-run-session by harness.sh (in the container) or
# run-wsl.sh (in WSL): the accessibility bus, Speech Dispatcher, Orca with its debug
# log, the friend bot and Simple IRC, then the checklist tests.
#
# It reads, from the environment:
#   H      this folder            SRC   Simple IRC's code     VENV  the Python with wxPython
#   OUT    where results go       MODE  check (the default), watch or listen       READER Orca (default) or Cthulhu

# check runs the tests and stops. watch runs them and leaves everything open. listen
# runs no tests: the chosen reader and Simple IRC open for a person to use and hear.
set -u
H=${H:-/h} SRC=${SRC:-/src} OUT=${OUT:-/out} VENV=${VENV:-/opt/venv} MODE=${MODE:-check} READER=${READER:-Orca}
export OUT
export XDG_RUNTIME_DIR=$HOME/.xdg-runtime && mkdir -p "$XDG_RUNTIME_DIR" && chmod 700 "$XDG_RUNTIME_DIR"
export XDG_CONFIG_HOME=$HOME/.config NO_AT_BRIDGE=0 GTK_A11Y=atspi PYTHONDONTWRITEBYTECODE=1

stop_all() {
    [ -n "${APP:-}" ] && kill "$APP" 2>/dev/null
    [ -n "${READER_PID:-}" ] && kill "$READER_PID" 2>/dev/null
    [ -n "${BOT:-}" ] && kill "$BOT" 2>/dev/null
    pidfile=$XDG_RUNTIME_DIR/speech-dispatcher/pid/speech-dispatcher.pid
    [ -f "$pidfile" ] && kill "$(cat "$pidfile")" 2>/dev/null
    jobs -p | xargs -r kill 2>/dev/null
}
trap stop_all EXIT

gsettings set org.gnome.desktop.interface toolkit-accessibility true 2>/dev/null
gsettings set org.gnome.desktop.a11y.applications screen-reader-enabled true 2>/dev/null
/usr/libexec/at-spi-bus-launcher --launch-immediately > "$OUT/atspi.log" 2>&1 &
sleep 1
if [ "$MODE" != listen ] && command -v openbox > /dev/null; then
    openbox > "$OUT/wm.log" 2>&1 &
    sleep 1
fi

# Speech Dispatcher, with espeak-ng, writing what it is asked to say into its log.
mkdir -p "$XDG_CONFIG_HOME/speech-dispatcher" "$OUT/speechd"
printf 'LogLevel 5\nLogDir "%s/speechd"\nAudioOutputMethod "pulse,alsa,libao"\nDefaultModule espeak-ng\nAddModule "espeak-ng" "sd_espeak-ng" "espeak-ng.conf"\n' \
    "$OUT" > "$XDG_CONFIG_HOME/speech-dispatcher/speechd.conf"
speech-dispatcher -d -t 0 > "$OUT/speechd-start.log" 2>&1
sleep 1

if [ "$READER" = Cthulhu ]; then
    cthulhu --version > "$OUT/reader-version.txt" 2>&1 || true
    cthulhu --replace --no-tentacles --debug-file="$OUT/reader.log" > "$OUT/reader-stdout.log" 2>&1 &
    READER_PID=$!
    sleep 5
    dbus-monitor --session "type='method_call',interface='org.stormux.Cthulhu1.Service'" \
        > "$OUT/presented.log" 2>&1 &
else
    orca --version > "$OUT/reader-version.txt" 2>&1
    if orca --help 2>&1 | grep -q -- '--debug-file'; then
        orca --replace --debug-file="$OUT/reader.log" > "$OUT/reader-stdout.log" 2>&1 &
    else
        orca --replace --debug > "$OUT/reader.log" 2>&1 &
    fi
    READER_PID=$!
    sleep 4
    dbus-monitor --session "type='method_call',interface='org.gnome.Orca.Service',member='PresentMessage'" \
        > "$OUT/presented.log" 2>&1 &
fi
python3 "$H/bot.py" > "$OUT/bot-stdout.log" 2>&1 &
BOT=$!

# The list of windows and the people list are off at first, so they are switched on here.
# Settings saved with the program's own code: one test server, localhost:6697, #test.
# HOME is a folder of its own for the run, so these never replace anyone's settings.
SRC=$SRC "$VENV/bin/python" - << 'EOF' > "$OUT/seed.log" 2>&1
import os
import sys
sys.path.insert(0, os.path.join(os.environ["SRC"], "src"))
from dataclasses import replace
from simple_irc.settings.settings_store import ServerProfile, read_settings, save_settings
settings, _ = read_settings()
server = ServerProfile(name="Test", server="localhost", port=6697, nick="Tester", channels="#test", id="test1")
print(
    save_settings(
        replace(
            settings,
            servers=(server,),
            buffers=True,
            window_tabs=os.environ.get("WINDOW_TABS") == "1",
            people_list=True,
            speak_with="cthulhu" if os.environ.get("READER") == "Cthulhu" else settings.speak_with,
        )
    )
)
EOF

if [ -n "${PROGRAM:-}" ]; then
    "$PROGRAM" > "$OUT/app.log" 2>&1 &  # a built copy (since 9.51)
else
    cd "$SRC" && "$VENV/bin/python" main.py > "$OUT/app.log" 2>&1 &
fi
APP=$!

case "$MODE" in
    listen)
        echo "Orca and Simple IRC are open. Close Simple IRC to end." | tee "$OUT/summary.txt"
        wait "$APP"
        ;;
    watch)
        sleep 30  # time to connect to the screen before the tests start
        (cd "$H" && python3 checklist_test.py > "$OUT/tests.log" 2>&1)
        echo "Tests done; Simple IRC stays open until it is closed or the container stops." >> "$OUT/report.txt"
        wait "$APP"
        ;;
    *)
        (cd "$H" && python3 checklist_test.py > "$OUT/tests.log" 2>&1)
        ;;
esac
