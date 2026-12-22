#!/bin/bash
# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

# Runs the Linux checklist from release 9.19 in a Linux container, with Orca.
# From the project folder:  bash tools/linux-orca/run.sh [--watch] [--sound] [--program=PATH]
#
#   --watch  shows the container's screen over VNC, on this computer only
#            (vnc://localhost:5901, password simpleirc), and keeps the program open
#            afterwards to try by hand. Stop it with: docker stop simpleirc-orca
#   --sound  plays the sounds and Orca's voice on this computer: through WSLg's sound
#            server in WSL, or otherwise a PulseAudio server listening on port 4713.
#   --program=PATH  tests a built copy instead of the source code (since 9.51), such as
#            SimpleIRC/SimpleIRC in an unpacked Linux download.
#
# Results: tools/linux-orca/out/summary.txt (one line for each checklist item) and
# out/report.txt (every step, with what Orca said). See README.md.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
out="$here/out"

docker build -t simpleirc-orca "$here"
rm -rf "$out" && mkdir -p "$out"

args=()
for option in "$@"; do
    case "$option" in
        --watch) args+=(-e WATCH=1 -p 127.0.0.1:5901:5900) ;;
        --sound)
            if [ -S /mnt/wslg/PulseServer ]; then
                args+=(-e SOUND=1 -e PULSE_SERVER=unix:/mnt/wslg/PulseServer -v /mnt/wslg:/mnt/wslg)
            else
                args+=(-e SOUND=1 -e PULSE_SERVER=tcp:host.docker.internal:4713)
            fi
            ;;
        --program=*)
            program="${option#--program=}"
            [ -f "$program" ] || { echo "No program at $program"; exit 2; }
            folder="$(cd "$(dirname "$program")" && pwd)"
            args+=(-v "$folder":/program:ro -e PROGRAM="/program/$(basename "$program")")
            ;;
        *) echo "Unknown option: $option (use --watch, --sound and --program=PATH)"; exit 2 ;;
    esac
done

docker run --rm --name simpleirc-orca --user root ${args[@]+"${args[@]}"} \
    -v "$repo":/src:ro -v "$here":/h:ro -v "$out":/out simpleirc-orca bash /h/harness.sh

echo
cat "$out/summary.txt" 2>/dev/null || echo "No summary was written: see $out/report.txt and $out/app.log"
