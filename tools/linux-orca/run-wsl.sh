#!/bin/bash
# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

# The Linux checklist with Orca, straight in WSL (or any Ubuntu), without Docker.
# From the project folder, in Windows:
#
#   wsl -d Ubuntu -u root -- bash tools/linux-orca/run-wsl.sh --setup   once: installs packages
#   wsl -d Ubuntu -- bash tools/linux-orca/run-wsl.sh                   runs the checklist tests
#   wsl -d Ubuntu -- bash tools/linux-orca/run-wsl.sh --listen          Orca and Simple IRC, to use
#
# To test a built copy, such as the Linux download's, instead of the source code, name
# its program after the option (since 9.51): ... run-wsl.sh "" /path/to/SimpleIRC/SimpleIRC
#
# The tests run on a hidden screen, so nothing appears on the desktop. --listen opens
# Orca and Simple IRC on the Windows desktop (through WSLg), speaking on its speakers.
# Everything else, the test settings included, lives in a folder of its own that is
# deleted afterwards: nothing in your own home folder or system changes, apart from
# --setup's packages and the wxPython built once into ~/.cache/simpleirc-orca.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
out="$here/out"
mode=check
program="${2:-}"
if [ -n "$program" ]; then
    [ -x "$program" ] || { echo "Not a program that can run: $program"; exit 2; }
    program="$(cd "$(dirname "$program")" && pwd)/$(basename "$program")"
fi

case "${1:-}" in
    --setup)
        [ "$(id -u)" = 0 ] || { echo "Run --setup as root: wsl -d Ubuntu -u root -- bash $0 --setup"; exit 2; }
        export DEBIAN_FRONTEND=noninteractive
        apt-get update
        apt-get install -y --no-install-recommends \
            python3 python3-dev python3-venv python3-pip build-essential pkg-config \
            libgtk-3-dev libnotify-dev libsdl2-dev freeglut3-dev libglu1-mesa-dev \
            libgstreamer-plugins-base1.0-dev libjpeg-dev libpng-dev libtiff-dev libwebkit2gtk-4.1-dev \
            xvfb xdotool x11-utils dbus-x11 at-spi2-core gnome-themes-extra openbox \
            orca python3-pyatspi speech-dispatcher speech-dispatcher-espeak-ng espeak-ng \
            pulseaudio-utils alsa-utils xdg-utils ngircd openssl ca-certificates
        # Debian starts ngircd as a service; the tests run their own, so stop that one.
        systemctl disable --now ngircd 2> /dev/null || true
        echo "Packages installed. Now run, as your own user: bash tools/linux-orca/run-wsl.sh"
        exit 0
        ;;
    --listen) mode=listen ;;
    "") ;;
    *) echo "Unknown option: $1 (use --setup, --listen, or nothing)"; exit 2 ;;
esac

for tool in orca Xvfb ngircd xdotool speech-dispatcher openssl; do
    command -v "$tool" > /dev/null || { echo "$tool is missing: run --setup first (as root)."; exit 2; }
done

# wxPython, prismatoid, cryptography and python-socks, at the versions pyproject.toml pins, built once (the long step).
venv="$HOME/.cache/simpleirc-orca/venv"
if [ ! -x "$venv/bin/python" ] || ! "$venv/bin/python" -c "import wx, prism, cryptography, python_socks" 2> /dev/null; then
    echo "Building wxPython once; this takes 20 to 40 minutes."
    python3 -m venv "$venv"
    "$venv/bin/pip" install --upgrade pip setuptools wheel
    "$venv/bin/pip" install wxPython==4.3.2 prismatoid==0.18.4 cryptography==51.0.1 python-socks==3.2.2
fi

run="$(mktemp -d)"
cleanup() {
    [ -n "${irc:-}" ] && kill "$irc" 2> /dev/null
    [ -n "${screen:-}" ] && kill "$screen" 2> /dev/null
    rm -rf "$run"
}
trap cleanup EXIT
rm -rf "$out" && mkdir -p "$out" "$run/home" "$run/bin"
: > "$out/calls.log"

# A test certificate, trusted only by this run (SSL_CERT_FILE), never by the system.
cd "$run"
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj "/CN=Test CA" -keyout ca.key -out ca.crt \
    -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" \
    -addext "subjectKeyIdentifier=hash" 2> /dev/null
openssl req -newkey rsa:2048 -nodes -subj "/CN=localhost" -keyout server.key -out server.csr 2> /dev/null
printf "subjectAltName=DNS:localhost,IP:127.0.0.1\nbasicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid\n" > san.ext
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 2 -extfile san.ext -out server.crt 2> /dev/null
cat /etc/ssl/certs/ca-certificates.crt ca.crt > trusted.pem

cat > ngircd.conf << EOF
[Global]
Name = irc.test
Info = Test server
Listen = 127.0.0.1
Ports = 6667
PidFile = $run/ngircd.pid
[Options]
PAM = no
Ident = no
DNS = no
[SSL]
CertFile = $run/server.crt
KeyFile = $run/server.key
Ports = 6697
EOF
ngircd -n -f "$run/ngircd.conf" > "$out/ngircd.log" 2>&1 &
irc=$!
sleep 1

if [ "$mode" = check ]; then
    # Stand-ins for the sound players and the file opener, so the tests can see them used.
    for name in paplay aplay xdg-open; do cp "$here/fakebin/record" "$run/bin/$name"; chmod +x "$run/bin/$name"; done
    Xvfb :99 -screen 0 1280x800x24 > "$out/xvfb.log" 2>&1 &
    screen=$!
    sleep 1
    display=:99
else
    display="${DISPLAY:-:0}"  # WSLg's desktop
fi

cd "$repo"
env HOME="$run/home" DISPLAY="$display" GDK_BACKEND=x11 SSL_CERT_FILE="$run/trusted.pem" \
    PATH="$run/bin:$PATH" MODE="$mode" OUT="$out" H="$here" SRC="$repo" VENV="$venv" PROGRAM="$program" \
    dbus-run-session -- bash "$here/inner.sh"

echo
cat "$out/summary.txt" 2> /dev/null || echo "No summary was written: see $out/report.txt and $out/app.log"
