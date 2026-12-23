# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Speaking through the screen reader, using the Prism library.
If the library is missing, SPEAKER stays None and the client works without speech.

Release 2.11: which one speaks can be chosen on the Speech tab of settings,
"Speak with": automatic (as before: your screen reader if one is running,
otherwise a Windows voice), NVDA, JAWS, Narrator, ZoomText, System Access, or
a Windows voice (OneCore, or the older SAPI ones). With a Windows voice, the
voice itself and its speed can be chosen too. If the chosen one cannot be
used, for example JAWS is not running, automatic is used instead, and you
are told.

Braille: with "Also show what is said on the braille display" ticked, what
is said goes through the screen reader's output, which speaks it and shows
it on the braille display. A Windows voice has no braille, so it only speaks.

Linux (release 9.19): the choices are automatic, Orca, Cthulhu, and Speech Dispatcher,
whose voice and speed can be chosen like a Windows voice's."""

from __future__ import annotations

import contextlib
import logging
import sys
from typing import TYPE_CHECKING

from simple_irc.ui import cthulhu_speech, linux_system
from simple_irc.ui.orca_queue import OrcaQueue

if TYPE_CHECKING:
    from prism import Backend, Context

    from simple_irc.settings.settings_store import Settings

logger = logging.getLogger(__name__)

# (setting, what you hear, Prism's name for it; None for its own best choice)
WINDOWS_CHOICES: tuple[tuple[str, str, str | None], ...] = (
    ("auto", "Automatic: your screen reader if one is running, otherwise a Windows voice", None),
    ("nvda", "NVDA", "NVDA"),
    ("jaws", "JAWS", "JAWS"),
    ("narrator", "Narrator", "UIA"),
    ("zoomtext", "ZoomText", "ZoomText"),
    ("systemaccess", "System Access", "SystemAccess"),
    ("onecore", "A Windows voice (the newer ones)", "OneCore"),
    ("sapi", "A Windows voice (the older SAPI ones)", "SAPI"),
)
MAC_CHOICES: tuple[tuple[str, str, str | None], ...] = (
    ("auto", "Automatic: VoiceOver if it is running, otherwise a macOS voice", None),
    ("voiceover", "VoiceOver", "VoiceOver"),
    ("avspeech", "A macOS voice", "AVSpeech"),
)
LINUX_CHOICES: tuple[tuple[str, str, str | None], ...] = (
    ("auto", "Automatic: Orca or Cthulhu if running, otherwise Speech Dispatcher", None),
    ("orca", "Orca", "Orca"),
    ("cthulhu", "Cthulhu", None),
    ("speechd", "Speech Dispatcher", "Speech Dispatcher"),
)
if sys.platform == "darwin":
    CHOICES, ENGINES = MAC_CHOICES, ("avspeech",)
elif sys.platform == "linux":
    CHOICES, ENGINES = LINUX_CHOICES, ("speechd",)
else:
    CHOICES, ENGINES = WINDOWS_CHOICES, ("onecore", "sapi")
CHOICE_KEYS = tuple(key for key, _, _ in CHOICES)
DEFAULT_RATE = 50  # 0 to 100; 50 is the voice's own speed

PRISM_CONTEXT: Context | None = None
SPEAKER: Backend | cthulhu_speech.CthulhuSpeaker | None = None
SPEAK_ERROR = ""
ORCA = OrcaQueue()  # Orca is spoken to from a thread of its own (release 9.50)


def initialise() -> None:
    """On macOS, select the backend after the first window is shown."""
    global PRISM_CONTEXT, SPEAKER, SPEAK_ERROR
    if PRISM_CONTEXT is not None:
        return
    try:
        import prism

        context = prism.Context()
        SPEAKER = context.create_best()
    except Exception as error:
        SPEAK_ERROR = str(error)
    else:
        PRISM_CONTEXT = context
        SPEAK_ERROR = ""


if sys.platform != "darwin":
    initialise()


def label_of(choice: str) -> str:
    return next((label for key, label, _ in CHOICES if key == choice), choice)


def create(choice: str) -> Backend | cthulhu_speech.CthulhuSpeaker:
    """A new speaker of the chosen kind. Raises if it cannot be used."""
    if choice not in CHOICE_KEYS:
        raise ValueError("this speech backend is unavailable on this platform")
    if choice == "cthulhu":
        return cthulhu_speech.CthulhuSpeaker()
    if choice == "auto" and sys.platform == "linux":
        if cthulhu_speech.available():
            return cthulhu_speech.CthulhuSpeaker()
        if linux_system.cthulhu_running():
            raise OSError("Cthulhu is running, but its native speech service is not available")
    if PRISM_CONTEXT is None:
        raise RuntimeError(SPEAK_ERROR or "the speech library did not load")
    name = next((name for key, _, name in CHOICES if key == choice), None)
    if name is None:
        return PRISM_CONTEXT.create_best()
    return PRISM_CONTEXT.create(PRISM_CONTEXT.id_of(name))


def is_engine(backend: Backend | cthulhu_speech.CthulhuSpeaker) -> bool:
    if isinstance(backend, cthulhu_speech.CthulhuSpeaker):
        return False
    try:
        return bool(backend.features.is_speech_engine)
    except Exception:
        return False


def voices_of(backend: Backend | cthulhu_speech.CthulhuSpeaker) -> list[str]:
    if isinstance(backend, cthulhu_speech.CthulhuSpeaker):
        return []
    try:
        return [backend.get_voice_name(index) for index in range(backend.voices_count)]
    except Exception:
        return []


