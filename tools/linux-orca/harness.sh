#!/bin/bash
# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

# Runs as root in the container. /src is Simple IRC's code (read only), /h is this
# folder, /out collects the results.
set -u
mkdir -p /out && chmod 777 /out
: > /out/calls.log

# Stand-ins for the sound players and the file opener (see fakebin/record).
mkdir -p /opt/fakebin
fakes="paplay aplay xdg-open"; [ "${SOUND:-0}" = 1 ] && fakes="xdg-open"  # SOUND=1: real sound, through the Mac
for name in $fakes; do cp /h/fakebin/record /opt/fakebin/$name; chmod +x /opt/fakebin/$name; done

# A test certificate authority the container trusts, and a certificate for localhost,
# because Simple IRC only connects securely.
cd /tmp
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj "/CN=Test CA" -keyout ca.key -out ca.crt \
    -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" \
    -addext "subjectKeyIdentifier=hash" 2>/dev/null
openssl req -newkey rsa:2048 -nodes -subj "/CN=localhost" -keyout server.key -out server.csr 2>/dev/null
printf "subjectAltName=DNS:localhost,IP:127.0.0.1\nbasicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid\n" > san.ext
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 2 -extfile san.ext -out server.crt 2>/dev/null
cp ca.crt /usr/local/share/ca-certificates/test-ca.crt && update-ca-certificates >/dev/null 2>&1
chmod 644 server.key

cat > /tmp/ngircd.conf <<EOF
[Global]
Name = irc.test
Info = Test server
Listen = 127.0.0.1
Ports = 6667
ServerUID = tester
ServerGID = tester
[Options]
PAM = no
Ident = no
DNS = no
[SSL]
CertFile = /tmp/server.crt
KeyFile = /tmp/server.key
Ports = 6697
EOF
ngircd -n -f /tmp/ngircd.conf > /out/ngircd.log 2>&1 &
sleep 1

Xvfb :99 -screen 0 1280x800x24 > /out/xvfb.log 2>&1 &
sleep 1
# WATCH=1: show the screen over VNC (published on the Mac's 127.0.0.1 only).
if [ "${WATCH:-0}" = 1 ]; then
    x11vnc -display :99 -forever -shared -passwd simpleirc -rfbport 5900 -quiet > /out/vnc.log 2>&1 &
fi
chown -R tester:tester /out
mode=check; [ "${WATCH:-0}" = 1 ] && mode=watch
exec runuser -u tester -- env DISPLAY=:99 HOME=/home/tester MODE=$mode READER=${READER:-Orca} WINDOW_TABS=${WINDOW_TABS:-0} OUT=/out H=/h SRC=/src VENV=/opt/venv PROGRAM=${PROGRAM:-} PULSE_SERVER=${PULSE_SERVER:-} PATH=/opt/fakebin:$PATH \
    dbus-run-session -- bash /h/inner.sh
