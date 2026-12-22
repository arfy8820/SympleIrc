# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""A friend on the test IRC server: joins #test, says a few lines once Tester is
there, and records every message it receives in bot.log, in the results folder."""

import os
import socket
import time

log = open(os.path.join(os.environ.get("OUT", "/out"), "bot.log"), "a", buffering=1)  # noqa: SIM115 (open for the whole run)
sock = socket.create_connection(("127.0.0.1", 6667))
file = sock.makefile("r", encoding="utf-8", errors="replace")


def send(line: str) -> None:
    sock.sendall((line + "\r\n").encode())


send("NICK Friend")
send("USER friend 0 * :A friendly bot")
said = False
for raw in file:
    line = raw.rstrip("\r\n")
    words = line.split(" ")
    if words[0] == "PING":
        send("PONG " + words[1])
    elif len(words) > 1 and words[1] == "001":
        send("JOIN #test")
        log.write("bot: joined #test\n")
    elif len(words) > 2 and words[1] == "JOIN" and line.startswith(":Tester!") and not said:
        said = True
        log.write("bot: Tester joined\n")
        time.sleep(4)
        for text in ("Hello Tester, this is Friend.", "Can Orca hear this second message?"):
            send(f"PRIVMSG #test :{text}")
            log.write(f"bot said: {text}\n")
            time.sleep(3)
    elif len(words) > 2 and words[1] == "PRIVMSG":
        log.write("bot received: " + line + "\n")
