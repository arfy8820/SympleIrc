# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Report local playback from desktop players and supported browser tabs.

Windows reads system media sessions through PowerShell. macOS uses Apple
Events for scriptable players and browser tabs. Linux asks players over MPRIS
(linux_media.py; release 9.54). FastPlay also exposes playback
state in its accessible status bar. Only /nowplaying without "me" shares playback in IRC.

  /nowplaying, /np     says what is playing in the channel you are in, as an
                       action: "* Apple is listening to Song by Artist on YouTube"
  /nowplaying link     the same with a link to it (Alt+comma; release 9.50). See
                       song_links.py for which links are sent
  /nowplaying me       just tells you, and sends nothing (Alt+Shift+N)
  /nowplaying words is jamming to
                       your own words instead of "is listening to" (release 4.0);
                       {song} in them places the song; /nowplaying words off
                       goes back
  /media pause, next, back
                       plays or pauses, skips, or goes back, in the player
                       in use (Alt+Shift+K, Alt+Shift+PageDown,
                       Alt+Shift+PageUp; release 4.2)

  /media shuffle, /media repeat
                       shuffle on or off; repeat off, all, or this song, in
                       turn (release 4.4)
  /media shuffle on, off, status
                       sets shuffle, or only says how it is set (release 9.46.1).
                       Both are read back from the player before they are said,
                       and the answer is put in the message list too (repeat
                       since release 9.47.1)
  /media where         how far through the song or video: "1:23 of 3:45"
                       (release 4.6; Alt+Shift+I since 4.9)
  /media sleep 30m     pauses the player after 30 minutes; /media sleep says how
                       long is left, /media sleep off stops it (release 4.10)
  /media forward 30s, /media rewind 30s
                       jump ahead or back, 10 seconds if no time is given
                       (release 4.7)
  /songs               the last 10 songs heard since the program started,
                       newest first (release 4.3)

With "Tell me when the song playing changes" ticked on the Notifications tab
(release 4.1, off at first), the program looks every few seconds and says a
new song or video when one starts. It only tells you; nothing is sent."""

from __future__ import annotations

import base64
import html
import re
import subprocess
import sys
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

import wx

from simple_irc.settings.paths import windows_tool
from simple_irc.settings.settings_store import save_settings
from simple_irc.ui import fastplay_media, linux_media, mac_system, speech
from simple_irc.ui.reminders import MAX_SECONDS, TIME_HELP, how_long, parse_time
from simple_irc.ui.song_links import song_link, with_link

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

WAIT_SECONDS = 15
PLATFORMS = ("win32", "darwin", "linux")  # where players can be asked (Linux since release 9.54)
DEFAULT_WORDS = "is listening to"
WORDS_LONGEST = 100
WATCH_MS = 5000  # how often to look for a new song, with the setting on
SONGS_KEPT = 10  # for /songs
JUMP_SECONDS = 10  # /media forward and rewind with no time given
# /media: the word you type -> what Windows is asked, and how long to wait before
# asking what plays then (the player needs a moment to change song).
MEDIA = {
    "pause": ("TryTogglePlayPauseAsync", 600),
    "play": ("TryTogglePlayPauseAsync", 600),
    "next": ("TrySkipNextAsync", 1500),
    "back": ("TrySkipPreviousAsync", 1500),
}
SLEEP_PAUSE = "TryPauseAsync"  # pause only: a toggle would start a paused player

# Asks Windows for every player's media session, then lists the window titles,
# which say the site (such as YouTube) a browser is playing from. Tabs and line
# breaks in titles become spaces, so each line is one thing.
OUTPUT = r"""
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'Stop'
function Clean($text) {
  if ($null -eq $text) { '' } else { $text -replace '[\x00-\x1f\x7f-\x9f\u2028\u2029]', ' ' } }
"""
HEAD = r"""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
  $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function Wait-Op($op, [Type]$type) {
  $t = $asTask.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(-1) | Out-Null; $t.Result }
[void][{MT}Manager, Windows.Media.Control, ContentType = WindowsRuntime]
$mgr = Wait-Op ([{MT}Manager]::RequestAsync()) ([{MT}Manager])
function Tell($s) {
  $p = Wait-Op ($s.TryGetMediaPropertiesAsync()) ([{MT}MediaProperties])
  $fields = @((Clean $s.SourceAppUserModelId), $s.GetPlaybackInfo().PlaybackStatus,
    (Clean $p.Title), (Clean $p.Artist), (Clean $p.AlbumTitle))
  "S`t" + ($fields -join "`t")
}
"""
SESSIONS = (
    HEAD
    + r"""
