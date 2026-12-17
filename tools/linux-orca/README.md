# The Linux checklist, with Orca, in a container

This folder runs the Linux checklist from version 9.19 on a Windows or Mac computer, inside a Linux container. Nobody needs a Linux computer for it. It starts Simple IRC from this folder's code, with the Orca screen reader running, and works through the checklist the way a person would, pressing keys and reading what Orca says.

It was first run by hand on 16 December 2026, on version 9.49.1, and those results are in issue 25.

## What it checks

1. The program starts, and Orca can read the window: the typing box, and the Windows, Messages and People lists have names.
2. Messages are spoken by Orca, with no "Speech error" lines, and the Speech details tab offers Automatic, Orca and Speech Dispatcher.
3. A sound plays when a message comes in.
4. It connects to a server, joins a channel, and sends a message.
5. /soundsfolder opens the sounds folder.
6. /nowplaying says it is not available, and the Away tab says idle away is not on Linux yet.

It can't check braille, Speech Dispatcher chosen on its own, or key clashes with a real GNOME desktop. Those still need a person on Linux.

## What it uses

Everything runs inside the container, which is deleted when it stops:

- Ubuntu 26.04, Orca, Speech Dispatcher and a virtual screen
- a small IRC server on the container's own address, with a test certificate
- a friend bot in #test

Nothing connects to a real IRC server. The only downloads are Ubuntu's packages, wxPython and prismatoid, when the container is built.

wxPython and prismatoid are installed at the same versions pyproject.toml pins: wxPython 4.3.2 and prismatoid 0.18.4. When pyproject.toml changes either version, change the Dockerfile to match.

## For Claude: setting it up on Windows, once

Please show Lisa each step and ask before running it. Steps 1 and 2 change her computer.

1. Install WSL with Ubuntu, in an administrator terminal: `wsl --install -d Ubuntu`. Then restart the computer, and choose a user name and password for Ubuntu when it asks.
2. Install Docker inside Ubuntu, without Docker Desktop:
   `wsl -d Ubuntu -- sudo apt-get update`
   `wsl -d Ubuntu -- sudo apt-get install -y docker.io`
   `wsl -d Ubuntu -- sudo usermod -aG docker $USER`
   Then `wsl --shutdown`, so the new group takes effect.
3. Check it works: `wsl -d Ubuntu -- docker run --rm hello-world`

Docker Desktop also works instead of step 2. Run the command below from Git Bash.

## For Claude: running it

From the project folder:

    wsl -d Ubuntu --cd "%CD%" -- bash tools/linux-orca/run.sh

The first run builds wxPython from source, which takes 20 to 40 minutes with every processor core busy. Later runs take about two minutes. While this computer's processor still reports errors (PLAN.md, "the rare test crash"), a failed build is probably the processor: run it again.

When it ends, read tools/linux-orca/out/summary.txt first. It has one line for each checklist item: PASS, FAIL, or CHECK, where CHECK means a person must listen. Only open out/report.txt for an item that failed, and then Grep it for that step's heading (lines starting with ===). It has what Orca said at every step. out/orca.log is Orca's whole debug log and is very large: Grep it, never read it whole.

Then tell Lisa the summary, in plain words.

## Listening and watching

- `--sound` plays Orca's voice and the program's sounds on this computer. In WSL it uses WSLg's sound server, so nothing else is needed. This hasn't been tried in WSL yet.
- `--watch` shows the container's screen over VNC, on this computer only (vnc://localhost:5901, password simpleirc). The program stays open afterwards to try by hand. `docker stop simpleirc-orca` ends it.

With `--sound`, Lisa can hear Orca herself. NVDA can't read the container's screen, so turning NVDA's speech off with NVDA+S while listening stops the two talking over each other.

## The files

- Dockerfile: the container.
- run.sh: builds the container and runs the checklist.
- harness.sh: inside the container, as root, it makes the test certificate, then starts the IRC server, the virtual screen and VNC.
- inner.sh: inside the desktop session, it starts the accessibility bus, Orca with its debug log, Speech Dispatcher, the friend bot and Simple IRC, then drive.py.
- drive.py: presses the keys and writes summary.txt and report.txt.
- bot.py: the friend in #test.
- fakebin/record: without `--sound`, stands in for paplay, aplay and xdg-open, writing down what the program asked them to do.
