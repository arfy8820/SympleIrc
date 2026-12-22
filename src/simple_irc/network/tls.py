# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""TLS trust for source installs and standalone builds."""

import os
import ssl
import sys
from collections.abc import Callable

# Where Linuxes keep the certificates they trust, as one file: Debian, Ubuntu and
# Arch; Fedora; openSUSE; Arch and Alpine (release 9.51).
LINUX_BUNDLES = (
    "/etc/ssl/certs/ca-certificates.crt",
    "/etc/pki/tls/certs/ca-bundle.crt",
    "/etc/ssl/ca-bundle.pem",
    "/etc/ssl/cert.pem",
)


def client_context(exists: Callable[[str], bool] = os.path.isfile) -> ssl.SSLContext:
    context = ssl.create_default_context()
    if context.minimum_version < ssl.TLSVersion.TLSv1_2:
        # Some Linuxes' own Python sets no limit of its own (release 9.58).
        context.minimum_version = ssl.TLSVersion.TLSv1_2
    if os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"):
        return context
    if sys.platform == "darwin" and not context.cert_store_stats()["x509_ca"]:
        # A frozen Python can retain paths from the machine that built it.
        context.load_verify_locations(cafile="/etc/ssl/cert.pem")
    elif sys.platform == "linux" and getattr(sys, "frozen", False):
        # The Linux download's Python looks where Debian keeps them, which other
        # Linuxes may not have, so this computer's own file is added too.
        found = next((path for path in LINUX_BUNDLES if exists(path)), None)
        if found:
            context.load_verify_locations(cafile=found)
    return context
