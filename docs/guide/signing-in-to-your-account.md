# SIGNING IN TO YOUR ACCOUNT

On networks such as Libera.Chat you can register your nickname, so nobody else
can use it. Type /register while connected (or File, Register your nickname):
a window explains it, then asks for your email address and a password, typed
twice. They are sent to NickServ for you, and the password is saved with the
server. If one is saved there already, you are asked before it is replaced
(9.68.3); No keeps it, and still sends the registering. NickServ's answer comes next; usually it sends a code to your email,
and says what to type.

Some servers can register you themselves, without NickServ. Tick "Register
nicknames the server's own way" on the Window tab (Alt+G there), and /register
uses that where the server offers it, and NickServ everywhere else. The
server's answer is said in plain words. If it sends you a code, type /verify
and the code to finish.

If you registered some other way, edit the server in
settings and fill in the password (and the login name, if it is not your
nickname). It signs in as it
connects. Windows Data Protection or the macOS Keychain protects the saved
password. It is never shown, spoken or written to a log. Signing in with a certificate instead is
also possible: see /fingerprint.

Signing in with no password saved at all: connect to the server, signed in
with your password as usual, and type /makecertificate. It makes a certificate
for you, saves it in the certificates folder of your settings folder, and sets
the server to use it from the next time it connects. Then type /reconnect, and
once you are signed in, /msg NickServ CERT ADD. From then on the certificate
signs you in, and you can take the password out of the server's settings.
Nothing needs installing. If the server already has a certificate,
/makecertificate says so; /makecertificate new makes a new one in its place.
The certificate file must be on this computer, not another one on the network.
Keep the certificate file to yourself, as you would a password. Bots such as
IdleRPG's do not know about certificates, so they still need their own login.

"Sign in without sending my password" (Alt+H in the server's window), off at
first, uses SCRAM where the server offers it: the program proves it knows your
password, and the server proves it knows it too, but the password itself is
never sent, not even to the server. It says "Signed in as ..., without sending
your password".

If the server does not offer SCRAM, or it does not work for your account, a
window asks before your password is sent (9.71):

- Send my password signs you in the usual way, over the secure connection. You
  are not asked again for that server until you close the program.
- Do not send it connects you without signing in. Enter and Escape do this too,
  so nothing is sent by accident if the window comes up while you are typing.
  If the connection drops and comes back, it is not sent then either. To be
  asked again, type /reconnect.

The server only waits about 20 seconds. With no answer by then, you are
connected without being signed in, and nothing is sent. The window stays open,
and Send my password then connects again to sign you in. If a server never
offers SCRAM and you are happy to send it your password, untick the box in
that server's settings, and it stops asking.

With "If someone has your nickname, ask NickServ to give it back" (Alt+R)
ticked too, a window like that one asks before NickServ is sent your password.
Do not send it leaves you signed in, with the nickname you were given. If you
already chose to send that server your password, NickServ is sent it without
asking again.

If the server cannot prove it knows your password,
the program stops signing in and sends nothing.
