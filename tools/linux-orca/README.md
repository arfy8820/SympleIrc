# The Linux checklist, with Orca, as tests

This folder tests Simple IRC on Linux with Orca, or with Cthulhu when it is available in the test container. Nobody needs a Linux computer for it. The tests press keys the way a person would and check the screen reader's speech requests and the GTK accessibility tree.

It began as the Linux checklist from version 9.19. Issue 25 has the first results, from 16 December 2026, on version 9.49.1.

## The tests

They are in checklist_test.py, and they run in order:

1. The program starts, and the screen reader can read the typing box and the Windows, Messages and People lists.
2. Messages are spoken by the chosen reader, with no "Speech error" lines.
3. A sound plays when a message comes in.
4. It connects to a server, joins #test, and sends a message.
5. /soundsfolder opens the sounds folder.
6. /nowplaying answers, and the Away tab says where going away works on Linux (since 9.53).
7. Speech details offers Automatic, Orca, Cthulhu and Speech Dispatcher.
8. Every control the screen reader can reach has a name, in the main window and on every settings tab. This one finds new unnamed controls without anyone having to think of them.

On version 9.49.5, tests 2 to 7 pass. Tests 1 and 8 fail, for the reason in issue 25: on Linux, Orca says only "table" for seven lists. Three are in the main window: Windows, Messages and People. Four are in settings: Servers, the words to always hide, sound events, and Friends.

It can't test braille, Speech Dispatcher chosen on its own, or key clashes with a real GNOME desktop. Those still need a person on Linux.

To add a test, add a method to the Checklist class, named test_ followed by the next number, with a one-line docstring. That line is its name in the summary.

## What it uses

All of it is local:

- Orca, Cthulhu through AT-SPI, and Speech Dispatcher
- a small IRC server on 127.0.0.1, with a test certificate
- a friend bot in #test
- Simple IRC, with settings in a folder of their own, so nobody's real settings are touched

Nothing connects to a real IRC server. Ubuntu's packages, wxPython, prismatoid, cryptography and python-socks are downloaded once.

wxPython, prismatoid, cryptography and python-socks are installed at the versions pyproject.toml pins: wxPython 4.3.2, prismatoid 0.18.4, cryptography 51.0.1 and python-socks 3.2.2. When pyproject.toml changes a version, change the Dockerfile and run-wsl.sh to match.

## Two ways to run it

- **In WSL, straight on Ubuntu (run-wsl.sh).** Simplest to set up, with no Docker. The test certificate is trusted only by the run, never by the system. Everything else for a run lives in a temporary folder that is deleted afterwards. It also lets the owner listen to Orca directly (see "Listening").
- **In a container (run.sh).** It needs Docker, and leaves nothing behind but the container, which can be deleted. This is the way it was first run and checked, on a Mac.

Either way, the first run builds wxPython from source. That takes 20 to 40 minutes with every processor core busy. Later runs take about two minutes. While this computer's processor still reports errors (PLAN.md, "the rare test crash"), a failed build is probably the processor: run it again.

## For Claude: setting up WSL, once

Show the owner each step and ask before running it, since these change their computer. They need no password: the commands that install things run as root with `-u root`. Don't use sudo, which asks for a password you can't type.

1. In an administrator terminal: `wsl --install -d Ubuntu`. Restart the computer. Ubuntu then asks the owner for a user name and password, once.
2. From the project folder: `wsl -d Ubuntu -u root -- bash tools/linux-orca/run-wsl.sh --setup`. This installs Orca, the test tools, and what wxPython needs to build.

## For Claude: running the tests

From the project folder:

    wsl -d Ubuntu -- bash tools/linux-orca/run-wsl.sh

Or, with Docker, `bash tools/linux-orca/run.sh`. In WSL with Docker installed (`wsl -d Ubuntu -u root -- apt-get install -y docker.io`, then `wsl -d Ubuntu -u root -- usermod -aG docker <their user name>`, then `wsl --shutdown`), use `wsl -d Ubuntu -- bash tools/linux-orca/run.sh`.

To test a built copy instead of the source code, such as the program in an unpacked Linux download (since 9.51), name it after an empty option: `wsl -d Ubuntu -- bash tools/linux-orca/run-wsl.sh "" /path/to/SimpleIRC/SimpleIRC`. With Docker, `bash tools/linux-orca/run.sh --program=/path/to/SimpleIRC/SimpleIRC`. The settings and the test server are the same.

When it ends, read tools/linux-orca/out/summary.txt first. It has one line for each test: PASS, FAIL, or CHECK, where CHECK means a person must listen. Only open out/report.txt for a test that failed, and then Grep it for that step's heading (lines starting with ===). It has what Orca said at every step.

out/reader.log is the chosen reader's debug log and is very large: Grep it, never read it whole. out/presented.log has the speech calls sent to the chosen reader.

Then tell the owner the summary, in plain words.

## Listening

    wsl -d Ubuntu -- bash tools/linux-orca/run-wsl.sh --listen

This opens Orca and Simple IRC on the Windows desktop, through WSLg, connected to the test server with the friend bot. They speak on the computer's speakers. NVDA can't read the Linux window, so turn NVDA's speech off with NVDA+S while listening, and on again after. Close Simple IRC to end. This hasn't been tried yet.

With the container, `--sound` plays Orca and the sounds on the speakers, and `--watch` shows the screen over VNC, on this computer only (vnc://localhost:5901, password simpleirc).

## The files

- checklist_test.py: the tests.
- run-wsl.sh: setup (--setup), the tests, or listening (--listen), straight in WSL.
- run.sh, Dockerfile, harness.sh: the same in a container.
- inner.sh: the session both use. It starts the accessibility bus, Speech Dispatcher, the chosen screen reader, a record of speech requests, the friend bot and Simple IRC, then the tests.
- bot.py: the friend in #test.
- fakebin/record: stands in for paplay, aplay and xdg-open during the tests, writing down what the program asked them to do.
