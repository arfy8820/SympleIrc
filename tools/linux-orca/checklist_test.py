# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The Linux checklist from release 9.19, as tests, run against the real program with
the chosen screen reader running. inner.sh starts the program, reader, and friend bot.
It then runs this file
with the system python3, which has pyatspi for the GTK accessibility tree.

Each test presses keys and checks the speech requests and GTK accessibility tree.
The tests run in order, because each carries on from the one before.

Results, in the folder named by OUT:
- summary.txt: one line for each test: PASS, FAIL, or CHECK (a person must listen).
- report.txt: every step, with what Orca said and what had focus.

To add a test: add a method to Checklist, named test_ with the next number, and give
it a docstring of one line: that line is its name in summary.txt.
"""

import contextlib
import os
import subprocess
import time
import unittest

import pyatspi

OUT = os.environ.get("OUT", "/out")
READER = os.environ.get("READER", "Orca")
READER_LOG = os.path.join(OUT, "reader.log")
PRESENTED = os.path.join(OUT, "presented.log")  # what the program asked the screen reader to say, at once
REPORT = open(os.path.join(OUT, "report.txt"), "w", buffering=1)  # noqa: SIM115 (open for the whole run)

# Roles a person reaches with the keyboard, and so must have a name for the screen reader to say.
# For these, the name may come from a linked label (most of them have no name of their own).
LABELLED_ROLES = {
    "text",
    "entry",
    "password text",
    "spin button",
    "table",
    "list",
    "tree table",
    "tree",
    "slider",
}
# A combo box's own name is the choice showing, not what it is for: it needs a linked label.
COMBO_ROLES = {"combo box"}
# These say their own text as their name.
TITLED_ROLES = {"push button", "check box", "radio button", "toggle button", "page tab"}


# ---- Helpers ----


def note(text: str = "") -> None:
    REPORT.write(text + "\n")


def read_from(path: str, start: int = 0) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as file:
            file.seek(start)
            return file.read()
    except OSError:
        return ""


def log_size(path: str) -> int:
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def spoken(text: str) -> list[str]:
    """The lines of the screen reader debug log that are speech or braille output."""
    return [line.strip() for line in text.splitlines() if "SPEECH OUTPUT" in line or "BRAILLE LINE" in line]


def xdo(*args: str) -> str:
    return subprocess.run(["xdotool", *args], capture_output=True, text=True).stdout.strip()


def type_line(text: str) -> None:
    xdo("type", "--delay", "40", text)
    xdo("key", "Return")


def find_window(prefix: str, wait: float = 30):
    end = time.time() + wait
    desktop = pyatspi.Registry.getDesktop(0)
    while time.time() < end:
        for a in range(desktop.childCount):
            app = desktop.getChildAtIndex(a)
            with contextlib.suppress(Exception):
                for i in range(app.childCount):
                    window = app.getChildAtIndex(i)
                    if window is not None and (window.name or "").startswith(prefix):
                        return window
        time.sleep(0.5)
    return None


def find(acc, test, depth: int = 0):
    if acc is None or depth > 16:
        return None
    try:
        if test(acc):
            return acc
        for i in range(acc.childCount):
            hit = find(acc.getChildAtIndex(i), test, depth + 1)
            if hit is not None:
                return hit
    except Exception:
        pass
    return None


def every(acc, depth: int = 0):
    """acc and everything inside it."""
    if acc is None or depth > 16:
        return
    yield acc
    with contextlib.suppress(Exception):
        for i in range(acc.childCount):
            yield from every(acc.getChildAtIndex(i), depth + 1)


def describe(acc) -> str:
    try:
        name = acc.name or ""
        role = acc.getRoleName()
        focus = " [focused]" if acc.getState().contains(pyatspi.STATE_FOCUSED) else ""
        return f"{role} {name!r}{focus}"
    except Exception as error:
        return f"(unreadable: {error})"


def walk(acc, depth: int = 0, most: int = 25) -> list[str]:
    lines = ["  " * depth + describe(acc)]
    with contextlib.suppress(Exception):
        count = acc.childCount
        for i in range(min(count, most)):
            if depth < 14:
                lines += walk(acc.getChildAtIndex(i), depth + 1, most)
        if count > most:
            lines.append("  " * (depth + 1) + f"... {count - most} more")
    return lines


def wait_for(check, timeout: float = 8.0):
    """Ask check() again and again until it gives something, or timeout seconds pass.
    The screen reader writes its log in batches, and GTK fills in some controls late."""
    end = time.time() + timeout
    while True:
        with contextlib.suppress(Exception):
            found = check()
            if found:
                return found
        if time.time() > end:
            return None
        time.sleep(0.5)


def focused(window):
    return find(window, lambda a: a.getState().contains(pyatspi.STATE_FOCUSED))


def labelled(acc) -> bool:
    with contextlib.suppress(Exception):
        for relation in acc.getRelationSet():
            if relation.getRelationType() == pyatspi.RELATION_LABELLED_BY:
                return True
    return False


def has_name(acc) -> bool:
    """Whether Orca has something to say for what acc is."""
    if acc is None:
        return False
    role = acc.getRoleName()
    if role in COMBO_ROLES:
        return labelled(acc)
    return bool(acc.name) or labelled(acc)


def nearby_label(acc) -> str:
    """The label just before acc, to say where an unnamed control is."""
    with contextlib.suppress(Exception):
        node = acc
        for _ in range(3):
            parent = node.parent
            index = node.getIndexInParent()
            for i in range(index - 1, -1, -1):
                sibling = parent.getChildAtIndex(i)
                if sibling.getRoleName() == "label" and sibling.name:
                    return sibling.name
            node = parent
    return ""


def on_show(acc) -> bool:
    """Whether acc and everything it is in is on show. A list inside a hidden part still
    calls itself visible, but the screen reader cannot get to it."""
    while acc is not None and acc.getRoleName() not in ("frame", "dialog", "application"):
        if not acc.getState().contains(pyatspi.STATE_VISIBLE):
            return False
        acc = acc.parent
    return True


def unnamed_controls(acc, where: str) -> list[str]:
    found = []
    for item in every(acc):
        try:
            role = item.getRoleName()
            if role not in LABELLED_ROLES | COMBO_ROLES | TITLED_ROLES:
                continue
            if not on_show(item):
                continue
            if not has_name(item):
                label = nearby_label(item)
                found.append(f"{where}: {role}" + (f", after the label {label!r}" if label else ""))
        except Exception:
            continue
    return found


def list_after_label(window, label: str):
    """The list (a table, on GTK) that follows the label starting with label."""
    hit = find(window, lambda a: a.getRoleName() == "label" and (a.name or "").startswith(label))
    if hit is None:
        return None
    parent, start = hit.parent, hit.getIndexInParent()
    for i in range(start + 1, min(start + 3, parent.childCount)):
        found = find(parent.getChildAtIndex(i), lambda a: a.getRoleName() in ("table", "list", "tree table"))
        if found is not None:
            return found
    return None


def step(title: str, action, wait: float = 2.0, window=None) -> list[str]:
    """Do something, then note what the screen reader said and what has focus."""
    note(f"\n=== {title}")
    start = log_size(READER_LOG)
    action()
    time.sleep(wait)
    lines = spoken(read_from(READER_LOG, start))
    note(READER + " said:" if lines else READER + " said: (nothing in its log yet; it writes in batches)")
    for line in lines[:30]:
        note("    " + line[:300])
    if window is not None:
        now = focused(window)
        note("Focus: " + (describe(now) if now is not None else "(none found)"))
    return lines


# ---- The tests ----


class Checklist(unittest.TestCase):
    """The Linux checklist from release 9.19, in order."""

    window = None
    settings = None

    @classmethod
    def setUpClass(cls) -> None:
        note("Simple IRC: the Linux checklist from release 9.19, with " + READER + ".")
        note(READER + ": " + read_from(os.path.join(OUT, "reader-version.txt")).strip())
        cls.window = find_window("Simple IRC Client", wait=60)
        if cls.window is not None:
            xid = xdo("search", "--sync", "--limit", "1", "--name", "Simple IRC Client")
            step("Bring the window to the front", lambda: xdo("windowactivate", "--sync", xid), 3, cls.window)
            time.sleep(12)  # connecting, joining #test, and the friend's two messages
            note("\n=== The main window, as Orca sees it")
            for line in walk(cls.window):
                note(line)

    def setUp(self) -> None:
        if self.window is None:
            self.fail("the window never appeared to Orca; see app.log")

    def test_1_window(self):
        """1. Starts, and the screen reader can read the typing box and the lists"""
        entry = find(self.window, lambda a: a.getState().contains(pyatspi.STATE_EDITABLE))
        self.assertTrue(has_name(entry), "the typing box has no name")
        for n in range(1, 4):
            step(f"Tab, number {n}", lambda: xdo("key", "Tab"), 1.5, self.window)
        lists = {name: list_after_label(self.window, name) for name in ("Windows", "Messages", "People")}
        if os.environ.get("WINDOW_TABS") == "1":
            lists["Windows"] = find(
                self.window, lambda acc: acc.getRoleName() == "page tab list" and acc.name == "Windows"
            )
        hidden = [name for name, acc in lists.items() if acc is None or not on_show(acc)]
        self.assertEqual(hidden, [], "these lists are not on show")
        unnamed = [name for name, acc in lists.items() if not has_name(acc)]
        if unnamed:
            self.fail(
                "The screen reader says only 'table' for these lists, with no name: " + ", ".join(unnamed)
            )

    def test_2_spoken(self):
        """2. Messages are spoken, with no false speech errors"""
        heard = wait_for(lambda: "Friend: Hello Tester, this is Friend." in read_from(PRESENTED))
        self.assertTrue(heard, "the program never asked the screen reader to say the friend's message")
        errors = [text for text in self.messages() if text.startswith("Speech error")]
        self.assertEqual(errors, [], "'Speech error' lines in the message list")

    def test_3_sound(self):
        """3. A sound plays when a message comes in"""
        calls = read_from(os.path.join(OUT, "calls.log"))
        if "paplay" not in calls and "aplay" not in calls:
            self.skipTest("real sound was on: listen for it")
        self.assertIn("message.wav", calls)

    def test_4_send(self):
        """4. Connects, joins #test, and sends a message"""
        tabs = os.environ.get("WINDOW_TABS") == "1"
        keys = ["alt+n", "alt+t"] if tabs else ["alt+n", "End"]
        step(
            "Alt+N then Alt+T: return to typing" if tabs else "Alt+N then End: choose #test",
            lambda: [xdo("key", k) for k in keys],
            2,
            self.window,
        )
        entry = find(self.window, lambda a: a.getState().contains(pyatspi.STATE_EDITABLE))
        if os.environ.get("WINDOW_TABS") == "1":
            focused = find(self.window, lambda a: a.getState().contains(pyatspi.STATE_FOCUSED))
            self.assertIsNotNone(focused, "Alt+T did not put focus on the typing box")
            self.assertTrue(
                focused.getState().contains(pyatspi.STATE_EDITABLE), "Alt+T focused the wrong control"
            )
        else:
            step("Back to the typing box", lambda: entry.queryComponent().grabFocus(), 1.5, self.window)
        step("Send 'Hello Friend, this is Tester.'", lambda: type_line("Hello Friend, this is Tester."), 3)
        self.assertIn("Hello Friend, this is Tester.", read_from(os.path.join(OUT, "bot.log")))

    def test_5_soundsfolder(self):
        """5. /soundsfolder opens the sounds folder"""
        step("/soundsfolder", lambda: type_line("/soundsfolder"), 2, self.window)
        calls = read_from(os.path.join(OUT, "calls.log"))
        if "xdg-open" not in calls:
            self.skipTest("the real file manager was used: look for the folder")
        self.assertRegex(calls, r"xdg-open .*sounds")

    def test_6_not_on_linux(self):
        """6. /nowplaying answers, and the Away tab says where going away works on Linux"""
        step("/nowplaying", lambda: type_line("/nowplaying"), 3, self.window)
        said = wait_for(
            lambda: [line for line in read_from(PRESENTED).splitlines() if "playing" in line.lower()]
        )  # since 9.54: "Nothing is playing."
        self.assertTrue(said, "/nowplaying asked the screen reader to say nothing")
        note("/nowplaying said: " + said[-1][:200])
        away = self.open_settings_tab("Away")
        self.assertIsNotNone(away, "no Away tab in settings")
        tab = "\n".join(walk(away, most=40))
        self.assertIn("on Linux, GNOME or an X11 desktop", tab)  # release 9.53: it works there now
        self.assertNotIn("not on Linux yet", tab)

    def test_7_speak_with(self):
        """7. Speech details offers Automatic, Orca, Cthulhu and Speech Dispatcher"""
        page = self.open_settings_tab("Speech details")
        self.assertIsNotNone(page, "no Speech details tab in settings")
        combo = wait_for(
            lambda: find(
                Checklist.settings,
                lambda a: a.getRoleName() == "combo box" and find(a, lambda m: m.name == "Speech Dispatcher"),
            )
        )
        self.assertIsNotNone(combo, "no 'Speak with' choice offering Orca")
        menu = combo.getChildAtIndex(0)
        choices = [menu.getChildAtIndex(i).name for i in range(menu.childCount)]
        note("Speak with offers: " + ", ".join(choices))
        self.assertTrue(any(c.startswith("Automatic") for c in choices))
        self.assertTrue({READER, "Cthulhu", "Speech Dispatcher"}.issubset(choices))

    def test_8_every_control_named(self):
        """8. Every control the screen reader can reach has a name (main window and every settings tab)"""
        found = unnamed_controls(self.window, "Main window")
        tabs, names = self.settings_tabs()
        for index, name in enumerate(names):
            step(f"Settings: {name}", lambda i=index: tabs.querySelection().selectChild(i), 1.5)
            found += unnamed_controls(tabs.getChildAtIndex(index), f"Settings, {name} tab")
        step("Escape closes settings", lambda: xdo("key", "Escape"), 2, self.window)
        note("\n=== Controls with no name for the screen reader to say")
        for line in found or ["(none)"]:
            note("    " + line)
        if found:
            self.fail(f"{len(found)} controls with no name: " + "; ".join(found))

    def messages(self) -> list[str]:
        """The lines in the message list, as Orca would read them."""
        found = list_after_label(self.window, "Messages")
        return [found.getChildAtIndex(i).name or "" for i in range(found.childCount)] if found else []

    # ---- the settings window ----

    def settings_tabs(self):
        if Checklist.settings is None:
            step("/settings", lambda: type_line("/settings"), 3)
            Checklist.settings = find_window("Settings", wait=10)
        tabs = find(Checklist.settings, lambda a: a.getRoleName() == "page tab list")
        names = [tabs.getChildAtIndex(i).name for i in range(tabs.childCount)] if tabs else []
        return tabs, names

    def open_settings_tab(self, name: str):
        tabs, names = self.settings_tabs()
        if name not in names:
            return None
        index = names.index(name)
        step(f"Settings: the {name} tab", lambda: tabs.querySelection().selectChild(index), 2)
        return tabs.getChildAtIndex(index)


class Summary(unittest.TextTestResult):
    """Writes summary.txt: one line for each test."""

    lines: list[str] = []

    def line(self, word: str, test, detail: str = "") -> None:
        name = test.shortDescription() or test.id()
        Summary.lines.append(f"{word}  {name}" + (f": {detail}" if detail else ""))

    def addSuccess(self, test):
        super().addSuccess(test)
        self.line("PASS ", test)

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.line("FAIL ", test, str(err[1]).splitlines()[0][:800])

    def addError(self, test, err):
        super().addError(test, err)
        self.line("ERROR", test, f"{err[0].__name__}: {err[1]}"[:400])

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.line("CHECK", test, reason)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Checklist)
    unittest.TextTestRunner(resultclass=Summary, verbosity=2).run(suite)
    text = ["Simple IRC: the Linux checklist with " + READER + ", summary", "", *Summary.lines, ""]
    text.append("Not tested here: braille, Speech Dispatcher chosen on its own, and key clashes with GNOME.")
    with open(os.path.join(OUT, "summary.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join(text) + "\n")
    note("\n" + "\n".join(text))
