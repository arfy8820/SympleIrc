# NOW PLAYING

/nowplaying, or /np, says in the channel you are in what you are playing,
as an action, such as "* Apple is listening to Song by Artist on YouTube".
On Windows it works with players that publish a system media session,
including Spotify, VLC and browsers. On macOS it reads Music, Spotify and
playing VLC tracks through Automation. Both versions can read FastPlay's
track title and playback status from its main window. Keep that window
available and turn on FastPlay's "Show track name in window title" option.
On Linux (9.54) it works with players that tell the desktop what they play
(MPRIS), which most do: Firefox, Chrome, Chromium, Spotify, VLC, Rhythmbox,
Elisa and others. /media controls the same player, and the media keys below
work there too. Nothing has to be installed.

On Windows, enable "Read the FastPlay window for playback reporting" on
Simple IRC's Notifications tab. This is off until you turn it on. It applies
both to /nowplaying and to song change announcements. On macOS, allow
Simple IRC in System Settings, Privacy & Security, Accessibility. For a
source run, macOS may list Terminal or Python there.

On macOS, Simple IRC can also check open media tabs in Safari, Chrome, Edge,
Brave, Vivaldi and Opera. It checks YouTube, YouTube Music, Deezer, Amazon
Music, Spotify, Apple Music, Tidal, SoundCloud, Bandcamp, Twitch, and Vimeo.
Allow the browser under macOS Automation when asked. In Safari, enable
"Allow JavaScript from Apple Events" in the developer settings. In
Chrome and compatible browsers, look under View, Developer for the same
option. Simple IRC checks a tab's playback state and media metadata. A site
that hides its player or provides no usable title may have nothing to report.

Only playing media is shared. FastPlay, VLC on macOS, and the Mac browser
integration provide playback reporting. On macOS, /media commands control
Music and Spotify.

Alt+Shift+N, or /nowplaying me, just tells you what is playing, and where,
and sends nothing. Nothing about what you play ever leaves your computer
unless you type /nowplaying or press Alt+comma.

Alt+comma, or /nowplaying link, does the same as /nowplaying and adds a link,
so others can open what you are playing. /np link is the short way. The link is
to the song or video itself for YouTube, YouTube Music, SoundCloud, Bandcamp,
Twitch and Vimeo in a browser, and on a Mac for the Spotify app too. On Windows
the song's tab must be the one showing in its browser window; the window can be
minimised or behind others.

When the link cannot be found, as with the Spotify app on Windows, you send a
YouTube search for the song instead, and the message says it is a search. Only
the part of an address that names the song is sent, never your playlist or any
other page you have open. An unlisted video's link is sent like any other.

/nowplaying words and your own words changes what it says instead of "is
listening to", such as /nowplaying words is jamming to. Put {song} where
the song goes if it is not at the end: /nowplaying words plays {song} loud.
/nowplaying words on its own says the words; /nowplaying words off goes back.

With "Tell me when the song playing changes" ticked on the Notifications
tab of settings (Alt+P there, off at first), the program looks every 5
seconds and tells you when a new song or video starts: "Now playing: Song
by Artist, on Spotify." It only tells you, and sends nothing. The same song
going on again after a pause is not said.

Control your player without leaving the chat. On macOS, these commands
control Music or Spotify when either is running:

    Alt+Shift+K             play or pause (/media pause)
    Alt+Shift+Page Down     the next song (/media next)
    Alt+Shift+Page Up       the song before (/media back)
After each you hear what is playing now.

/media shuffle turns shuffle on or off, and /media repeat goes from repeat
off, to repeat all, to repeat this song, and back to off. You hear how it is
set now, read back from the player, and it is in the message list too. Not every player lets other programs change these: YouTube in a
browser does not, and some music players may not. When one does not, you
hear so.

/media shuffle on and /media shuffle off set shuffle however it was before, and
/media shuffle status only says how it is set. What you hear about shuffle is
read back from the player, and is in the message list too. Only you see it.

/songs says the last 10 songs heard since the program started, newest
first, each with how long ago, so you can find one after it has finished.
A song is kept when /nowplaying, /media, or "Tell me when the song playing
changes" hears it.

/media where says how far through the song or video you are: "1:23 of
3:45, playing in Spotify." /media forward 30s jumps ahead 30 seconds, and
/media rewind 30s jumps back; on their own they jump 10 seconds, and 1m is
a minute. After a jump you hear where you are now. A player that does not
say how long a song is cannot jump, and you hear so. Alt+Shift+I says where
you are, the same as /media where.

/media sleep 30m pauses your player after 30 minutes, for falling asleep to
music; 1h is an hour. /media sleep on its own says how long is left, and
/media sleep off stops it. When the time is up it only pauses: a player
already paused stays paused.

Up and Down in the typing box bring back what you typed before. On the Keys
tab of Settings, "Up and Down in the typing box bring back only what I typed
in the channel I am in" (Alt+T) keeps a list for each channel instead.
"Remember what I typed after the program closes, for Up and Down" (Keys
tab, Alt+0), off at first, keeps the last 100 lines for next time.
Commands that can carry a password or a private message, such as /msg,
/tell, /reply, /nickserv, /identify, /join, /mode and /quote, are never
kept, nor is any line with the word password in it, nor anything typed in a
private conversation, a direct chat, or a conversation with NickServ or
another service (9.68.6), however it was sent or cleared. Untick it and the kept lines are forgotten
when you close the program.

That is all you need to start. Part two explains each of these in more
detail, and everything else the program can do.
