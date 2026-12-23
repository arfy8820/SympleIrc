# THE COMPUTER, A COIN, AND THE WI-FI

/pc says how long the computer has been on since it last started, how much
of its memory is used, and how much space is free on the system drive: "On for 3 days and 4 hours, since it last started. Memory 62 percent
used, of 16 GB. Drive C has 120 GB free, of 476 GB."

/pcuptime says only how long it has been on: "The computer has been on for
3 days and 4 hours."

/flip tosses a coin and says heads or tails, just to you. /flip send sends
it to the channel, as /roll send does: "flipped a coin: heads".

/wifi says which Wi-Fi network you are on and how strong its signal is:
"Connected to HomeNet, signal 84 percent." On a cable, or with no Wi-Fi,
it says you are not on Wi-Fi. Newer Windows only tells programs the network
with location turned on for apps; if it is off, /wifi says where to turn
it on. On macOS, /wifi reports signal in dBm. macOS may withhold the network name.
On Linux (9.55), /wifi asks NetworkManager, which most desktops use, and says
the signal in percent; without NetworkManager it says so. It only asks: it
never searches for networks or changes anything.