def set_voice(backend: Backend | cthulhu_speech.CthulhuSpeaker, voice: str, rate: int) -> None:
    """A Windows voice's own voice and speed. A screen reader keeps its own settings."""
    if isinstance(backend, cthulhu_speech.CthulhuSpeaker) or not is_engine(backend):
        return
    names = voices_of(backend)
    if voice in names:
        with contextlib.suppress(Exception):
            backend.voice = names.index(voice)
    with contextlib.suppress(Exception):
        backend.rate = max(0, min(100, rate)) / 100


def use(settings: Settings) -> str:
    """Speak with what settings choose, from now on. Returns what you are told:
    which is speaking, or why the chosen one could not be used."""
    global SPEAKER
    choice = settings.speak_with
    if (
        PRISM_CONTEXT is None
        and choice != "cthulhu"
        and not (choice == "auto" and sys.platform == "linux" and cthulhu_speech.available())
    ):
        return "Speech is not available: " + SPEAK_ERROR
    try:
        backend = create(choice)
        told = f"Speaking with {backend.name}."
    except Exception as error:
        if choice == "auto":
            return f"Speech could not be started: {error}"
        try:
            backend = create("auto")
        except Exception as second:
            return f"Speech could not be started: {second}"
        told = f"{label_of(choice)} could not be used ({error}), so speaking with {backend.name}."
    set_voice(backend, settings.voice_name, settings.voice_rate)
    SPEAKER = backend
    return told


def voice_names(choice: str) -> list[str]:
    """The voices of a Windows voice choice, for the Speech tab. [] if there are none."""
    if choice not in ENGINES:
        return []
    try:
        return voices_of(create(choice))
    except Exception:
        return []


def preview(choice: str, voice: str, rate: int, text: str) -> str:
    """Say text with these choices, without changing what speaks. "" if it worked."""
    try:
        backend = create(choice)
        set_voice(backend, voice, rate)
        send(backend, text, interrupt=True)
    except Exception as error:
        return f"{label_of(choice)} could not be used: {error}"
    return ""


def is_screen_reader(backend: Backend | cthulhu_speech.CthulhuSpeaker) -> bool:
    """Whether this is a Linux screen-reader speech backend."""
    return sys.platform == "linux" and (
        isinstance(backend, cthulhu_speech.CthulhuSpeaker) or backend.name == "Orca"
    )


def is_orca_backend(backend: Backend | cthulhu_speech.CthulhuSpeaker) -> bool:
    """Whether Prism is using Orca's own compatibility interface."""
    return (
        sys.platform == "linux"
        and not isinstance(backend, cthulhu_speech.CthulhuSpeaker)
        and backend.name == "Orca"
    )


def false_failure(backend: Backend | cthulhu_speech.CthulhuSpeaker, error: Exception) -> bool:
    """Release 9.49.5, issue 25: Prism can report a false speech failure with an
    Orca-compatible reader. Ignore it only while Orca or Cthulhu is still running, and
    write one note to the connection log."""
    global FALSE_FAILURE_LOGGED
    if not is_orca_backend(backend) or type(error).__name__ != "PrismSpeakError":
        return False
    if not linux_system.screen_reader_running():
        return False
    if not FALSE_FAILURE_LOGGED:
        FALSE_FAILURE_LOGGED = True
        logger.info(
            "Prism says the Linux screen reader could not speak (%s), but it is running: not shown again.",
            error,
        )
    return True


def send(
    backend: Backend | cthulhu_speech.CthulhuSpeaker, text: str, interrupt: bool, braille: bool = False
) -> None:
    """Have backend say text. Raises on a speech error, unless it is a false one.

    Cthulhu uses its own D-Bus speech commands; Orca still uses Prism.
    """
    if isinstance(backend, cthulhu_speech.CthulhuSpeaker):
        if braille:
            backend.output(text, interrupt=interrupt)
        else:
            backend.speak(text, interrupt=interrupt)
        return
    if interrupt and is_orca_backend(backend):
        with contextlib.suppress(Exception):
            backend.stop()
        interrupt = False
    try:
        if braille:
            backend.output(text, interrupt=interrupt)
        else:
            backend.speak(text, interrupt=interrupt)
    except Exception as error:
        if not false_failure(backend, error):
            raise


FALSE_FAILURE_LOGGED = False

# Release 3.29: Windows voices for one channel's messages, made once each.
CHANNEL_VOICES: dict[tuple[str, int], Backend] = {}


def all_voices() -> list[str]:
    """Every Windows voice, the newer ones first, each once."""
    names: list[str] = []
    for choice in ENGINES:
        names += [name for name in voice_names(choice) if name not in names]
    return names


def say_with(voice: str, rate: int, text: str) -> None:
    """Say text with a Windows voice of its own, not what speaks everything else.
    Raises if that voice cannot be used."""
    global LAST_SAID
    LAST_SAID = text
    backend = CHANNEL_VOICES.get((voice, rate))
    if backend is None:
        for choice in ENGINES:
            made = create(choice)
            if isinstance(made, cthulhu_speech.CthulhuSpeaker):
                continue
            if voice in voices_of(made):
                set_voice(made, voice, rate)
                backend = CHANNEL_VOICES[(voice, rate)] = made
                break
        else:
            raise RuntimeError(f"the voice {voice} was not found")
    backend.speak(text, interrupt=False)


LAST_SAID = ""  # the last thing said, for /sayagain (release 3.95)


def say(text: str, interrupt: bool, braille: bool = False) -> None:
    """Say text, and show it on the braille display too if asked. Raises on a
    speech error, except that with a Linux screen reader ORCA.report is told; does
    nothing if nothing can speak."""
    global LAST_SAID
    speaker = SPEAKER
    if speaker is None:
        return
    LAST_SAID = text
    if is_screen_reader(speaker):
        ORCA.add(lambda: send(speaker, text, interrupt, braille), interrupt)
    else:
        send(speaker, text, interrupt, braille)
