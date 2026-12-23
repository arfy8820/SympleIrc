# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""How long the computer has been unused, and whether it is locked, on Linux (release 9.53),
for going away by yourself (auto_away.py). It only looks; it changes nothing.

The desktop is asked over D-Bus, through the GLib that every Linux desktop has, with
ctypes, so nothing has to be installed:

- Unused: GNOME says it (Mutter's idle monitor), on Wayland and X11 alike. On other
  desktops running X11, the X screen saver extension (libXss) says it. KDE on
  Wayland gives no reliable answer, so going away after some minutes does not work
  there.
- Locked: logind's LockedHint, which GNOME, KDE and most other desktops set, or the
  desktop's own screen saver saying it is on (GNOME's, or the freedesktop one KDE,
  Xfce and others have)."""

from __future__ import annotations

import ctypes
import ctypes.util
import logging
import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

logger = logging.getLogger(__name__)

TIMEOUT_MS = 300  # each question; the answer comes at once from a desktop that has it
SYSTEM, SESSION = 1, 2  # GBusType
NO_AUTO_START = 1  # GDBusCallFlags: never start a service just to ask it

# Asks one D-Bus question: (system bus?, service, object, interface, method, arguments).
# Each argument is text, a yes or no, a whole number (sent as int64) or Boxed (release 9.54).
Ask = Callable[[bool, str, str, str, str, Sequence[object]], object]


@dataclass(frozen=True)
class Boxed:
    """An argument sent inside a D-Bus variant, as Properties.Set wants (release 9.54)."""

    value: object


class _Error(ctypes.Structure):
    _fields_ = [("domain", ctypes.c_uint32), ("code", ctypes.c_int), ("message", ctypes.c_char_p)]


class Bus:
    """D-Bus through GLib's GIO. Raises OSError when it cannot be used, or a question fails."""

    def __init__(self) -> None:
        try:
            self.gio = ctypes.CDLL(ctypes.util.find_library("gio-2.0") or "libgio-2.0.so.0")
            self.glib = ctypes.CDLL(ctypes.util.find_library("glib-2.0") or "libglib-2.0.so.0")
        except OSError as error:
            raise OSError("GLib is not installed") from error
        pointer = ctypes.c_void_p
        gio, glib = self.gio, self.glib
        gio.g_bus_get_sync.restype = pointer
        gio.g_bus_get_sync.argtypes = [ctypes.c_int, pointer, ctypes.POINTER(pointer)]
        gio.g_dbus_connection_call_sync.restype = pointer
        gio.g_dbus_connection_call_sync.argtypes = [pointer, *[ctypes.c_char_p] * 4, pointer, pointer]
        gio.g_dbus_connection_call_sync.argtypes += [
            ctypes.c_int,
            ctypes.c_int,
            pointer,
            ctypes.POINTER(pointer),
        ]
        glib.g_variant_new_string.restype = pointer
        glib.g_variant_new_string.argtypes = [ctypes.c_char_p]
        glib.g_variant_new_tuple.restype = pointer
        glib.g_variant_new_tuple.argtypes = [pointer, ctypes.c_size_t]
        glib.g_variant_new_boolean.restype = pointer
        glib.g_variant_new_boolean.argtypes = [ctypes.c_int]
        glib.g_variant_new_int64.restype = pointer
        glib.g_variant_new_int64.argtypes = [ctypes.c_int64]
        glib.g_variant_new_variant.restype = pointer
        glib.g_variant_new_variant.argtypes = [pointer]
        glib.g_variant_get_string.restype = ctypes.c_char_p
        glib.g_variant_get_string.argtypes = [pointer, pointer]
        glib.g_variant_get_double.restype = ctypes.c_double
        glib.g_variant_get_byte.restype = ctypes.c_ubyte
        glib.g_variant_get_int16.restype = ctypes.c_int16
        glib.g_variant_get_uint16.restype = ctypes.c_uint16
        for name in ("double", "byte", "int16", "uint16"):
            getattr(glib, f"g_variant_get_{name}").argtypes = [pointer]
        glib.g_variant_get_type_string.restype = ctypes.c_char_p
        glib.g_variant_get_type_string.argtypes = [pointer]
        for name in ("g_variant_get_child_value", "g_variant_get_variant"):
            getattr(glib, name).restype = pointer
        glib.g_variant_get_child_value.argtypes = [pointer, ctypes.c_size_t]
        glib.g_variant_get_variant.argtypes = [pointer]
        glib.g_variant_n_children.restype = ctypes.c_size_t
        glib.g_variant_n_children.argtypes = [pointer]
        glib.g_variant_get_boolean.restype = ctypes.c_int
        glib.g_variant_get_uint32.restype = ctypes.c_uint32
        glib.g_variant_get_uint64.restype = ctypes.c_uint64
        glib.g_variant_get_int32.restype = ctypes.c_int32
        glib.g_variant_get_int64.restype = ctypes.c_int64
        for name in ("boolean", "uint32", "uint64", "int32", "int64"):
            getattr(glib, f"g_variant_get_{name}").argtypes = [pointer]
        glib.g_variant_unref.argtypes = [pointer]
        glib.g_error_free.argtypes = [pointer]
        self.connections: dict[int, int] = {}

    def _check(self, error: ctypes.c_void_p) -> None:
        if error.value:
            message = ctypes.cast(error, ctypes.POINTER(_Error)).contents.message or b"no reason given"
            self.glib.g_error_free(error)
            raise OSError(message.decode("utf-8", "replace"))

    def connection(self, kind: int) -> int:
        if kind not in self.connections:
            error = ctypes.c_void_p()
            found = self.gio.g_bus_get_sync(kind, None, ctypes.byref(error))
            self._check(error)
            if not found:
                raise OSError("no D-Bus")
            self.connections[kind] = found  # kept: GLib shares one connection for the program
        return self.connections[kind]

    def value(self, variant: int) -> object:
        """A plain Python value from one D-Bus answer: a number, a yes or no, text, a
        list, or a dictionary (lists and dictionaries since release 9.54). In a
        dictionary, a value of a kind not known is left out."""
        glib = self.glib
        kind = (glib.g_variant_get_type_string(variant) or b"").decode()
        if kind == "v":
            inner = glib.g_variant_get_variant(variant)
            try:
                return self.value(inner)
            finally:
                glib.g_variant_unref(inner)
        if kind in ("s", "o", "g"):
            return (glib.g_variant_get_string(variant, None) or b"").decode("utf-8", "replace")
        if kind == "d":
            return float(glib.g_variant_get_double(variant))
        getters = {
            "b": "boolean",
            "y": "byte",
            "n": "int16",
            "q": "uint16",
            "u": "uint32",
            "t": "uint64",
            "i": "int32",
            "x": "int64",
        }
        if kind in getters:
            got = getattr(glib, f"g_variant_get_{getters[kind]}")(variant)
            return bool(got) if kind == "b" else int(got)
        if kind.startswith(("a", "(", "{")):
            items: list[object] = []
            for index in range(glib.g_variant_n_children(variant)):
                child = glib.g_variant_get_child_value(variant, index)
                try:
                    items.append(self.value(child))
                except OSError:
                    if not kind.startswith("a{"):
                        raise
                finally:
                    glib.g_variant_unref(child)
            if kind.startswith("a{"):
                return {key: got for key, got in (item for item in items if isinstance(item, tuple))}
            return tuple(items) if kind.startswith(("(", "{")) else items
        raise OSError(f"an answer of a kind not expected ({kind})")

    def argument(self, value: object) -> int:
        glib = self.glib
        if isinstance(value, Boxed):
            return glib.g_variant_new_variant(self.argument(value.value))
        if isinstance(value, bool):
            return glib.g_variant_new_boolean(int(value))
        if isinstance(value, int):
            return glib.g_variant_new_int64(value)
        if isinstance(value, str):
            return glib.g_variant_new_string(value.encode())
        raise TypeError(f"cannot send {type(value).__name__} over D-Bus")

    def ask(
        self,
        system: bool,
        service: str,
        path: str,
        interface: str,
        method: str,
        arguments: Sequence[object] = (),
    ) -> object:
        """The one value answered; None for an answer with nothing in it."""
        parameters = None
        if arguments:
            values = (ctypes.c_void_p * len(arguments))(*(self.argument(value) for value in arguments))
            parameters = self.glib.g_variant_new_tuple(values, len(arguments))  # taken by the call
        error = ctypes.c_void_p()
        reply = self.gio.g_dbus_connection_call_sync(
            self.connection(SYSTEM if system else SESSION),
            service.encode(),
            path.encode(),
            interface.encode(),
            method.encode(),
            parameters,
            None,
            NO_AUTO_START,
            TIMEOUT_MS,
            None,
            ctypes.byref(error),
        )
        self._check(error)
        if not reply:
            raise OSError("no answer")
        try:
            count = self.glib.g_variant_n_children(reply)
            if count == 0:
                return None
            if count != 1:
                raise OSError("an answer of a kind not expected")
            child = self.glib.g_variant_get_child_value(reply, 0)
            try:
                return self.value(child)
            finally:
                self.glib.g_variant_unref(child)
        finally:
            self.glib.g_variant_unref(reply)


