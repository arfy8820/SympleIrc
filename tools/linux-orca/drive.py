"""Works through the Linux checklist from release 9.19 inside the container, the way a
person with Orca would, and writes what happened.

out/summary.txt has one line for each checklist item. out/report.txt has every step:
what Orca said (taken from Orca's own debug log), what had focus, and the accessibility
tree Orca reads from. Run by inner.sh with the system python3, which has pyatspi.
"""

import contextlib
import os
import subprocess
import time

import pyatspi

OUT = "/out"
ORCA_LOG = f"{OUT}/orca.log"
report = open(f"{OUT}/report.txt", "w", buffering=1)  # noqa: SIM115 (open for the whole run)
summary: list[str] = []


def say(text: str = "") -> None:
    report.write(text + "\n")


def result(item: str, passed: bool | None, detail: str) -> None:
    """One line of the summary: PASS, FAIL, or CHECK (a person must listen)."""
    word = "CHECK" if passed is None else "PASS" if passed else "FAIL"
    summary.append(f"{word}  {item}: {detail}")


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
    """The lines of Orca's debug log that are speech or braille output."""
    return [line.strip() for line in text.splitlines() if "SPEECH OUTPUT" in line or "BRAILLE LINE" in line]


def xdo(*args: str) -> str:
    return subprocess.run(["xdotool", *args], capture_output=True, text=True).stdout.strip()


def desktop_apps() -> list:
    desktop = pyatspi.Registry.getDesktop(0)
    return [desktop.getChildAtIndex(i) for i in range(desktop.childCount)]


def find_window(prefix: str, wait: float = 30) -> tuple:
    end = time.time() + wait
    while time.time() < end:
        for app in desktop_apps():
            with contextlib.suppress(Exception):
                for i in range(app.childCount):
                    window = app.getChildAtIndex(i)
                    if window is not None and (window.name or "").startswith(prefix):
                        return app, window
        time.sleep(0.5)
    return None, None


def describe(acc) -> str:
    try:
        name = acc.name or ""
        role = acc.getRoleName()
        states = acc.getState().getStates()
        flags = [
            pyatspi.stateToString(s) for s in states if s in (pyatspi.STATE_FOCUSED, pyatspi.STATE_SELECTED)
        ]
        text = ""
        with contextlib.suppress(NotImplementedError):
            itext = acc.queryText()
            if itext.characterCount and role in ("text", "entry", "label"):
                text = " text=" + repr(itext.getText(0, min(itext.characterCount, 120)))
        return f"{role} {name!r}{text}{' [' + ','.join(flags) + ']' if flags else ''}"
    except Exception as error:
        return f"(unreadable: {error})"


def walk(acc, depth: int = 0, lines: list[str] | None = None, most: int = 25) -> list[str]:
    lines = [] if lines is None else lines
    if acc is None or depth > 14:
        return lines
    lines.append("  " * depth + describe(acc))
    try:
        count = acc.childCount
    except Exception:
        return lines
    for i in range(min(count, most)):
        walk(acc.getChildAtIndex(i), depth + 1, lines, most)
    if count > most:
        lines.append("  " * (depth + 1) + f"... {count - most} more")
    return lines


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


def focused(window):
    return find(window, lambda a: a.getState().contains(pyatspi.STATE_FOCUSED))


def list_after_label(window, label: str):
    """The list (a table, on GTK) that follows the label starting with label."""
    found = find(window, lambda a: a.getRoleName() == "label" and (a.name or "").startswith(label))
    if found is None:
        return None
    parent = found.parent
    start = found.getIndexInParent()
    for i in range(start + 1, min(start + 3, parent.childCount)):
        hit = find(parent.getChildAtIndex(i), lambda a: a.getRoleName() in ("table", "list", "tree table"))
        if hit is not None:
            return hit
    return None


def has_name(acc) -> bool:
    """Whether Orca has a name to say for acc: its own, or a label linked to it."""
    if acc is None:
        return False
    if acc.name:
        return True
    with contextlib.suppress(Exception):
        for relation in acc.getRelationSet():
            if relation.getRelationType() == pyatspi.RELATION_LABELLED_BY:
                return True
    return False


def step(title: str, action, wait: float = 2.0, window=None) -> list[str]:
    say(f"\n=== {title}")
    start = log_size(ORCA_LOG)
    action()
    time.sleep(wait)
    lines = spoken(read_from(ORCA_LOG, start))
    say("Orca said:" if lines else "Orca said: (nothing in its log yet; it writes in batches)")
    for line in lines[:30]:
        say("    " + line[:300])
    if window is not None:
        now = focused(window)
        say("Focus: " + (describe(now) if now is not None else "(none found)"))
    return lines


def type_line(text: str) -> None:
    xdo("type", "--delay", "40", text)
    xdo("key", "Return")


