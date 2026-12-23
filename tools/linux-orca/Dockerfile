# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

# A Linux desktop without a screen, for running Simple IRC's Orca checklist:
# a virtual display (Xvfb), the accessibility bus (AT-SPI), Orca, Speech
# Dispatcher, a local IRC server (ngircd), and wxPython 4.3.2 built from source,
# the version Simple IRC pins.
FROM ubuntu:26.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3 python3-dev python3-venv python3-pip build-essential pkg-config \
        libgtk-3-dev libnotify-dev libsdl2-dev freeglut3-dev libglu1-mesa-dev \
        libgstreamer-plugins-base1.0-dev libjpeg-dev libpng-dev libtiff-dev \
        libwebkit2gtk-4.1-dev \
        xvfb xdotool x11-utils dbus-x11 at-spi2-core gnome-themes-extra \
        orca python3-pyatspi speech-dispatcher speech-dispatcher-espeak-ng espeak-ng \
        pulseaudio-utils alsa-utils xdg-utils ngircd procps ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# wxPython has no Linux ARM wheel, so pip builds it: the long step.
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip setuptools wheel \
    && /opt/venv/bin/pip install --no-cache-dir wxPython==4.3.2 prismatoid==0.18.4 cryptography==51.0.1 python-socks==3.2.2

RUN useradd -m tester

# A small window manager, so windows can be brought to the front and focused as
# on a real desktop. Last, so changing it never rebuilds wxPython.
RUN apt-get update && apt-get install -y --no-install-recommends openbox x11vnc \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /home/tester
