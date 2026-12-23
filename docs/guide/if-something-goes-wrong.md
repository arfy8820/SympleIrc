# IF SOMETHING GOES WRONG

- No speech: check that NVDA or VoiceOver is running and check the Speech
  tab. The first message reports whether speech is ready. Use the Messages
  list to read chat.
- Cannot connect: the message list says why. /reconnect tries again.
- Your data folder contains settings.json, connection.log, sounds, scripts
  and chat logs. It is `%APPDATA%\SimpleIRC` on Windows and
  `~/Library/Application Support/SimpleIRC` on macOS.
- If the settings file is ever damaged, the program says so, starts with the
  defaults, and keeps a copy as settings.broken.json. If another program is
  holding the file so it cannot be read, it is not written over.
