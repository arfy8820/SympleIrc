#!/bin/bash
# Inside the desktop session, as the tester user: the accessibility bus, a window
# manager, Speech Dispatcher, Orca with its debug log, the friend bot, Simple IRC,
# then the checklist driver.
set -u
export XDG_RUNTIME_DIR=/tmp/xdg-tester && mkdir -p "$XDG_RUNTIME_DIR" && chmod 700 "$XDG_RUNTIME_DIR"
export XDG_CONFIG_HOME=$HOME/.config NO_AT_BRIDGE=0 GTK_A11Y=atspi PYTHONDONTWRITEBYTECODE=1

gsettings set org.gnome.desktop.interface toolkit-accessibility true 2>/dev/null
gsettings set org.gnome.desktop.a11y.applications screen-reader-enabled true 2>/dev/null
/usr/libexec/at-spi-bus-launcher --launch-immediately > /out/atspi.log 2>&1 &
sleep 1
command -v openbox >/dev/null && { openbox > /out/wm.log 2>&1 & sleep 1; }

# Speech Dispatcher writes what it is asked to say into its log.
mkdir -p $XDG_CONFIG_HOME/speech-dispatcher /out/speechd
printf 'LogLevel 5\nLogDir "/out/speechd"\nAudioOutputMethod "pulse,alsa,libao"\nDefaultModule espeak-ng\nAddModule "espeak-ng" "sd_espeak-ng" "espeak-ng.conf"\n' \
    > $XDG_CONFIG_HOME/speech-dispatcher/speechd.conf
speech-dispatcher -d -t 0 > /out/speechd-start.log 2>&1
sleep 1

orca --version > /out/orca-version.txt 2>&1
if orca --help 2>&1 | grep -q -- '--debug-file'; then
    orca --replace --debug-file=/out/orca.log > /out/orca-stdout.log 2>&1 &
else
    orca --replace --debug > /out/orca.log 2>&1 &
fi
sleep 4

python3 /h/bot.py > /out/bot-stdout.log 2>&1 &

# Settings saved with the program's own code: one test server, localhost:6697, #test.
/opt/venv/bin/python - <<'EOF' > /out/seed.log 2>&1
import sys
sys.path.insert(0, "/src/src")
from dataclasses import replace
from simple_irc.settings.settings_store import ServerProfile, read_settings, save_settings
settings, _ = read_settings()
server = ServerProfile(name="Test", server="localhost", port=6697, nick="Tester", channels="#test", id="test1")
print(save_settings(replace(settings, servers=(server,))))
EOF

cd /src && /opt/venv/bin/python main.py > /out/app.log 2>&1 &
APP=$!
[ "${WATCH:-0}" = 1 ] && sleep 30  # time to open Screen Sharing before it starts
python3 /h/drive.py > /out/drive.log 2>&1
if [ "${WATCH:-0}" = 1 ]; then
    echo "Checklist done; the desktop stays up until the container is stopped." >> /out/report.txt
    wait $APP  # keeps running while you use it; close the program or stop the container to end
else
    kill $APP 2>/dev/null
    sleep 1
fi
