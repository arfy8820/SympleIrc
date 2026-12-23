# NOTIFICATIONS, THE SYSTEM TRAY AND THE DOCK

On the Notifications tab of settings, each off until you switch it on:

    Windows notification    while another program is in front, a mention or
                            private message shows a notification NVDA reads.
                            It says who and where, not what was said, unless
                            you tick "Show the message in notifications".
                            Choosing it brings this program forward, there.
                            At most one every 5 seconds; more become one.
    Not in front (Alt+N)    choosing a notification goes to its conversation
                            but leaves the program behind, so what you type
                            keeps going to the program you were using.
    Flash the taskbar       the program's taskbar button flashes for the same
    System tray             closing the window keeps the program running, and
                            still talking. On Windows, Windows+B goes to the tray: Enter on
                            its icon brings the window back, and its menu
                            (Applications key) has Show and Quit. /quit, or
                            Exit on the File menu, really closes.
    Song changes            tells you when a new song or video starts playing
                            in Spotify, YouTube and others (see NOW PLAYING).
    The time every hour     says the time on the hour, not in quiet hours.
    Cursor to typing box    (Alt+Y) the cursor goes to the typing box when you
                            come back to the program with Alt+Tab or the
                            taskbar, and when you switch windows by key, such
                            as Control+Tab or Alt+1. Not while you arrow
                            through the Windows list or tabs, where Enter
                            already takes you to the typing box.

On macOS, the same settings offer desktop notifications and Dock attention.
If you turn on "Keep running in the Dock", click the Dock icon to show the
window again. Command+Q or /quit closes the app.

A sound pack is a folder of WAV files inside the sounds folder (/soundsfolder
opens it), named message.wav, mention.wav, private.wav, join.wav, leave.wav,
connect.wav, disconnect.wav and notify.wav, and since 1.11 sent.wav (your own
message), notice.wav, invite.wav, kicked.wav (you are kicked) and dcc.wav (a
file or direct chat offered to you), and since 3.9 reply.wav (someone replies
to your message) and reaction.wav (someone reacts to it). A pack needs only
the files you want to change. The newer ones play what played before (a
notice the message sound, your own message nothing, a reply to you the
message sound, a reaction nothing) until a pack has them or you choose one,
on the Sounds tab or with /sound reply standard. Since version 3.75 there is also
action.wav, for someone doing an action with /me, such as "* bob waves". It
too plays only once you choose it: on the Sounds tab, or /sound me standard;
until then an action plays the message sound, as before. Since version 5.0
there is typing.wav, the click for someone starting to type. A pack
can also be a zip file put in the sounds folder; it is unpacked for you.

A sound you chose on its own, such as Standard for people leaving (one press
of F8 does that), keeps playing whatever pack you change to. /sound leave pack
makes it follow the pack again. "Tell me which sounds keep their own choice
when I change the sound pack" (Sounds tab, Alt+T), off at first, names them
each time you change pack, with F6, /soundpack or settings.

    Alt+Shift+O             sounds off for 30 minutes, or back on (/soundsoff;
                            /soundsoff 10m for 10 minutes); they come back
                            by themselves
    Control+Shift+8         sounds as words in the status bar, on or off
                            (/soundwords)
    F6                      the next sound pack
    F7                      the next sound for people joining (including off)
    F8                      the next sound for people leaving (including off)
    Control+F7, Control+F8  the pack quieter or louder (/soundvolume down, up)
    Control+F6              the sounds in the channel you are in: every sound,
                            quieter, only mentions, or none (/channelsound)
