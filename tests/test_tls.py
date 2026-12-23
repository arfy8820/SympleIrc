# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Where secure connections find the certificates they trust (release 9.51)."""

import os
import ssl
import sys
import unittest
from unittest import mock

import support  # noqa: F401  (puts src on the path)

from simple_irc.network import tls


class LinuxDownloadTests(unittest.TestCase):
    def context(self, frozen: bool, files: set[str], **environment: str):
        loaded: list[str] = []
        fake = mock.Mock(spec=ssl.SSLContext, minimum_version=ssl.TLSVersion.TLSv1_2)
        fake.load_verify_locations.side_effect = lambda cafile: loaded.append(cafile)
        with (
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.object(sys, "frozen", frozen, create=True),
            mock.patch.object(ssl, "create_default_context", return_value=fake),
            mock.patch.dict(os.environ, environment, clear=False),
        ):
            for name in ("SSL_CERT_FILE", "SSL_CERT_DIR"):
                if name not in environment:
                    os.environ.pop(name, None)
            tls.client_context(exists=files.__contains__)
        return loaded

    def test_the_download_adds_this_computers_own_file(self):
        fedora = "/etc/pki/tls/certs/ca-bundle.crt"
        self.assertEqual(self.context(True, {fedora}), [fedora])

    def test_the_first_file_found_is_used(self):
        files = {"/etc/ssl/certs/ca-certificates.crt", "/etc/ssl/cert.pem"}
        self.assertEqual(self.context(True, files), ["/etc/ssl/certs/ca-certificates.crt"])

    def test_no_file_found_keeps_pythons_own_choice(self):
        self.assertEqual(self.context(True, set()), [])

    def test_running_from_the_source_code_is_unchanged(self):
        self.assertEqual(self.context(False, {"/etc/ssl/cert.pem"}), [])

    def test_a_file_you_named_yourself_is_left_alone(self):
        self.assertEqual(self.context(True, {"/etc/ssl/cert.pem"}, SSL_CERT_FILE="/mine.pem"), [])


class OldestVersionTests(unittest.TestCase):
    """Release 9.58: some Linuxes' own Python sets no oldest version, so the program does."""

    def oldest(self, pythons_own: ssl.TLSVersion) -> ssl.TLSVersion:
        real = ssl.create_default_context()
        real.minimum_version = pythons_own
        with mock.patch.object(ssl, "create_default_context", return_value=real):
            return tls.client_context().minimum_version

    def test_no_limit_becomes_tls_1_2(self):
        self.assertEqual(self.oldest(ssl.TLSVersion.MINIMUM_SUPPORTED), ssl.TLSVersion.TLSv1_2)

    def test_a_stricter_limit_is_kept(self):
        self.assertEqual(self.oldest(ssl.TLSVersion.TLSv1_3), ssl.TLSVersion.TLSv1_3)


if __name__ == "__main__":
    unittest.main()