$sessions = $mgr.GetSessions()
foreach ($s in $sessions) {
  try { Tell $s } catch { }
}
"""
)
WINDOW_TITLES = r"""
Get-Process | Where-Object { $_.MainWindowTitle } | ForEach-Object { "W`t" + (Clean $_.MainWindowTitle) }
"""
# /nowplaying link (release 9.50): the address shown by a browser window whose title has
# the title of what plays. Windows reads it as a screen reader would. The page itself
# (Document) is not looked in, and only song_links.py decides if an address is used.
ADDRESSES = r"""
try {
  $titles = @(foreach ($s in $sessions) {
    try {
      if ($s.GetPlaybackInfo().PlaybackStatus -eq 'Playing') {
        (Wait-Op ($s.TryGetMediaPropertiesAsync()) ([{MT}MediaProperties])).Title }
    } catch { } }) | Where-Object { $_ }
  if ($titles) {
    Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
    $kind = [System.Windows.Automation.ControlType]
    $value = [System.Windows.Automation.ValuePattern]::Pattern
    $walker = [System.Windows.Automation.TreeWalker]::ControlViewWalker
    $all = [System.Windows.Automation.Condition]::TrueCondition
    $until = [DateTime]::UtcNow.AddSeconds(6)
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    foreach ($window in $root.FindAll('Children', $all)) {
      try {
        $name = $window.Current.Name
        if ($window.Current.ClassName -notmatch '^(Chrome_WidgetWin_|MozillaWindowClass)') { continue }
        if (-not ($titles | Where-Object {
          $name.IndexOf($_, [StringComparison]::OrdinalIgnoreCase) -ge 0 })) { continue }
        $queue = New-Object System.Collections.Queue
        $queue.Enqueue($window)
        $found = $false
        while ($queue.Count -and -not $found -and [DateTime]::UtcNow -lt $until) {
          $part = $walker.GetFirstChild($queue.Dequeue())
          while ($part -and -not $found -and [DateTime]::UtcNow -lt $until) {
            $type = $part.Current.ControlType
            $pattern = $null
            if ($type -eq $kind::Edit -and $part.TryGetCurrentPattern($value, [ref]$pattern)) {
              "L`t" + (Clean $name) + "`t" + (Clean $pattern.Current.Value)
              $found = $true
            } elseif ($type -ne $kind::Document) { $queue.Enqueue($part) }
            $part = $walker.GetNextSibling($part)
          }
        }
      } catch { }
    }
  }
} catch { }
"""
FASTPLAY_WINDOW = r"""
# Find FastPlay's native status bar even when the player is hidden in the tray.
# MSAA exposes the pane text directly as the name of each child ID.
$players = @(Get-Process -Name FastPlay -ErrorAction SilentlyContinue)
if ($players.Count) {
  Add-Type -ReferencedAssemblies Accessibility -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;
using Accessibility;

public static class FastPlayStatus {
    private delegate bool WindowCallback(IntPtr window, IntPtr data);

    [DllImport("user32.dll")]
    private static extern bool EnumWindows(WindowCallback callback, IntPtr data);

    [DllImport("user32.dll")]
    private static extern uint GetWindowThreadProcessId(IntPtr window, out int processId);

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern int GetWindowText(IntPtr window, StringBuilder text, int capacity);

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern IntPtr FindWindowEx(IntPtr parent, IntPtr after, string className, string title);

    [DllImport("oleacc.dll")]
    private static extern int AccessibleObjectFromWindow(IntPtr window, uint objectId, ref Guid iid,
        [MarshalAs(UnmanagedType.Interface)] out IAccessible accessible);

    public static List<Tuple<string, string>> Read(int processId) {
        var result = new List<Tuple<string, string>>();
        EnumWindows((window, data) => {
            int owner;
            GetWindowThreadProcessId(window, out owner);
            if (owner != processId) return true;

            var caption = new StringBuilder(32768);
            GetWindowText(window, caption, caption.Capacity);
            string title = caption.ToString();
            if (!title.StartsWith("FastPlay - ", StringComparison.Ordinal)) return true;

            var bar = FindWindowEx(window, IntPtr.Zero, "msctls_statusbar32", null);
            if (bar == IntPtr.Zero) return true;
            var iid = typeof(IAccessible).GUID;
            IAccessible accessible;
            const uint OBJID_CLIENT = 0xFFFFFFFC;
            if (AccessibleObjectFromWindow(bar, OBJID_CLIENT, ref iid, out accessible) != 0) return true;
            try {
                int count = accessible.accChildCount;
                for (int pane = 1; pane <= count; pane++) {
                    result.Add(Tuple.Create(title, accessible.get_accName(pane)));
                }
            } catch (COMException) {
                // The player may have closed while its panes were being read.
            } finally {
                Marshal.ReleaseComObject(accessible);
            }
            return true;
        }, IntPtr.Zero);
        return result;
    }
}
'@
  foreach ($player in $players) {
    foreach ($pane in [FastPlayStatus]::Read($player.Id)) {
      "FP`t" + (Clean $pane.Item1) + "`t" + (Clean $pane.Item2)
    }
  }
}
"""
# /media: {DO} and {WAIT} are filled in. NONE: no player; F: the player said no.
MEDIA_SCRIPT = (
    HEAD
    + r"""