_bus: Bus | None = None


def bus_ask(
    system: bool, service: str, path: str, interface: str, method: str, arguments: Sequence[object] = ()
) -> object:
    global _bus
    if _bus is None:
        _bus = Bus()
    return _bus.ask(system, service, path, interface, method, arguments)


def _property(ask: Ask, system: bool, service: str, path: str, interface: str, name: str) -> object:
    return ask(system, service, path, "org.freedesktop.DBus.Properties", "Get", (interface, name))


# ---- unused ----


class _XScreenSaverInfo(ctypes.Structure):
    _fields_ = [
        ("window", ctypes.c_ulong),
        ("state", ctypes.c_int),
        ("kind", ctypes.c_int),
        ("til_or_since", ctypes.c_ulong),
        ("idle", ctypes.c_ulong),
        ("event_mask", ctypes.c_ulong),
    ]


class _X11:
    """The X screen saver extension's idle time, on X11 desktops only."""

    def __init__(self) -> None:
        try:
            self.x11 = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
            self.xss = ctypes.CDLL(ctypes.util.find_library("Xss") or "libXss.so.1")
        except OSError as error:
            raise OSError("libXss is not installed") from error
        self.x11.XOpenDisplay.restype = ctypes.c_void_p
        self.x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        self.x11.XDefaultRootWindow.restype = ctypes.c_ulong
        self.x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        self.x11.XFree.argtypes = [ctypes.c_void_p]
        self.xss.XScreenSaverAllocInfo.restype = ctypes.POINTER(_XScreenSaverInfo)
        self.xss.XScreenSaverQueryInfo.argtypes = [
            ctypes.c_void_p,
            ctypes.c_ulong,
            ctypes.POINTER(_XScreenSaverInfo),
        ]
        self.display = self.x11.XOpenDisplay(None)
        if not self.display:
            raise OSError("the X display cannot be opened")
        self.info = self.xss.XScreenSaverAllocInfo()
        if not self.info:
            raise OSError("no room for the screen saver's answer")

    def idle_seconds(self) -> float:
        root = self.x11.XDefaultRootWindow(self.display)
        if not self.xss.XScreenSaverQueryInfo(self.display, root, self.info):
            raise OSError("this X server has no screen saver extension")
        return self.info.contents.idle / 1000


