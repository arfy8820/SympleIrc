"""Start the client with python main.py from the project folder.
The standalone Windows and Mac builds use this entry point too.

With --check, nothing opens: it only checks that everything the program needs
can be loaded (wxPython, the speech library, secure connections), and exits
with 0 if so. build_exe.py uses it to test the built SimpleIRC.exe."""

import sys

import wx

from simple_irc.network.tls import client_context
from simple_irc.settings.log import setup_logging
from simple_irc.settings.paths import keep_to_yourself
from simple_irc.settings.settings_store import is_first_run
from simple_irc.ui import first_run, speech
from simple_irc.ui.main_window import MainFrame


def self_check() -> int:
    """0 if wxPython, the speech library and secure connections all load; else 1."""
    _app = wx.App()
    speech.initialise()
    if speech.PRISM_CONTEXT is None:
        if sys.stderr:  # None in the windowed exe
            print("The speech library did not load: " + speech.SPEAK_ERROR, file=sys.stderr)
        return 1
    client_context()
    return 0


class SimpleIRCApp(wx.App):
    def MacReopenApp(self) -> None:  # noqa: N802 (wxPython's name)
        frame = self.GetTopWindow()
        if isinstance(frame, MainFrame):
            frame.alerts.bring_back()


def main() -> None:
    if "--check" in sys.argv[1:]:
        sys.exit(self_check())
    keep_to_yourself()  # before anything is written there
    setup_logging()
    app = SimpleIRCApp()
    if sys.platform == "linux":
        from simple_irc.ui import linux_accessibility

        linux_accessibility.start(app)  # names for Orca, before any window is made
    if sys.platform != "darwin":
        speech.initialise()
    if is_first_run():
        first_run.welcome()  # asks for your nickname, before anything connects
    frame = MainFrame()
    app.SetTopWindow(frame)
    frame.Show()
    app.MainLoop()


if __name__ == "__main__":
    main()
