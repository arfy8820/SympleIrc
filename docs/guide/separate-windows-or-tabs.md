# SEPARATE WINDOWS OR TABS

Normally there is one message list for everything. In settings, on the Window
tab, "Separate windows or tabs" (Alt+B) gives each server, channel and conversation its
own window or tab instead.

    Alt+N                   the list of windows, with how many new messages each has
    Control+Tab             the next window (Control+Shift+Tab the one before)
    Alt+1 to 9              straight to a window
    Control+F4              close the window you are in (/closewindow); a channel is
                            left first, and a private conversation is ended
Since 9.26 "Separate windows or tabs" is a choice box: no, yes, or yes as tabs. As
tabs, the same windows are a row of tabs, which NVDA reads as tabs, such as
"Local, #test, tab, 3 of 4". Alt+N goes to them, Left and Right choose a
window, and Enter goes to the typing box. On Linux, Alt+N and Alt+T directly
focus the visible tabs and typing box, so both keys work when you use tabs.

All messages is the first window: every message from everywhere, the one list
the program has always had. "With separate windows or tabs, leave out All messages"
(Window tab, Alt+A, release 9.27), off at first, takes it out of the Windows
list, the tabs, Control+Tab and Alt+1 to 9, so Alt+1 is your first real
window. Until you are connected, All messages is still what you see.

Moving to a window says its name and how many lines it has, such as "Local,
#blue, 12 lines". "Moving to a window says its name without how many lines it
has" (Window tab, Alt+7), off at first, says only "Local, #blue".

"The title bar also says your channel and server" (Window tab, Alt+6), off at
first, makes the title bar say where you are typing as well as the program and
its version, such as "Simple IRC Client version 9.13, #python, Libera", or
"bob, private" for a private conversation. NVDA reads it with NVDA+T, and when
you Alt+Tab to the program.
