# SCRIPTS

Simple IRC Client can run small mIRC-style scripts (.mrc files) from the
scripts folder (/scriptsfolder opens it). They are off until you switch them on
in settings (since 9.35; if you used them before, your choice is kept). A script must ask you before sending anything straight to the
server. See example.txt in the scripts folder. /load only loads scripts from
the scripts folder, never from another folder or a network path. A script's
conditions can ask isop, ishop, isvoice and ison, as in if ($nick isop $chan), and join
parts with && or || (9.68.1); one this program does not know is an error, never taken as
true. A script's error is cleaned and cut short, and each script's errors are spoken at most
once every 10 seconds. A script can ask people things
with ctcp nick request, and hear the answers with on *:CTCPREPLY.
$rand(1,6) gives a number from 1 to 6, $rand(a,z) a letter, and $rand(6) a number
from 0 to 5. Spaces after the commas do not matter (9.74).