$s = $mgr.GetCurrentSession()
if ($null -eq $s) { 'NONE'; exit }
$ok = Wait-Op ($s.{DO}()) ([bool])
if (-not $ok) { "F`t" + (Clean $s.SourceAppUserModelId); exit }
Start-Sleep -Milliseconds {WAIT}
Tell $s
"""
)
# /media shuffle and repeat: SH or RP, the player and how it is set now; U if the
# player cannot do it; SX or RX if it did not change as asked. {WANT} is on, off, status, or
# nothing for the other way round. Repeat goes off, all (List), this song (Track), off again.
TOGGLE_SCRIPT = (
    HEAD
    + r"""
$s = $mgr.GetCurrentSession()
if ($null -eq $s) { 'NONE'; exit }
$app = Clean $s.SourceAppUserModelId
$info = $s.GetPlaybackInfo()
if ('{WHAT}' -eq 'shuffle') {
  $now = $info.IsShuffleActive
  if ($null -eq $now) { "U`t" + $app; exit }
  $to = switch ('{WANT}') { 'on' { $true } 'off' { $false } 'status' { $now } default { -not $now } }
  if ($to -ne $now) {
    $ok = Wait-Op ($s.TryChangeShuffleActiveAsync($to)) ([bool])
    if (-not $ok) { "F`t" + $app; exit }
    for ($i = 0; $i -lt 20 -and $now -ne $to; $i++) {
      Start-Sleep -Milliseconds 100
      $now = $s.GetPlaybackInfo().IsShuffleActive
    }
    if ($null -eq $now) { "U`t" + $app; exit }
  }
  $(if ($now -eq $to) { "SH`t" } else { "SX`t" }) + $app + "`t" + $now
} else {
  $now = $info.AutoRepeatMode
  if ($null -eq $now) { "U`t" + $app; exit }
  $next = @{ 'None' = 'List'; 'List' = 'Track'; 'Track' = 'None' }[$now.ToString()]
  $ok = Wait-Op ($s.TryChangeAutoRepeatModeAsync([Enum]::Parse($now.GetType(), $next))) ([bool])
  if (-not $ok) { "F`t" + $app; exit }
  for ($i = 0; $i -lt 20 -and "$now" -ne $next; $i++) {
    Start-Sleep -Milliseconds 100
    $now = $s.GetPlaybackInfo().AutoRepeatMode
  }
  if ($null -eq $now) { "U`t" + $app; exit }
  $(if ("$now" -eq $next) { "RP`t" } else { "RX`t" }) + $app + "`t" + $now
}
"""
)
# /media where, forward and rewind: TL, the player, whether it plays, and the
# seconds through and long; {DELTA} seconds to jump first (0 for none). A player
# that does not say how long it is gives 0. Whole seconds, so no decimal comma.
TIMELINE_SCRIPT = (
    HEAD
    + r"""
