// Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
// SPDX-License-Identifier: MIT

// JavaScript for Automation. Only contact players that are already running.
ObjC.import("AppKit");

function run(args) {
    const action = args[0];
    const delta = Number(args[1]);
    const players = [
        ["Music", "com.apple.Music"],
        ["Spotify", "com.spotify.client"],
    ];
    let found = [];
    let failure;
    for (const [name, id] of players) {
        if (!running(id)) continue;
        const player = Application(id);
        try {
            found.push({ name, player, state: player.playerState() });
        } catch (error) {
            failure = error;
        }
    }
    if (action === "query") return query(found, failure);
    if (!found.length && failure) throw failure;
    const item = found.find(item => item.state === "playing") || found[0];
    if (!item) return "NONE";
    const { name, player } = item;
    if (!player.running()) return "NONE";
    switch (action) {
        case "pause":
        case "play": player.playpause(); break;
        case "sleep": player.pause(); break;
        case "next": player.nextTrack(); break;
        case "back": player.previousTrack(); break;
        case "shuffle":
        case "shuffle on":
        case "shuffle off":
        case "shuffle status": {
            const setting = name === "Music" ? "shuffleEnabled" : "shuffling";
            const now = player[setting]();
            const wanted = { "shuffle on": true, "shuffle off": false, "shuffle status": now };
            const to = action in wanted ? wanted[action] : !now;
            if (to !== now) player[setting] = to;
            const after = player[setting]();
            return row(after === to ? "SH" : "SX", name, after ? "True" : "False");
        }
        case "repeat":
            if (name === "Music") {
                const modes = ["off", "all", "one"];
                const at = modes.indexOf(player.songRepeat());
                const mode = (at + 1) % modes.length;
                player.songRepeat = modes[mode];
                const after = modes.indexOf(player.songRepeat());
                return row(after === mode ? "RP" : "RX", name, ["None", "List", "Track"][after] || "");
            }
            {
                const to = !player.repeating();
                player.repeating = to;
                const after = player.repeating();
                return row(after === to ? "RP" : "RX", name, after ? "List" : "None");
            }
        case "where":
        case "forward":
        case "rewind": {
            if (item.state === "stopped") return row("U", name);
            const duration = player.currentTrack().duration() / (name === "Spotify" ? 1000 : 1);
            let position = player.playerPosition();
            if (delta) {
                if (!(duration > 0)) return row("U", name);
                player.playerPosition = Math.max(0, Math.min(duration, position + delta));
                position = player.playerPosition();
            }
            return row("TL", name, status(item.state), Math.floor(position), Math.floor(duration));
        }
        default: throw Error("Unknown media action");
    }
    return readTrack(item);
}

function status(state) {
    return state.charAt(0).toUpperCase() + state.slice(1);
}

function row(...values) {
    return values.map(value => String(value == null ? "" : value).replace(/[\x00-\x1f\x7f-\x9f\u2028\u2029]/g, " ")).join("\t");
}

function readTrack({ name, player }) {
    if (!player.running()) return "";
    const state = player.playerState();
    if (state === "stopped") return "";
    const track = player.currentTrack();
    // Spotify says where the song is, as spotify:track:...; the empty place is the site.
    let link = "";
    if (name === "Spotify") {
        try { link = track.spotifyUrl(); } catch (error) { link = ""; }
    }
    return row("S", name, status(state), track.name(), track.artist(), track.album(), "", link);
}

function running(id) {
    return Number($.NSRunningApplication.runningApplicationsWithBundleIdentifier(id).count) > 0;
}

function query(players, failure) {
    let rows = [];
    for (const player of players) {
        try {
            const track = readTrack(player);
            if (track) rows.push(track);
        } catch (error) {
            failure = error;
        }
    }
    if (rows.some(line => line.split("\t")[2] === "Playing")) {
        return rows.join("\n");
    }
    if (running("org.videolan.vlc")) {
        try {
            const vlc = Application("org.videolan.vlc");
            if (vlc.playing()) {
                const title = vlc.nameOfCurrentItem();
                if (title) return [...rows, row("S", "VLC", "Playing", title, "", "")].join("\n");
            }
        } catch (error) {
            failure = error;
        }
    }
    try {
        const track = browserTrack();
        if (track) rows.push(track);
    } catch (error) {
        failure = error;
    }
    if (!rows.length && failure) throw failure;
    return rows.join("\n");
}

