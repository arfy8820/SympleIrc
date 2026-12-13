"""TLS trust for source installs and standalone builds."""

import os
import ssl
import sys


def client_context() -> ssl.SSLContext:
    context = ssl.create_default_context()
    if (
        sys.platform == "darwin"
        and not context.cert_store_stats()["x509_ca"]
        and not (os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"))
    ):
        # A frozen Python can retain paths from the machine that built it.
        context.load_verify_locations(cafile="/etc/ssl/cert.pem")
    return context