$s = $mgr.GetCurrentSession()
if ($null -eq $s) { 'NONE'; exit }
$app = Clean $s.SourceAppUserModelId
function Where-At($s) {
  $tl = $s.GetTimelineProperties()
  $state = $s.GetPlaybackInfo().PlaybackStatus.ToString()
  $at = $tl.Position.TotalSeconds
  if ($state -eq 'Playing') { $at += ([DateTimeOffset]::Now - $tl.LastUpdatedTime).TotalSeconds }
  @($at, ($tl.EndTime.TotalSeconds - $tl.StartTime.TotalSeconds), $state)
}
$w = Where-At $s
$delta = {DELTA}
if ($delta -ne 0) {
  if ($w[1] -le 0) { "U`t" + $app; exit }
  $to = [Math]::Max(0, [Math]::Min($w[1] - 1, $w[0] + $delta))
  $ok = Wait-Op ($s.TryChangePlaybackPositionAsync([long]($to * 10000000))) ([bool])
  if (-not $ok) { "F`t" + $app; exit }
  Start-Sleep -Milliseconds 500
  $w = Where-At $s
}
"TL`t" + $app + "`t" + $w[2] + "`t" + [int]$w[0] + "`t" + [int]$w[1]
"""
)
MT = "Windows.Media.Control.GlobalSystemMediaTransportControlsSession"
SCRIPT = (OUTPUT + SESSIONS + WINDOW_TITLES).replace("{MT}", MT)
SCRIPT_WITH_FASTPLAY = (
    OUTPUT
    + "try {\n"
    + SESSIONS
    + "} catch { $sessionError = $_ }\n"
    + "try { $fastPlay = @(& {\n"
    + FASTPLAY_WINDOW
    + "}) } catch { $fastPlayError = $_ }\n"
    + "if ($sessionError -and -not $fastPlay.Count) { throw $sessionError }\n"
    + "if ($fastPlayError) { Write-Verbose $fastPlayError }\n$fastPlay\n"
    + WINDOW_TITLES
).replace("{MT}", MT)
ADDRESSES = ADDRESSES.replace("{MT}", MT)
MEDIA_SCRIPT = (OUTPUT + MEDIA_SCRIPT).replace("{MT}", MT)
TOGGLE_SCRIPT = (OUTPUT + TOGGLE_SCRIPT).replace("{MT}", MT)
TIMELINE_SCRIPT = (OUTPUT + TIMELINE_SCRIPT).replace("{MT}", MT)
REPEAT_SAID = {
    "None": "Repeat is off",
    "List": "Repeat is on, for all",
    "Track": "Repeat is on, for this song",
}

# Part of the player's name Windows gives -> the name to say. First match wins.
APPS = (
    ("fastplay", "FastPlay"),
    ("spotify", "Spotify"),
    ("applemusic", "Apple Music"),
    ("itunes", "iTunes"),
    ("vlc", "VLC"),  # before Media Player: on Linux it is "VLC media player" (release 9.74)
    ("zunemusic", "Media Player"),
    ("mediaplayer", "Media Player"),
    ("foobar", "foobar2000"),
    ("winamp", "Winamp"),
    ("musicbee", "MusicBee"),
    ("aimp", "AIMP"),
    ("tidal", "Tidal"),
    ("deezer", "Deezer"),
    ("amazonmusic", "Amazon Music"),
    ("safari", "Safari"),
    ("msedge", "Edge"),
    ("chrome", "Chrome"),
    ("chromium", "Chromium"),  # release 9.54, on Linux
    ("firefox", "Firefox"),
    ("opera", "Opera"),
    ("brave", "Brave"),
    ("vivaldi", "Vivaldi"),
)
BROWSERS = {"Safari", "Edge", "Chrome", "Chromium", "Firefox", "Opera", "Brave", "Vivaldi"}
# Sites a browser window's title can name. YouTube Music before YouTube.
SITES = (
    "YouTube Music",
    "YouTube",
    "SoundCloud",
    "Bandcamp",
    "Twitch",
    "Spotify",
    "Deezer",
    "Tidal",
    "Amazon Music",
    "Apple Music",
    "Vimeo",
)


@dataclass
class Playing:
    """One player's song or video."""

    app: str
    status: str
    title: str
    artist: str = ""
    album: str = ""
    site: str = ""
    link: str = ""  # its page, if known: already cleaned by song_links.py (release 9.50)

    @property
    def song(self) -> str:
        """The title and artist, when available."""
        return f"{self.title} by {self.artist}" if self.artist else self.title

    @property
    def source(self) -> str:
        """Where it plays: the site in a browser, else the player; "" for a browser alone."""
        if self.site:
            return self.site
        return "" if self.app in BROWSERS else self.app


def app_name(app_id: str) -> str:
    """A player's name to say, from the name Windows gives it, such as Spotify.exe."""
    if app_id.lower().endswith(" media player") and "vlc" not in app_id.lower():
        return app_id  # Linux: another player with a name of its own (release 9.74)
    low = app_id.lower().replace(" ", "")
    for part, name in APPS:
        if part in low:
            return name
    name = app_id.rpartition("\\")[2].partition("!")[0]
    name = name.removesuffix(".exe").removesuffix(".EXE")
    return name.rpartition(".")[2] if "_" in name else name


def parse(output: str) -> list[Playing]:
    """The players in what the script printed, with the site for those in a browser."""
    found: list[Playing] = []
    fastplay: list[Playing] = []
    windows: list[str] = []
    addresses: list[tuple[str, str]] = []
    for line in output.splitlines():
        parts = line.split("\t")
        if parts[0] == "S" and len(parts) >= 6 and parts[3].strip():
            app, status, title, artist, album = (part.strip() for part in parts[1:6])
            site = parts[6].strip() if len(parts) > 6 else ""
            link = song_link(parts[7], title)[1] if len(parts) > 7 else ""
            found.append(Playing(app_name(app), status, title, artist, album, site, link))
        elif parts[0] == "FP" and len(parts) == 3:
            if item := fastplay_media.playback(parts[1], parts[2]):
                title, status = item
                playing = Playing("FastPlay", status, title)
                if playing not in fastplay:
                    fastplay.append(playing)
        elif parts[0] == "W" and len(parts) >= 2:
            windows.append(parts[1])
        elif parts[0] == "L" and len(parts) == 3:
            addresses.append((parts[1], parts[2]))
    if not any(entry.app == "FastPlay" and entry.status in {"Playing", "Paused"} for entry in found):
        found.extend(fastplay)
    for playing in found:
        if not playing.site and playing.app in BROWSERS:
            playing.site = site_for(playing.title, windows)
        if not playing.link and playing.app in BROWSERS:
            for window, address in addresses:
                site, link = song_link(address, playing.title)
                if link and playing.title.lower() in window.lower() and playing.site in ("", site):
                    playing.site, playing.link = site, link
                    break
    return found