// The same allowlist is checked before contacting a tab and again inside it,
// in case the tab navigated between reading its URL and executing the probe.
function siteFor(url) {
    const match = /^https:\/\/([^/?#]+)(?:[/?#]|$)/i.exec(url || "");
    if (!match) return "";
    const host = match[1].toLowerCase();
    const is = domain => host === domain || host.endsWith("." + domain);
    if (host === "music.youtube.com") return "YouTube Music";
    if (is("youtube.com")) return "YouTube";
    if (is("deezer.com")) return "Deezer";
    if (/^music\.amazon\.(com|ca|co\.uk|de|fr|it|es|co\.jp|in|com\.au|com\.br|com\.mx|nl)$/.test(host)) {
        return "Amazon Music";
    }
    if (is("soundcloud.com")) return "SoundCloud";
    if (is("bandcamp.com")) return "Bandcamp";
    if (is("twitch.tv")) return "Twitch";
    if (host === "open.spotify.com") return "Spotify";
    if (is("tidal.com")) return "Tidal";
    if (host === "music.apple.com") return "Apple Music";
    if (is("vimeo.com")) return "Vimeo";
    return "";
}

function readPage(siteFor) {
    const site = siteFor(location.href);
    if (!site) return "";
    const session = navigator.mediaSession;
    const media = [...document.querySelectorAll("audio, video")];
    const playing = media.some(item => !item.paused && !item.ended && item.readyState >= 2);
    if (!playing && (media.length || !session || session.playbackState !== "playing")) return "";
    const metadata = session && session.metadata;
    const title = ((metadata && metadata.title) || document.title || "")
        .replace(/\s+[-|–]\s+(YouTube Music|YouTube|Deezer|Amazon Music|SoundCloud|Twitch|Spotify|TIDAL|Apple Music|Vimeo)$/i, "")
        .trim();
    if (!title || title.toLowerCase() === site.toLowerCase()) return "";
    return JSON.stringify({
        title,
        site,
        artist: (metadata && metadata.artist) || "",
        album: (metadata && metadata.album) || "",
        link: location.href,
    });
}

function browserTrack() {
    const browsers = [
        ["Safari", "com.apple.Safari"],
        ["Chrome", "com.google.Chrome"],
        ["Edge", "com.microsoft.edgemac"],
        ["Brave", "com.brave.Browser"],
        ["Vivaldi", "com.vivaldi.Vivaldi"],
        ["Opera", "com.operasoftware.Opera"],
    ];
    const probe = "(" + readPage.toString() + ")(" + siteFor.toString() + ")";
    let failure;
    for (const [name, id] of browsers) {
        if (!running(id)) continue;
        const browser = Application(id);
        try {
            for (const window of browser.windows().slice(0, 4)) {
                if (name !== "Safari" && typeof window.mode === "function" && window.mode() === "incognito") {
                    continue;
                }
                const active = name === "Safari" ? window.currentTab() : window.activeTab();
                const tabs = [active, ...window.tabs().slice(0, 20)];
                for (const tab of tabs) {
                    if (!siteFor(tab.url())) continue;
                    const payload = name === "Safari"
                        ? browser.doJavaScript(probe, { in: tab })
                        : tab.execute({ javascript: probe });
                    if (!payload) continue;
                    const track = JSON.parse(payload);
                    return row("S", name, "Playing", track.title, track.artist, track.album, track.site, track.link);
                }
            }
        } catch (error) {
            failure = error;
        }
    }
    if (failure) {
        throw Error("Browser playback needs macOS Automation permission and Allow JavaScript from Apple Events. "
            + String(failure));
    }
    return "";
}
