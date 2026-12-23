#!/bin/sh
# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

# Installs Simple IRC Client for you alone, with no administrator password (release 9.51).
# In the folder you unpacked, type:
#
#     sh install.sh
#
# It puts the program in ~/.local/share/simple-irc, adds Simple IRC Client to your
# applications menu, and makes the command simple-irc. Running a newer version's
# install.sh updates it. Your settings, in ~/.config/SimpleIRC, are never touched.
#
# To remove it, type: simple-irc-uninstall
# (or: sh ~/.local/share/simple-irc/install.sh --uninstall)
set -eu

data="${XDG_DATA_HOME:-$HOME/.local/share}"
case "$data" in /*) ;; *) data="$HOME/.local/share" ;; esac
place="$data/simple-irc"
menu="$data/applications"
entry="$menu/simple-irc.desktop"
bin="$HOME/.local/bin"
portable="SimpleIRC-data"  # settings beside the program, when portable.txt is there

say() { printf '%s\n' "$*"; }

refresh_menu() {
    if command -v update-desktop-database > /dev/null 2>&1; then
        update-desktop-database "$menu" > /dev/null 2>&1 || true
    fi
}

uninstall() {
    for link in "$bin/simple-irc" "$bin/simple-irc-uninstall"; do
        # Only our own links: anything else of that name is left alone.
        if [ -L "$link" ]; then
            case "$(readlink "$link")" in "$place"/*) rm -f "$link" ;; esac
        fi
    done
    rm -f "$entry"
    refresh_menu
    if [ -d "$place/$portable" ]; then
        # Settings kept beside the program (portable.txt) stay, with nothing else.
        find "$place" -mindepth 1 -maxdepth 1 ! -name "$portable" -exec rm -rf {} +
        say "Simple IRC Client is removed."
        say "Its portable settings are kept in $place/$portable."
    elif [ -d "$place" ]; then
        rm -rf "$place"
        say "Simple IRC Client is removed."
    else
        say "Simple IRC Client was not installed in $place."
    fi
    say "Your settings and logs are kept in ~/.config/SimpleIRC. Delete that folder too if you"
    say "want them gone."
}

if [ "$(id -u)" = 0 ] && [ "${SIMPLE_IRC_AS_ROOT:-}" != 1 ]; then
    say "Please run this as yourself, without sudo: sh install.sh"
    say "It installs for you alone and needs no administrator password."
    exit 2
fi

case "$(basename "$0")" in simple-irc-uninstall) uninstall; exit 0 ;; esac
case "${1:-}" in
    --uninstall) uninstall; exit 0 ;;
    "") ;;
    *) say "Type sh install.sh to install, or sh install.sh --uninstall to remove it."; exit 2 ;;
esac

here="$(cd "$(dirname "$0")" && pwd)"
if [ ! -x "$here/SimpleIRC/SimpleIRC" ]; then
    say "The SimpleIRC folder is not beside install.sh. Unpack the whole download, then run"
    say "install.sh from inside the folder it makes."
    exit 1
fi

# A new copy goes in beside the old one first, and only then takes its place, so a
# failed copy never leaves you with half a program.
mkdir -p "$data" "$menu" "$bin"
new="$place.new"
old="$place.old"

# If this stopped between moving the old copy away and putting the new one in its place, the
# old copy is put back, with its portable settings, which may be in the new one by then.
put_back() {
    if [ -d "$old" ] && [ ! -e "$place" ]; then
        for keep in portable.txt "$portable"; do
            if [ -e "$new/$keep" ] && [ ! -e "$old/$keep" ]; then mv "$new/$keep" "$old/$keep"; fi
        done
        mv "$old" "$place"
    fi
}
put_back  # an earlier update that was stopped, such as by a power cut
if [ -d "$old/$portable" ] && [ ! -e "$place/$portable" ]; then
    # Left by an earlier version of this script: the settings go to the copy that is used now.
    for keep in portable.txt "$portable"; do
        if [ -e "$old/$keep" ] && [ ! -e "$place/$keep" ]; then mv "$old/$keep" "$place/$keep"; fi
    done
fi
rm -rf "$new"
cp -R "$here/SimpleIRC" "$new"
cp "$here/install.sh" "$new/install.sh"
for document in USER-GUIDE.md RELEASE-NOTES.md LICENSE.md THIRD-PARTY-NOTICES.md; do
    [ -f "$here/$document" ] && cp "$here/$document" "$new/$document"
done
[ -d "$here/licenses" ] && cp -R "$here/licenses" "$new/licenses"
chmod -R go-w "$new"
if [ -d "$place" ]; then
    rm -rf "$old"
    trap put_back EXIT
    trap 'exit 1' HUP INT TERM
    mv "$place" "$old"
    for keep in portable.txt "$portable"; do
        if [ -e "$old/$keep" ]; then mv "$old/$keep" "$new/$keep"; fi
    done
    mv "$new" "$place"
    trap - EXIT HUP INT TERM
    rm -rf "$old"
    action="updated"
else
    mv "$new" "$place"
    action="installed"
fi

ln -sf "$place/SimpleIRC" "$bin/simple-irc"
ln -sf "$place/install.sh" "$bin/simple-irc-uninstall"

cat > "$entry" << EOF
[Desktop Entry]
Type=Application
Name=Simple IRC Client
GenericName=IRC Chat
Comment=An IRC chat program made for screen reader users
Exec="$place/SimpleIRC"
Terminal=false
Categories=Network;Chat;IRCClient;
Keywords=IRC;chat;screen reader;Orca;
StartupNotify=true
EOF
refresh_menu

version="$(sed -n 's/^## NEW IN //p' "$place/RELEASE-NOTES.md" 2> /dev/null | head -n 1)"
say "Simple IRC Client ${version:+$version }is $action."
say "Start it from your applications menu: it is called Simple IRC Client."
case ":$PATH:" in
    *":$bin:"*) say "Or type simple-irc in a terminal." ;;
    *) say "The command simple-irc is in $bin, which this terminal does not look in yet."
       say "It usually does after you sign out and in again. Until then, type $bin/simple-irc" ;;
esac
say "To remove it later, type simple-irc-uninstall"