def main() -> None:
    say("Simple IRC: the Linux checklist from release 9.19, run in a container.")
    say("Orca: " + read_from(f"{OUT}/orca-version.txt").strip())

    # ---- 1. The program starts, and Orca reads the window ----
    app, window = find_window("Simple IRC Client", wait=60)
    if window is None:
        result("1. Starts, Orca reads it", False, "the window never appeared to Orca; see out/app.log")
        return
    say(f"Program on the accessibility bus: {app.name!r}; window: {window.name!r}")
    xid = xdo("search", "--sync", "--limit", "1", "--name", "Simple IRC Client")
    step("Bring the window to the front", lambda: xdo("windowactivate", "--sync", xid), wait=3, window=window)
    time.sleep(12)  # connecting, joining #test, and the friend's two messages
    say("\n=== The main window, as Orca sees it")
    for line in walk(window):
        say(line)

    entry = find(
        window,
        lambda a: a.getRoleName() in ("text", "entry") and a.getState().contains(pyatspi.STATE_EDITABLE),
    )
    lists = {name: list_after_label(window, name) for name in ("Windows", "Messages", "People")}
    named = [name for name, acc in lists.items() if has_name(acc)]
    unnamed = [name for name, acc in lists.items() if not has_name(acc)]
    for n in range(1, 6):
        step(f"Tab, number {n}", lambda: xdo("key", "Tab"), wait=1.5, window=window)
    result(
        "1. Starts, Orca reads it",
        bool(entry is not None and has_name(entry) and not unnamed),
        f"typing box {'has' if has_name(entry) else 'has NO'} name; lists with a name: {named or 'none'}; "
        f"without: {unnamed or 'none'}",
    )

    # ---- 4. Send a message, in #test ----
    step(
        "Alt+N, then End: choose #test",
        lambda: (xdo("key", "alt+n"), time.sleep(0.5), xdo("key", "End")),
        2,
        window,
    )
    if entry is not None:
        step("Back to the typing box", lambda: entry.queryComponent().grabFocus(), wait=1.5, window=window)
    step(
        "Send 'Hello Friend, this is Tester.'", lambda: type_line("Hello Friend, this is Tester."), 3, window
    )

    # ---- 5 and 6 ----
    step("/soundsfolder", lambda: type_line("/soundsfolder"), wait=2, window=window)
    step("/nowplaying", lambda: type_line("/nowplaying"), wait=2, window=window)

    messages = lists["Messages"]
    texts: list[str] = []
    if messages is not None:
        texts = [messages.getChildAtIndex(i).name or "" for i in range(messages.childCount)]
        say("\n=== The message list")
        for text in texts[-15:]:
            say("    " + text)

    # ---- 2 and 6: the settings window ----
    step("/settings", lambda: type_line("/settings"), wait=3)
    _, dialog = find_window("Settings", wait=10)
    choices: list[str] = []
    away_text = ""
    if dialog is not None:
        tabs = find(dialog, lambda a: a.getRoleName() == "page tab list")
        names = [tabs.getChildAtIndex(i).name for i in range(tabs.childCount)] if tabs is not None else []
        say("Settings tabs: " + ", ".join(names))
        for wanted in ("Speech details", "Away"):
            if wanted in names:
                index = names.index(wanted)
                step(f"Settings: {wanted}", lambda i=index: tabs.querySelection().selectChild(i), 2, dialog)
                page_lines = walk(tabs.getChildAtIndex(index), most=40)
                for line in page_lines:
                    say(line)
                if wanted == "Away":
                    away_text = "\n".join(page_lines)
        speak_with = find(
            dialog,
            lambda a: (
                a.getRoleName() == "combo box" and find(a, lambda m: (m.name or "") == "Speech Dispatcher")
            ),
        )
        if speak_with is not None:
            menu = speak_with.getChildAtIndex(0)
            choices = [menu.getChildAtIndex(i).name for i in range(menu.childCount)]
        step("Escape closes settings", lambda: xdo("key", "Escape"), wait=2, window=window)

    time.sleep(3)  # Orca writes its log in batches
    orca = read_from(ORCA_LOG)
    calls = read_from(f"{OUT}/calls.log")
    bot = read_from(f"{OUT}/bot.log")
    errors = sum(1 for text in texts if text.startswith("Speech error"))
    heard = "Friend: Hello Tester, this is Friend." in orca
    result(
        "2. Messages spoken",
        heard and errors == 0 and len(choices) >= 3,
        f"Orca {'spoke' if heard else 'did NOT speak'} the friend's message; "
        f"{errors} 'Speech error' lines in the list; Speak with offers: {choices or 'not found'}",
    )
    if "paplay" in calls or "aplay" in calls:
        result(
            "3. Sound for a message", "message.wav" in calls, "played: " + calls.count("paplay") * "paplay "
        )
    else:
        result("3. Sound for a message", None, "real sound was on (--sound): listen for it")
    result(
        "4. Connect, join, send", "Hello Friend, this is Tester." in bot, "the friend bot's log: out/bot.log"
    )
    result(
        "5. /soundsfolder",
        "xdg-open" in calls and "sounds" in calls,
        "the file opener was asked to open the folder",
    )
    nowplaying = [line for line in spoken(orca) if "Now playing" in line or "now playing" in line]
    result(
        "6. /nowplaying and the Away tab",
        bool(nowplaying) and "not on Linux yet" in away_text,
        f"/nowplaying said: {nowplaying[-1][:120] if nowplaying else 'nothing'}; "
        f"Away tab {'says' if 'not on Linux yet' in away_text else 'does NOT say'} 'not on Linux yet'",
    )


try:
    main()
finally:
    lines = ["Simple IRC: the Linux checklist (release 9.19), summary", "", *summary]
    lines += [
        "",
        "Not checked here: braille, Speech Dispatcher chosen on its own, and key clashes with GNOME.",
    ]
    with open(f"{OUT}/summary.txt", "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    say("\n" + "\n".join(lines))
