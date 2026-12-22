# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.36: /makecertificate makes your own certificate, for signing in without
a password, and sets the server you are on to use it. Made with the cryptography
package since release 9.68."""

import socket
import ssl
import tempfile
import threading
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import support  # noqa: F401

from simple_irc.network import certificate_maker, client_certificate
from simple_irc.settings.settings_store import ServerProfile

KEY = certificate_maker.new_key()  # made once, so the tests stay quick


class MakerTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def made(self, server="Libera", nick="Lisa"):
        with mock.patch.object(certificate_maker, "new_key", return_value=KEY):
            return certificate_maker.save_new(server, nick, self.folder)

    def test_the_program_can_use_it(self):
        path = self.made()
        self.assertEqual(path.name, "Libera-Lisa.pem")
        self.assertIsNone(client_certificate.check(str(path)))
        self.assertEqual(set(client_certificate.fingerprints(str(path))), {"SHA-512", "SHA-256", "SHA-1"})
        decoded = ssl._ssl._test_decode_cert(str(path))  # type: ignore[attr-defined]
        self.assertEqual(decoded["subject"], ((("commonName", "Lisa"),),))

    def test_a_real_secure_connection_checks_its_signature(self):
        path = str(self.made())
        server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server.load_cert_chain(path)
        server.verify_mode = ssl.CERT_REQUIRED
        server.load_verify_locations(path)
        client = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        client.check_hostname = False
        client.load_verify_locations(path)
        client.load_cert_chain(path)
        listener = socket.create_server(("127.0.0.1", 0))
        seen = {}

        def serve():
            accepted, _ = listener.accept()
            with server.wrap_socket(accepted, server_side=True) as wrapped:
                seen["peer"] = wrapped.getpeercert()
                wrapped.send(b"ok")

        thread = threading.Thread(target=serve)
        thread.start()
        with client.wrap_socket(socket.create_connection(listener.getsockname())) as wrapped:
            self.assertEqual(wrapped.recv(2), b"ok")
        thread.join(10)
        listener.close()
        self.assertEqual(seen["peer"]["subject"], ((("commonName", "Lisa"),),))

    def test_never_over_an_existing_file_and_safe_names(self):
        first, second = self.made(), self.made()
        self.assertEqual(second.name, "Libera-Lisa-2.pem")
        self.assertNotEqual(first.read_text(), second.read_text(), "the serial number differs")
        self.assertEqual(certificate_maker.file_name("irc.x.net", "a/b\\c:"), "irc.x.net-a_b_c.pem")
        self.assertEqual(certificate_maker.file_name("", ""), "certificate.pem")

    def test_the_key_and_the_file(self):
        self.assertEqual(KEY.key_size, 2048)
        text = self.made().read_text(encoding="ascii")
        # The same two blocks as certificates made before release 9.68.
        self.assertTrue(text.startswith("-----BEGIN CERTIFICATE-----\n"))
        self.assertIn("-----BEGIN RSA PRIVATE KEY-----\n", text)
        self.assertTrue(text.endswith("-----END RSA PRIVATE KEY-----\n"))

    def test_a_very_long_nick(self):
        text = certificate_maker.make_certificate("n" * 100, KEY)
        self.assertIn("BEGIN CERTIFICATE", text)


class CommandTests(unittest.TestCase):
    def typed(self, text, certificate="", saved=True):
        from simple_irc.ui.typed_commands import TypedCommands

        frame = mock.Mock()
        conn = frame.servers.active
        conn.name, conn.nick = "Libera", "Lisa"
        conn.profile = replace(
            ServerProfile(), name="Libera", server="irc.libera.chat", certificate=certificate
        )
        frame.set_server_profile.return_value = saved
        made = Path(tempfile.mkdtemp()) / "Libera-Lisa.pem"
        with mock.patch.object(certificate_maker, "save_new", return_value=made) as save:
            TypedCommands(frame).handle(text)
        said = [c.args[0] for c in frame.add_message.call_args_list]
        return frame, save, said, made

    def test_makes_and_sets_it(self):
        frame, save, said, made = self.typed("/makecertificate")
        save.assert_called_once_with("Libera", "Lisa")
        self.assertEqual(frame.set_server_profile.call_args.args[0].certificate, str(made))
        self.assertIn("/msg NickServ CERT ADD", said[-1])

    def test_keeps_one_you_have_unless_new(self):
        frame, save, said, _ = self.typed("/makecertificate", certificate="old.pem")
        save.assert_not_called()
        self.assertIn("/makecertificate new", said[-1])
        frame, save, said, made = self.typed("/makecertificate new", certificate="old.pem")
        save.assert_called_once()

    def test_not_saved_and_usage(self):
        _, _, said, made = self.typed("/makecertificate", saved=False)
        self.assertIn("could not be saved", said[-1])
        _, save, said, _ = self.typed("/makecertificate banana")
        save.assert_not_called()
        self.assertTrue(said[-1].startswith("Usage: /makecertificate"))


if __name__ == "__main__":
    unittest.main()
