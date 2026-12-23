# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Signing in to a server (SASL).

Some servers and channels only let you in once you have signed in to your
account. This happens while connecting, before you join any channel, so the
channels you join already know who you are. It is only used for a server that
has a password or a certificate saved. Asking the server what it can do is
done by capabilities.py, which hands the list over here.

Two ways of signing in: with your certificate (EXTERNAL), which sends no
password at all, and with your login name and password (PLAIN). With a
certificate, that is tried first; if the server does not accept it and you
also have a password, the password is tried next.

Release 3.2 adds a third, SCRAM (scram.py), for a server with "Sign in without
sending my password" ticked: the password is proved, never sent. It comes
after the certificate and before PLAIN. If the server does not offer it, or
it does not work, you are asked before PLAIN sends the password (release 9.71).
The server only waits so long, so with no answer in LOGIN_TIMEOUT seconds you
are connected without signing in, and a yes after that connects again."""

from __future__ import annotations

import base64
import binascii
import time
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from simple_irc.network.event_loop import network
from simple_irc.network.scram import MECHANISMS, ScramClient, ScramError
from simple_irc.protocol.irc_protocol import irc_lower

if TYPE_CHECKING:
    from simple_irc.network.server_connection import ServerConnection

LOGIN_TIMEOUT = 20  # seconds to wait for the server before carrying on without signing in
CHUNK = 400  # signing in sends the details in pieces of at most this many characters


class SignInStage(StrEnum):
    """How far signing in has got, on the current connection."""

    DONE = "done"  # finished, failed, or not wanted
    LISTING = "listing"  # waiting for the server's list of what it can do
    REQUESTED = "requested"  # asked to sign in
    AUTHENTICATING = "authenticating"  # sending the login name and password
    ASKING = "asking"  # waiting for you to say whether to send the password (release 9.71)


@dataclass
class Asked:
    """A question about sending the password (release 9.71), and your answer. An answer is
    for the details it was asked with, and is kept until the program closes; a no only
    until you connect again yourself."""

    yes: tuple[object, ...] | None = None
    no: tuple[object, ...] | None = None
    open: bool = False  # on the screen: one at a time, however often it reconnects


class SignIn:
    """Signing in while connecting, for one server."""

    def __init__(self, conn: ServerConnection) -> None:
        self.conn = conn
        self.stage = SignInStage.DONE
        self.started = 0.0  # when the current attempt began
        self.offered: dict[str, str] = {}  # what the server said it can do
        self.mechanism = ""  # how we are signing in: "EXTERNAL", a SCRAM one, or "PLAIN"
        self.scram: ScramClient | None = None  # a SCRAM sign-in under way
        self.scram_step = 0  # 1 once our first message is sent, 2 once the proof is
        self.piece = ""  # an answer from the server that comes in pieces of CHUNK
        self.signed_in = False  # the server said signing in worked, so its services are real
        self.usual_way = Asked()  # sending the password to sign in (release 9.71)
        self.nickserv = Asked()  # sending it to NickServ, for your nickname back (release 9.71)
        self.asked_here = False  # asked on the current connection
        self.why = ""  # why the password would have to be sent

    def wanted(self) -> bool:
        profile = self.conn.profile
        return bool(profile.password or profile.certificate)

    def choices(self) -> list[str]:
        """The ways to sign in that you have set up and the server accepts, best first.
        A server that does not list its ways is assumed to accept both."""
        listed = self.offered.get("sasl", "")
        accepted = listed.upper().split(",") if listed else ["EXTERNAL", "PLAIN"]
        profile = self.conn.profile
        mine = ["EXTERNAL"] if profile.certificate else []
        if profile.password:
            mine += [*MECHANISMS] if profile.scram else []
            mine.append("PLAIN")
        return [m for m in mine if m in accepted]

    def next_choice(self) -> str:
        """The way to try after the current one failed, or blank. Only one SCRAM
        is tried: if the best fails, the other would fail the same way."""
        choices = self.choices()
        later = choices[choices.index(self.mechanism) + 1 :] if self.mechanism in choices else []
        if self.mechanism in MECHANISMS:
            later = [m for m in later if m not in MECHANISMS]
        return later[0] if later else ""

    def send_encoded(self, text: str) -> None:
        """Send text in AUTHENTICATE pieces, as signing in does."""
        encoded = base64.b64encode(text.encode("utf-8")).decode("ascii")
        for start in range(0, len(encoded), CHUNK):
            self.conn.send_raw("AUTHENTICATE " + encoded[start : start + CHUNK])
        if len(encoded) % CHUNK == 0:
            self.conn.send_raw("AUTHENTICATE +")  # tells the server that was the last piece

    def begin(self, mechanism: str) -> None:
        self.mechanism = mechanism
        self.scram = None
        self.scram_step = 0
        self.piece = ""
        self.conn.send_raw("AUTHENTICATE " + mechanism)

    def login_name(self) -> str:
        """The name to sign in with. Not the current nickname, which may have
        changed to something like Apple_ if the nickname was taken."""
        profile = self.conn.profile
        return profile.account or profile.nick

    def details(self) -> tuple[object, ...]:
        """What an answer about sending the password is for: this password, to this server."""
        profile = self.conn.profile
        where = (profile.server.lower(), profile.port, profile.proxy, profile.trust_own_certificate)
        return (*where, self.login_name(), profile.password)

    def go_on(self, mechanism: str) -> None:
        """Sign in this way, unless it would send a password you chose not to send: then
        it is sent only if you say yes (release 9.71)."""
        if mechanism != "PLAIN" or not self.conn.profile.scram:
            self.begin(mechanism)
            return
        if self.mechanism in MECHANISMS:
            self.why = "Signing in without sending your password did not work on this server"
        else:
            self.why = "This server does not offer signing in without sending your password (SCRAM)"
        self.mechanism = mechanism
        if self.usual_way.yes == self.details():
            self.conn.add_message(
                f"{self.why}, so it is sent the usual way, over the secure connection, as you chose.",
                speak=True,
            )
            self.begin(mechanism)
        elif self.usual_way.no == self.details():
            self.give_up(
                f"{self.why}. As you chose, it was not sent, so carrying on without signing in. "
                "To be asked again, type /reconnect."
            )
        else:
            self.conn.add_message(f"{self.why}. Asking you before it is sent.", speak=True)
            self.stage = SignInStage.ASKING
            self.started = self.conn.caps.started = time.time()  # time to answer
            self.asked_here = True
            self.ask()

    def ask(self) -> None:
        """Put the question on the screen, unless it is there already."""
        if self.usual_way.open:
            return
        self.usual_way.open = True
        details = self.details()
        self.conn.frame.ask_send_password(
            self.conn, self.why, lambda yes: network.call(self.answered, yes, details)
        )

    def answered(self, yes: bool, details: tuple[object, ...]) -> None:
        """Your answer. The connection may have moved on since the question was asked."""
        self.usual_way.open = False
        if details != self.details():  # you changed the server's settings meanwhile
            if self.stage == SignInStage.ASKING:
                self.ask()
            return
        self.usual_way = Asked(yes=details) if yes else Asked(no=details)
        if self.stage == SignInStage.ASKING:
            if yes:
                self.stage = SignInStage.AUTHENTICATING
                self.started = self.conn.caps.started = time.time()
                self.begin("PLAIN")
            else:
                self.give_up(
                    "Your password was not sent. Carrying on without signing in. "
                    "To be asked again, type /reconnect."
                )
        elif not yes:
            self.conn.add_message("Your password was not sent.", speak=True)
        elif not self.conn.running:
            self.conn.add_message(
                "Your password will be sent the next time this server connects.", speak=True
            )
        elif self.asked_here and not self.signed_in:
            self.conn.restart("manual")  # too late for this connection, so sign in on a new one

    def may_tell_nickserv(self, taken: str) -> bool:
        """Whether NickServ may be sent the password, to get your nickname back. If you chose
        to sign in without sending it, only once you say yes (release 9.71), or if you let
        this server have it already. taken says who has your nickname, and yours for now."""
        details = self.details()
        if not self.conn.profile.scram or details in (self.usual_way.yes, self.nickserv.yes):
            return True
        if self.nickserv.no == details:
            self.conn.add_message(
                f"{taken}. As you chose, your password was not sent to NickServ to get it back. "
                "To be asked again, type /reconnect.",
                speak=True,
            )
            return False
        self.conn.add_message(f"{taken}. Asking you before your password is sent to NickServ.", speak=True)
        if not self.nickserv.open:
            self.nickserv.open = True
            self.conn.frame.ask_send_password(
                self.conn,
                taken,
                lambda yes: network.call(self.answered_nickserv, yes, details),
                nickserv=True,
            )
        return False

    def answered_nickserv(self, yes: bool, details: tuple[object, ...]) -> None:
        """Your answer about NickServ. You may have your nickname by now, or be disconnected."""
        self.nickserv.open = False
        conn = self.conn
        if details == self.details():
            self.nickserv = Asked(yes=details) if yes else Asked(no=details)
            if not yes:
                conn.add_message("Your password was not sent to NickServ.", speak=True)
                return
            if not conn.connected:
                conn.add_message(
                    "Not connected right now, so your password was not sent to NickServ. If someone "
                    "still has your nickname when this server connects, it will be.",
                    speak=True,
                )
                return
            if irc_lower(conn.nick) == irc_lower(conn.profile.nick):
                conn.add_message(
                    "You have your nickname already, so your password was not sent to NickServ.", speak=True
                )
                return
        if conn.connected:
            conn.regain_nick()  # which asks again, if you changed the server's settings meanwhile

    def ask_again(self) -> None:
        """You are connecting again yourself, so a no from before is asked about again."""
        self.usual_way.no = self.nickserv.no = None

    def connection_ended(self) -> None:
        self.stage = SignInStage.DONE

    def start(self) -> None:
        """Called as soon as the connection opens, before NICK and USER."""
        self.stage = SignInStage.LISTING if self.wanted() else SignInStage.DONE
        self.started = time.time()
        self.offered = {}
        self.mechanism = ""
        self.scram = None
        self.scram_step = 0
        self.piece = ""
        self.signed_in = False
        self.asked_here = False

    def finish(self) -> None:
        """Finished, so the server can welcome us once the rest is done."""
        if self.stage != SignInStage.DONE:
            self.stage = SignInStage.DONE
            self.conn.caps.sign_in_finished()

    def give_up(self, reason: str) -> None:
        """Carry on connecting without signing in, and say why."""
        self.conn.add_message(reason, speak=True)
        self.finish()

    def check_timeout(self) -> None:
        """Called now and then. If the server never finishes, carry on without it."""
        if self.stage != SignInStage.DONE and time.time() - self.started > LOGIN_TIMEOUT:
            self.conn.log("Sign in timed out in state " + self.stage)
            if self.stage == SignInStage.ASKING:
                self.give_up(
                    "The server cannot wait any longer, so carrying on without signing in. Your password "
                    "was not sent. You can still answer the question: if you choose to send it, "
                    "this server connects again and signs in."
                )
                return
            self.give_up("The server did not finish signing you in, so carrying on without it.")

    def listed(self, offered: dict[str, str]) -> None:
        """The server's whole list of what it can do has arrived."""
        self.offered = dict(offered)
        if self.stage == SignInStage.LISTING:
            if "sasl" not in self.offered:
                self.give_up("This server does not offer signing in, so carrying on without it.")
                return
            choices = self.choices()
            if not choices:
                if self.conn.profile.certificate and not self.conn.profile.password:
                    self.give_up(
                        "This server does not accept signing in with a certificate, "
                        "so carrying on without it."
                    )
                else:
                    self.give_up(
                        "This server needs a kind of sign in that is not supported yet, "
                        "so carrying on without it."
                    )
                return
            self.mechanism = choices[0]
            self.stage = SignInStage.REQUESTED
            self.conn.caps.request(["sasl"])

    def acked(self, names: list[str]) -> None:
        """The server agreed to some of what was asked for."""
        if self.stage == SignInStage.REQUESTED and "sasl" in names:
            self.stage = SignInStage.AUTHENTICATING
            self.go_on(self.mechanism)

    def refused(self, names: list[str]) -> None:
        """The server refused some of what was asked for."""
        if self.stage == SignInStage.REQUESTED and "sasl" in names:
            self.give_up("The server refused to let you sign in, so carrying on without it.")

    def on_authenticate(self, data: str) -> None:
        """The server asked for our details (it sends a plus sign), or, with
        SCRAM, sent its part."""
        if self.stage != SignInStage.AUTHENTICATING:
            return
        if self.mechanism in MECHANISMS:
            self.scram_answer(data)
            return
        if data != "+":
            return
        if self.mechanism == "EXTERNAL":
            # The certificate already says who you are, so there is nothing to send.
            self.conn.send_raw("AUTHENTICATE +")
            return
        name = self.login_name()
        self.send_encoded(f"{name}\0{name}\0{self.conn.profile.password}")

    def scram_answer(self, data: str) -> None:
        """One step of a SCRAM sign-in (scram.py)."""
        if self.scram_step == 0:
            if data != "+":
                return
            self.scram = ScramClient(self.mechanism, self.login_name(), self.conn.profile.password)
            self.scram_step = 1
            self.send_encoded(self.scram.first())
            return
        if len(self.piece) + len(data) > 4 * CHUNK:
            self.scram_failed("the server's answer was too long")
            return
        if len(data) == CHUNK:  # more to come
            self.piece += data
            return
        whole, self.piece = self.piece + ("" if data == "+" else data), ""
        try:
            text = base64.b64decode(whole, validate=True).decode("utf-8")
        except (binascii.Error, ValueError):
            self.scram_failed("the server's answer could not be read")
            return
        scram = self.scram
        if scram is None:
            return
        try:
            if self.scram_step == 1:
                answer = scram.final(text)
                self.scram_step = 2
                self.send_encoded(answer)
            elif self.scram_step == 2:
                scram.check(text)
                self.scram_step = 3
                self.conn.send_raw("AUTHENTICATE +")
        except ScramError as error:
            self.scram_failed(str(error))

    def scram_failed(self, reason: str) -> None:
        """Something the server said in a SCRAM sign-in cannot be right: stop,
        and do not send the password some other way on this connection."""
        self.conn.send_raw("AUTHENTICATE *")  # calls signing in off
        self.give_up(
            f"Stopped signing in: {reason}. Your password was not sent. Carrying on without signing in."
        )

    def on_result(self, command: str, params: tuple[str, ...]) -> None:
        """The server saying whether signing in worked (numbers 903 to 907)."""
        if self.stage != SignInStage.AUTHENTICATING:
            return
        if command == "903" and self.mechanism in MECHANISMS and self.scram_step != 3:
            # SCRAM: "signed in" only counts once the server has proved it knows your
            # password; a server that skips that step may not be the real one (release 9.1).
            self.give_up(
                "The server said you were signed in without proving it knows your password, "
                "so it was not believed. Carrying on without signing in."
            )
            return
        if command in ("903", "907"):
            self.signed_in = True
        if command == "903":
            if self.mechanism == "EXTERNAL":
                self.conn.add_message("Signed in with your certificate.", speak=True)
            elif self.mechanism in MECHANISMS:
                self.conn.add_message(
                    f"Signed in as {self.login_name()}, without sending your password.", speak=True
                )
            else:
                self.conn.add_message("Signed in as " + self.login_name() + ".", speak=True)
            self.finish()
        elif command == "907":
            self.finish()  # already signed in
        elif command == "904" and self.next_choice():
            # Not accepted: a certificate perhaps not yet added to your account, or an
            # account the server cannot check with SCRAM. Try the next way.
            following = self.next_choice()
            if self.mechanism == "EXTERNAL":
                asks = following == "PLAIN" and self.conn.profile.scram
                then = "." if asks else ", so signing in with your password instead."
                self.conn.add_message("Your certificate was not accepted" + then, speak=True)
            self.go_on(following)
        elif command in ("904", "905", "906"):
            reason = params[-1] if params else "the server refused"
            hint = ""
            if self.mechanism == "EXTERNAL":
                hint = " Your certificate may not be added to your account yet."
            self.give_up("Could not sign in: " + reason + "." + hint + " Carrying on without signing in.")

    def on_unknown_cap(self) -> None:
        """A server too old to know about signing in answers 421 for the CAP command."""
        if self.stage != SignInStage.DONE:
            self.conn.add_message(
                "This server does not support signing in, so carrying on without it.", speak=True
            )
            self.stage = SignInStage.DONE