def site_for(title: str, windows: list[str]) -> str:
    """The site a browser plays title from, from a window title that has it; "" if not known."""
    low = title.lower()
    for window in windows:
        if low in window.lower():
            for site in SITES:
                if site.lower() in window.lower():
                    return site
    return ""


def choose(found: list[Playing]) -> Playing | None:
    """The one playing, else one paused; None if no player has anything."""
    for wanted in ("Playing", "Paused"):
        for playing in found:
            if playing.status == wanted:
                return playing
    return found[0] if found else None


POWERSHELL = windows_tool("WindowsPowerShell", "v1.0", "powershell.exe")


def ask_windows(script: str = SCRIPT) -> str:
    """Run a script and return what it printed. Raises OSError or subprocess errors."""
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    try:
        done = subprocess.run(
            [POWERSHELL, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
            capture_output=True,
            timeout=WAIT_SECONDS,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            check=False,
        )
    except subprocess.TimeoutExpired:  # its own words hold the whole script (release 9.68.5)
        raise OSError(f"Windows did not answer within {WAIT_SECONDS} seconds") from None
    if done.returncode != 0:
        raise OSError(error_text(done.stderr.decode("utf-8", "replace")))
    return done.stdout.decode("utf-8", "replace")


def error_text(stderr: str) -> str:
    """The plain error from what PowerShell wrote: it wraps errors in XML when asked this way."""
    if "<Objs" in stderr:
        parts = re.findall(r'<S S="Error">(.*?)</S>', stderr, re.DOTALL)
        stderr = "".join(parts).replace("_x000D__x000A_", "\n")
        stderr = html.unescape(stderr)
    for line in stderr.splitlines():
        line = line.strip()
        if line and not line.startswith(("At line", "+", "#<")):
            return line
    return "PowerShell could not answer"


def ask_mac(action: str, delta: int) -> tuple[str, str]:
    path = Path(__file__).with_name("mac_media.js")
    fastplay = ""
    problem = ""
    if action == "query":
        from simple_irc.ui import mac_fastplay

        try:
            if found := mac_fastplay.current():
                title, state = found
                title = re.sub(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]", " ", title)
                fastplay = f"S\tFastPlay\t{state}\t{title}\t\t"
                if state == "Playing":
                    return fastplay, ""
        except OSError as error:
            problem = str(error)
    try:
        output = mac_system.command("/usr/bin/osascript", "-l", "JavaScript", str(path), action, str(delta))
    except OSError as error:
        if fastplay:
            return fastplay, ""
        return "", " ".join(filter(None, (problem, str(error))))
    if fastplay:
        output = "\n".join(filter(None, (output, fastplay)))
    return output, "" if parse(output) or action != "query" else problem


def in_background(
    script: str, then: Callable[[str, str], None], *, mac_action: str = "query", delta: int = 0
) -> None:
    """Run script in the background, then call then(output, problem) on the window's thread."""

    def work() -> None:
        try:
            if sys.platform == "darwin":
                output, problem = ask_mac(mac_action, delta)
            elif sys.platform == "linux":
                output, problem = linux_media.answer(mac_action, delta), ""
            else:
                output, problem = ask_windows(script), ""
        except (OSError, subprocess.SubprocessError) as error:
            output, problem = "", str(error) or "no answer"
        if wx.GetApp() is not None:  # not when the program has closed meanwhile
            wx.CallAfter(then, output, problem)

    threading.Thread(target=work, daemon=True).start()


def find_playing(
    then: Callable[[Playing | None, str], None], *, fastplay_window: bool = False, link: bool = False
) -> None:
    """Find playback in the background and return the result on the window thread.

    link: also look in the browser for the address of what plays (release 9.50)."""
    script = SCRIPT_WITH_FASTPLAY if sys.platform == "win32" and fastplay_window else SCRIPT
    if link:
        script += ADDRESSES
    in_background(script, lambda output, problem: then(choose(parse(output)), problem))


def heard(playing: Playing) -> str:
    """What you hear for /nowplaying me."""
    where = f"on {playing.site} in {playing.app}" if playing.site else f"in {playing.app}"
    state = "Paused" if playing.status == "Paused" else "Playing"
    album = f", from {playing.album}" if playing.album and playing.album != playing.title else ""
    return f"{state} {where}: {playing.song}{album}."


def clean_words(text: str) -> str:
    """Your own words for /nowplaying: one line, not too long; "" for the usual ones."""
    return " ".join(text.split())[:WORDS_LONGEST]


def shared(playing: Playing, words: str = "") -> str:
    """The action sent for /nowplaying, in your own words if you chose some (release 4.0)."""
    where = f" on {playing.source}" if playing.source else ""
    song = playing.song + where
    words = clean_words(words) or DEFAULT_WORDS
    return words.replace("{song}", song) if "{song}" in words else f"{words} {song}"


def set_words(frame: MainFrame, text: str) -> None:
    """/nowplaying words [text, or off] (release 4.0)."""
    say = frame.review.speak_now
    current = clean_words(frame.settings.now_playing_words)
    if not text:
        if current:
            say(f"/nowplaying says: {current}. /nowplaying words off goes back to {DEFAULT_WORDS}.")
        else:
            say(
                f"/nowplaying says: {DEFAULT_WORDS}. /nowplaying words and your own words changes it; "
                "put {song} where the song goes, if not at the end."
            )
        return
    words = "" if text.lower() == "off" else clean_words(text)
    frame.settings = replace(frame.settings, now_playing_words=words)
    told = f"/nowplaying will say: {words or DEFAULT_WORDS}."
    say(told if save_settings(frame.settings) else told + " This could not be saved.")


def now_playing(frame: MainFrame, argument: str) -> None:
    """/nowplaying [me, link, or words ...]."""
    say = frame.review.speak_now
    first, _, rest = argument.strip().partition(" ")
    if first.lower() == "words":
        set_words(frame, rest.strip())
        return
    just_me = first.lower() == "me" and not rest
    with_address = first.lower() == "link" and not rest
    if argument.strip() and not just_me and not with_address:
        say(
            "Usage: /nowplaying says what is playing in this channel; /nowplaying link adds a link; "
            "/nowplaying me just tells you; /nowplaying words changes what it says."
        )
        return
    if sys.platform not in PLATFORMS:
        say("Now playing is unavailable on this platform.")
        return
    conn = frame.servers.active
    channel = conn.channel if conn else None
    if not just_me and (conn is None or not conn.connected or not channel):
        say("You are not in a channel. /nowplaying me tells just you what is playing.")
        return

    def then(playing: Playing | None, problem: str) -> None:
        remember(frame, playing)
        if problem:
            say(f"Could not find out what is playing: {problem}")
        elif playing is None:
            say("Nothing is playing.")
        elif just_me:
            say(heard(playing))
        elif playing.status != "Playing":
            say(f"Nothing is playing, so nothing was sent. {heard(playing)}")
        elif conn is not None and channel and conn.connected:
            text = shared(playing, frame.settings.now_playing_words)
            if with_address:
                room = conn.room_for(channel, action=True)
                text = with_link(text, playing.title, playing.artist, playing.link, room)
            conn.send_chat(channel, text, action=True)
            own = "* " + conn.nick + " " + text
            conn.show_own(conn.channel_label(channel, own), channel, own)

    find_playing(then, fastplay_window=frame.settings.fastplay_window, link=with_address)


def media_answer(output: str) -> str:
    """What you hear after /media, from what its script printed."""
    lines = output.strip().splitlines()
    if not lines or lines[0].strip() == "NONE":
        if sys.platform == "darwin":
            return "No player is open, or Music and Spotify are unavailable to control."
        if sys.platform == "linux":
            return "No player is open, or none that lets the desktop control it (MPRIS)."
        return "No player is open, or none that Windows can control."
    if lines[0].startswith("F\t"):
        return f"{app_name(lines[0][2:].strip())} did not do that."
    found = parse(output)
    return heard(found[0]) if found else "Done."


def toggle_answer(output: str) -> str:
    """What you hear after /media shuffle or repeat (release 4.4)."""
    parts = output.strip().split("\t")
    if parts[0] in ("SH", "SX", "RP", "RX") and len(parts) >= 3:
        app = app_name(parts[1])
        if parts[0] == "SX":
            return f"Shuffle did not change: it is still {'on' if parts[2] == 'True' else 'off'} in {app}."
        if parts[0] == "SH":
            return f"Shuffle is {'on' if parts[2] == 'True' else 'off'} in {app}."
        if parts[0] == "RX":  # release 9.47.1
            now = REPEAT_SAID.get(parts[2], "")
            return f"Repeat did not change as asked{': ' + now[0].lower() + now[1:] if now else ''} in {app}."
        return f"{REPEAT_SAID.get(parts[2], 'Repeat changed')} in {app}."
    if parts[0] == "U" and len(parts) >= 2:
        return f"{app_name(parts[1])} cannot do that, or not from here."
    return media_answer(output)


def clock_time(seconds: int) -> str:
    """ "1:05", "12:30" or "1:02:03", as a player shows it."""
    hours, rest = divmod(max(0, seconds), 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def timeline_answer(output: str) -> str:
    """What you hear after /media where, forward or rewind (releases 4.6 and 4.7)."""
    parts = output.strip().split("\t")
    if parts[0] == "TL" and len(parts) >= 5:
        app, state = app_name(parts[1]), parts[2]
        try:
            at, long = int(parts[3]), int(parts[4])
        except ValueError:
            return f"{app} did not say how far through it is."
        how = "playing" if state == "Playing" else "paused" if state == "Paused" else "stopped"
        if long <= 0:
            return f"{clock_time(at)} in, {how} in {app}, which does not say how long it is."
        return f"{clock_time(min(at, long))} of {clock_time(long)}, {how} in {app}."
    if parts[0] == "U" and len(parts) >= 2:
        return f"{app_name(parts[1])} cannot jump, or does not say how long it is."
    return media_answer(output)


def jump_seconds(word: str) -> int | None:
    """Seconds to jump from "30s", "1m30s" or "30" (seconds); JUMP_SECONDS for nothing."""
    if not word:
        return JUMP_SECONDS
    if word.isdecimal():
        seconds = int(word)
        return seconds if 0 < seconds <= MAX_SECONDS else None
    return parse_time(word)


def media(frame: MainFrame, argument: str) -> None:
    """/media pause, next, back, shuffle, repeat, where, forward or rewind (releases 4.2 to 4.7)."""
    say = frame.review.speak_now
    word, _, rest = argument.strip().lower().partition(" ")
    rest = rest.strip()
    if word == "sleep":
        sleep_timer(frame, rest)
        return
    shuffle_to = rest if word == "shuffle" and rest in ("on", "off", "status") else ""
    if shuffle_to:
        rest = ""
    wanted = MEDIA.get(word) if not rest else None
    timeline = word in ("where", "forward", "rewind")
    if wanted is None and not timeline and (word not in ("shuffle", "repeat") or rest):
        say(
            "Usage: /media pause plays or pauses, /media next skips, /media back goes back, "
            "/media shuffle and /media repeat change those, /media shuffle on, off or status sets shuffle "
            "or says how it is set, /media where says how far through, "
            "/media forward 30s or /media rewind 30s jumps, and /media sleep 30m pauses after 30 minutes."
        )
        return
    if timeline:
        seconds = 0 if word == "where" else jump_seconds(rest)
        if seconds is None or (word == "where" and rest):
            say(
                "Usage: /media forward or /media rewind and how far, such as 30s or 1m; "
                "10 seconds if not said."
            )
            return
    else:
        seconds = 0
    if sys.platform not in PLATFORMS:
        say("/media is unavailable on this platform.")
        return
    delta = -seconds if word == "rewind" else seconds
    if timeline:
        script = TIMELINE_SCRIPT.replace("{DELTA}", str(delta))
        answer = timeline_answer
    elif wanted is None:
        script = TOGGLE_SCRIPT.replace("{WHAT}", word).replace("{WANT}", shuffle_to)
        answer = toggle_answer
    else:
        method, wait = wanted
        script = MEDIA_SCRIPT.replace("{DO}", method).replace("{WAIT}", str(wait))
        answer = media_answer

    def then(output: str, problem: str) -> None:
        if problem:
            say(f"Could not control the player: {problem}")
            return
        found = parse(output)
        remember(frame, found[0] if found else None)
        said = answer(output)
        if word in ("shuffle", "repeat"):
            frame.add_message(said)  # in the message list too (releases 9.46.1 and 9.47.1)
        say(said)

    if sys.platform != "win32":
        in_background(script, then, mac_action=f"{word} {shuffle_to}".strip(), delta=delta)
    else:
        in_background(script, then)


class SongWatch:
    """Says a new song when one starts, with the setting on (release 4.1). Never sends anything."""

    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame
        self.timer = wx.Timer(frame)
        frame.Bind(wx.EVT_TIMER, self.look, self.timer)
        self.last: tuple[str, str, str] | None = None
        self.songs: deque[tuple[float, str]] = deque(maxlen=SONGS_KEPT)  # (when, song), for /songs
        self.sleep: wx.CallLater | None = None  # /media sleep (release 4.10)
        self.sleep_until = 0.0
        self.started = False  # the first look only learns what is playing, saying nothing
        self.busy = False
        self.stopped = False
        self.apply_setting()

    def apply_setting(self) -> None:
        """Start or stop looking, to follow the setting."""
        wanted = not self.stopped and self.frame.settings.song_changes and sys.platform in PLATFORMS
        if wanted and not self.timer.IsRunning():
            self.started = False
            self.timer.Start(WATCH_MS)
            self.look()
        elif not wanted and self.timer.IsRunning():
            self.timer.Stop()

    def look(self, event: wx.TimerEvent | None = None) -> None:
        if not self.stopped and not self.busy:
            self.busy = True
            find_playing(self.got, fastplay_window=self.frame.settings.fastplay_window)

    def stop(self) -> None:
        """Cancel media timers before wx destroys their window."""
        self.stopped = True
        self.timer.Stop()
        if self.sleep is not None:
            self.sleep.Stop()
            self.sleep = None

    def got(self, playing: Playing | None, problem: str) -> None:
        """What plays now: said if it is new and playing."""
        self.busy = False
        if self.stopped or problem or not self.frame:  # not into a window closed meanwhile
            return
        first, self.started = not self.started, True
        remember(self.frame, playing)
        if playing is None or playing.status != "Playing":
            return  # paused or stopped: the same song going on again is not new
        key = (playing.app, playing.title, playing.artist)
        if key != self.last and not first and self.frame.settings.song_changes:
            where = f", on {playing.source}" if playing.source else ""
            said = f"Now playing: {playing.song}{where}."
            speech.say(self.frame.spoken(said), interrupt=False, braille=self.frame.settings.braille)
        self.last = key


def remember(frame: MainFrame, playing: Playing | None) -> None:
    """Keep a song that is playing for /songs, unless it is the one kept last (release 4.3)."""
    if playing is None or playing.status != "Playing":
        return
    where = f", on {playing.source}" if playing.source else ""
    text = playing.song + where
    songs = frame.song_watch.songs
    if not songs or songs[-1][1] != text:
        songs.append((time.time(), text))


def songs(frame: MainFrame) -> None:
    """/songs (release 4.3)."""
    say = frame.review.speak_now
    kept = list(frame.song_watch.songs)
    if not kept:
        say(
            "No songs yet. Songs are kept when /nowplaying, /media or "
            '"Tell me when the song playing changes" hears them.'
        )
        return
    now = time.time()
    listed = "; ".join(f"{song}, {how_long(max(1, now - when))} ago" for when, song in reversed(kept))
    count = len(kept)
    say(f"{count} song{'' if count == 1 else 's'}, newest first: {listed}.", as_written=True)


def sleep_timer(frame: MainFrame, word: str) -> None:
    """/media sleep [how long, or off] (release 4.10)."""
    say = frame.review.speak_now
    watch = frame.song_watch
    running = watch.sleep is not None and watch.sleep.IsRunning()
    if not word:
        if running:
            say(f"The sleep timer pauses your player in {how_long(watch.sleep_until - time.time())}.")
        else:
            say("No sleep timer. /media sleep 30m pauses your player after 30 minutes.")
        return
    if word == "off":
        if running and watch.sleep is not None:
            watch.sleep.Stop()
            say("Sleep timer stopped. Your player keeps playing.")
        else:
            say("No sleep timer was set.")
        watch.sleep = None
        return
    seconds = parse_time(word)
    if seconds is None:
        say("Usage: /media sleep and how long, such as 30m or 1h; /media sleep off stops it. " + TIME_HELP)
        return
    if sys.platform not in PLATFORMS:
        say("/media is unavailable on this platform.")
        return
    if running and watch.sleep is not None:
        watch.sleep.Stop()
    watch.sleep_until = time.time() + seconds
    watch.sleep = wx.CallLater(int(seconds * 1000), fall_asleep, frame)
    say(f"Your player will pause in {how_long(seconds)}.")


def fall_asleep(frame: MainFrame) -> None:
    """The sleep timer is up: pause the player (pause only, never play)."""
    frame.song_watch.sleep = None
    script = MEDIA_SCRIPT.replace("{DO}", SLEEP_PAUSE).replace("{WAIT}", "300")

    def then(output: str, problem: str) -> None:
        if problem:
            told = f"The sleep timer could not pause your player: {problem}"
        elif output.strip() in ("", "NONE"):
            told = "The sleep timer is up, but no player is open."
        elif output.startswith("F\t"):
            app = app_name(output[2:].strip())
            told = f"The sleep timer is up, but {app} did not pause: it may be paused already."
        else:
            found = parse(output)
            app = found[0].app if found else "your player"
            told = f"The sleep timer is up: {app} is paused."
        frame.add_message(told, speak=True)

    if sys.platform != "win32":
        in_background(script, then, mac_action="sleep")
    else:
        in_background(script, then)