_x11: _X11 | None = None


def on_x11(environ: Mapping[str, str] = os.environ) -> bool:
    """X11 and not Wayland: under Wayland, X only sees keys pressed in X programs."""
    if environ.get("WAYLAND_DISPLAY") or environ.get("XDG_SESSION_TYPE", "").lower() == "wayland":
        return False
    return bool(environ.get("DISPLAY"))


def x11_idle_seconds() -> float:
    global _x11
    if not on_x11():
        raise OSError("not an X11 desktop")
    if _x11 is None:
        _x11 = _X11()
    return _x11.idle_seconds()


def idle_seconds(ask: Ask = bus_ask, x11: Callable[[], float] = x11_idle_seconds) -> float | None:
    """How long since any key or mouse was used, in any program. None if this desktop
    does not say."""
    try:
        got = ask(
            False,
            "org.gnome.Mutter.IdleMonitor",
            "/org/gnome/Mutter/IdleMonitor/Core",
            "org.gnome.Mutter.IdleMonitor",
            "GetIdletime",
            (),
        )
        if isinstance(got, int) and not isinstance(got, bool):
            return got / 1000
    except OSError:
        pass
    try:
        return x11()
    except OSError:
        return None


# ---- locked ----


def locked(ask: Ask = bus_ask) -> bool:
    """Whether the computer is locked, or its screen saver is on."""
    questions: list[Callable[[], object]] = [
        lambda: _property(
            ask,
            True,
            "org.freedesktop.login1",
            "/org/freedesktop/login1/session/auto",
            "org.freedesktop.login1.Session",
            "LockedHint",
        ),
        lambda: ask(
            False, "org.gnome.ScreenSaver", "/org/gnome/ScreenSaver", "org.gnome.ScreenSaver", "GetActive", ()
        ),
        lambda: ask(
            False,
            "org.freedesktop.ScreenSaver",
            "/org/freedesktop/ScreenSaver",
            "org.freedesktop.ScreenSaver",
            "GetActive",
            (),
        ),
    ]
    for question in questions:
        try:
            if question() is True:
                return True
        except OSError:
            continue
    return False
