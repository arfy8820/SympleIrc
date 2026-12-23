# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

# Where the Linux release is built (release 9.51), by build_linux.py.
#
# Debian 12 with Python 3.14, named by its checksum so it cannot change underneath us.
# A program built on an older Linux runs on newer ones, not the other way round, so
# Debian 12 (glibc 2.36, from 2023) lets the release run on most Linuxes still in use.
FROM python@sha256:79db614891363dab29381bf6fd091cad93450a35e6dc2305465e327d7796bb0d

# No SDL2: wxPython would play sounds with it, and Debian's copy needs five libraries
# many Linuxes lack. Simple IRC plays its sounds with paplay or aplay instead.
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential pkg-config \
        libgtk-3-dev libnotify-dev freeglut3-dev libglu1-mesa-dev \
        libgstreamer-plugins-base1.0-dev libjpeg-dev libpng-dev libtiff-dev \
        libwebkit2gtk-4.1-dev \
        xvfb xauth dbus-x11 \
    && rm -rf /var/lib/apt/lists/*

# Exactly the packages, versions and checksums in requirements-build.txt, the same lock
# file the Windows build uses. wxPython has no ready-made copy for Linux, so pip builds
# it here: the long step, done once and kept with the image.
COPY requirements-build.txt /tmp/requirements-build.txt
RUN python3 -m venv /opt/venv \
    && MAKEFLAGS="-j$(nproc)" /opt/venv/bin/pip install --no-cache-dir --require-hashes \
        -r /tmp/requirements-build.txt

# Speech Dispatcher with eSpeak, Linux's usual speech, only so that --check can test
# the speech library on the new program. They are not packed into the release.
RUN apt-get update \
    && apt-get install -y --no-install-recommends speech-dispatcher speech-dispatcher-espeak-ng \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m builder
WORKDIR /home/builder
