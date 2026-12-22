# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.55: /volume and /wifi on Linux (linux_volume_wifi.py), with pretend
wpctl, pactl and nmcli, so it is tested on every system."""

import sys
import unittest
from unittest import mock

import support  # throwaway settings folder, and a pretend volume

from simple_irc.ui import battery_volume, linux_volume_wifi, pc_flip_wifi
from simple_irc.ui.linux_volume_wifi import Volume, fields, wifi, wifi_text


class FakeTools:
    """wpctl or pactl, remembering the volume and what was run."""

    def __init__(self, tool, level=40, muted=False):
        self.tool, self.level, self.muted = tool, level, muted
        self.ran = []

    def find(self, name):
        return f"/usr/bin/{name}" if name == self.tool else None

    def __call__(self, arguments):
        self.ran.append(list(arguments))
        name, verb, *rest = arguments
        if name == "wpctl":
            if verb == "get-volume":
                return f"Volume: {self.level / 100:.2f}{' [MUTED]' if self.muted else ''}\n"
            if verb == "set-volume":
                self.level = round(float(rest[1]) * 100)
            elif verb == "set-mute":
                self.muted = rest[1] == "1"
            return ""
        if verb == "get-sink-volume":
            return (
                f"Volume: front-left: 26214 /  {self.level}% / -23.88 dB,   "
                f"front-right: 26214 /  {self.level}% / -23.88 dB\n        balance 0.00\n"
            )
        if verb == "get-sink-mute":
            return f"Mute: {'yes' if self.muted else 'no'}\n"
        if verb == "set-sink-volume":
            self.level = int(rest[1].rstrip("%"))
        elif verb == "set-sink-mute":
            self.muted = rest[1] == "1"
        return ""


class VolumeTests(unittest.TestCase):
    def test_both_tools(self):
        for tool in ("wpctl", "pactl"):
            with self.subTest(tool=tool):
                tools = FakeTools(tool)
                with Volume(run=tools, find=tools.find) as sound:
                    self.assertEqual((sound.level, sound.muted), (40, False))
                    sound.level = 55
                    self.assertEqual(sound.level, 55)
                    sound.level = 140
                    self.assertEqual(sound.level, 100, "never past 100 from here")
                    sound.muted = True
                    self.assertTrue(sound.muted)
                    sound.muted = False
                    self.assertFalse(sound.muted)

    def test_pipewire_first(self):
        def both(name):
            return f"/usr/bin/{name}"

        self.assertEqual(Volume(run=FakeTools("wpctl"), find=both).tool, "wpctl")

    def test_neither_tool(self):
        with self.assertRaises(OSError) as caught:
            Volume(find=lambda name: None)
        self.assertIn("wpctl (PipeWire) or pactl (PulseAudio)", str(caught.exception))

    def test_the_default_speakers_are_used(self):
        tools = FakeTools("wpctl")
        Volume(run=tools, find=tools.find).level = 30
        self.assertEqual(tools.ran[-1], ["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "0.30"])
        tools = FakeTools("pactl")
        Volume(run=tools, find=tools.find).muted = True
        self.assertEqual(tools.ran[-1], ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1"])

    def test_no_sound_system_running(self):
        def refused(arguments):
            raise OSError("Connection failure: Connection refused")

        with self.assertRaises(OSError) as caught:
            _ = Volume(run=refused, find=lambda name: "/usr/bin/pactl").level
        self.assertEqual(str(caught.exception), linux_volume_wifi.NOT_RUNNING)

    def test_an_odd_answer_is_a_problem_said(self):
        with self.assertRaises(OSError):
            _ = Volume(run=lambda arguments: "nothing", find=lambda name: "/usr/bin/wpctl").level

    def test_volume_command_uses_it_on_linux(self):
        tools = FakeTools("pactl", level=40)
        frame = mock.Mock()
        with (
            mock.patch.object(battery_volume.sys, "platform", "linux"),
            mock.patch.object(battery_volume, "Volume", support.REAL_VOLUME),  # the fakes below stand in
            mock.patch.object(linux_volume_wifi, "Volume", lambda: Volume(run=tools, find=tools.find)),
        ):
            battery_volume.volume(frame, "up")
        frame.review.speak_now.assert_called_with("The computer's volume is 50.")

    def test_a_missing_tool_is_said(self):
        frame = mock.Mock()
        with (
            mock.patch.object(battery_volume.sys, "platform", "linux"),
            mock.patch.object(battery_volume, "Volume", support.REAL_VOLUME),  # the fakes below stand in
            mock.patch.object(linux_volume_wifi.shutil, "which", return_value=None),
        ):
            battery_volume.volume(frame, "")
        said = frame.review.speak_now.call_args.args[0]
        self.assertTrue(said.startswith("Could not reach the computer's volume: it needs wpctl"), said)


class WifiTests(unittest.TestCase):
    def test_connected(self):
        output = "no:Neighbours:40\nyes:Home Net:72\nno:Cafe:20\n"
        self.assertEqual(wifi_text(output), "Connected to Home Net, signal 72 percent.")

    def test_a_colon_in_the_name(self):
        self.assertEqual(fields(r"yes:My\:Net:61"), ["yes", "My:Net", "61"])
        self.assertEqual(wifi_text("yes:My\\:Net:61\n"), "Connected to My:Net, signal 61 percent.")

    def test_a_hidden_network(self):
        self.assertEqual(
            wifi_text("yes::50\n"),
            "Connected to a Wi-Fi network that does not say its name, signal 50 percent.",
        )

    def test_not_connected(self):
        for output in ("", "no:Neighbours:40\n"):
            self.assertEqual(
                wifi_text(output), "You are not on Wi-Fi: this computer has no Wi-Fi, or it is not connected."
            )

    def test_it_never_scans(self):
        ran = []
        wifi(run=lambda arguments: ran.append(list(arguments)) or "", find=lambda name: "/usr/bin/nmcli")
        self.assertEqual(ran[0][-2:], ["--rescan", "no"])

    def test_no_networkmanager(self):
        with self.assertRaises(OSError) as caught:
            wifi(find=lambda name: None)
        self.assertIn("nmcli (NetworkManager)", str(caught.exception))

    def test_wifi_command_uses_it_on_linux(self):
        frame = mock.Mock()
        with (
            mock.patch.object(pc_flip_wifi.sys, "platform", "linux"),
            mock.patch.object(
                linux_volume_wifi, "wifi", return_value="Connected to Home Net, signal 72 percent."
            ),
        ):
            pc_flip_wifi.wifi(frame)
        frame.review.speak_now.assert_called_with(
            "Connected to Home Net, signal 72 percent.", as_written=True
        )
        with (
            mock.patch.object(pc_flip_wifi.sys, "platform", "linux"),
            mock.patch.object(linux_volume_wifi, "wifi", side_effect=OSError("it needs nmcli")),
        ):
            pc_flip_wifi.wifi(frame)
        frame.review.speak_now.assert_called_with("Could not ask about the Wi-Fi: it needs nmcli")


@unittest.skipUnless(sys.platform == "linux", "needs Linux")
class RealToolsTests(unittest.TestCase):
    def test_a_tool_that_is_not_there(self):
        with self.assertRaises(OSError) as caught:
            linux_volume_wifi.run(["simple-irc-no-such-tool"])
        self.assertIn("is not installed", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
