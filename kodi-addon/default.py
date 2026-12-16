# -*- coding: utf-8 -*-
# Kodi 18 / Python 2.7 compatible Moonlight S805 launcher.
import os
import subprocess
import xbmc
import xbmcaddon
import xbmcgui

ADDON = xbmcaddon.Addon()
DIALOG = xbmcgui.Dialog()
BIN = "/storage/.kodi/addons/script.moonlight.s805/bin/moonlight"
LOG = "/storage/.kodi/temp/moonlight-s805.log"
MAPPING = os.path.join(os.path.dirname(__file__), "resources", "gamecontrollerdb.txt")

def setting(key, prompt):
    value = ADDON.getSetting(key)
    if not value:
        value = DIALOG.input(prompt)
        if value:
            ADDON.setSetting(key, value)
    return value

def run(args):
    if not os.path.isfile(BIN):
        DIALOG.ok("Moonlight S805", "The Moonlight client binary is not installed yet.")
        return ""
    try:
        env = os.environ.copy()
        addon_lib = os.path.join(os.path.dirname(BIN), "lib")
        old_lib_path = env.get("LD_LIBRARY_PATH", "")
        env["LD_LIBRARY_PATH"] = addon_lib + (os.pathsep + old_lib_path if old_lib_path else "")
        proc = subprocess.Popen([BIN] + args, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, env=env)
        output = proc.communicate()[0]
        try:
            output = output.decode("utf-8", "replace")
        except Exception:
            pass
        try:
            f = open(LOG, "w")
            f.write(output.encode("utf-8") if isinstance(output, unicode) else output)
            f.close()
        except Exception:
            pass
        return output
    except Exception as exc:
        DIALOG.ok("Moonlight S805", str(exc))
        return ""

def host_args(host):
    return ["-platform", "aml", host]

def main():
    host = setting("host", "Enter your gaming PC IP address")
    if not host:
        return
    choice = DIALOG.select("Moonlight - " + host,
                           ["Pair with PC", "List games", "Stream a game"])
    if choice < 0:
        return
    base = host_args(host)
    if choice == 0:
        output = run(["pair"] + base)
        pin = ""
        for line in output.splitlines():
            if "PIN" in line:
                pin = line.strip()
                break
        if pin:
            DIALOG.ok("Enter this PIN on your PC", pin)
        elif "Succesfully paired" in output:
            DIALOG.ok("Moonlight", "Pairing successful.")
        else:
            DIALOG.ok("Moonlight pairing", output[-1200:] or "Pairing failed. See the log.")
        return
    if choice == 1:
        output = run(["list"] + base)
        DIALOG.textviewer("Available games", output or "No game list returned. See the log.")
        return
    output = run(["list"] + base)
    apps = []
    for line in output.splitlines():
        parts = line.split(". ", 1)
        if len(parts) == 2 and parts[0].isdigit():
            apps.append(parts[1].strip())
    if not apps:
        DIALOG.ok("Moonlight", "No games found. Pair with the PC first.")
        return
    selected = DIALOG.select("Choose a game", apps)
    if selected < 0:
        return
    app = apps[selected]
    quality = DIALOG.select("Streaming quality",
                            ["720p / 60 FPS / 10 Mbps",
                             "720p / 30 FPS / 6 Mbps",
                             "1080p / 30 FPS / 12 Mbps"])
    if quality < 0:
        return
    profiles = [
        ["-720", "-fps", "60", "-bitrate", "10000"],
        ["-720", "-fps", "30", "-bitrate", "6000"],
        ["-1080", "-fps", "30", "-bitrate", "12000"]
    ]
    DIALOG.ok("Moonlight", "Starting " + app + ". Kodi will be unavailable during streaming.")
    input_args = ["-mapping", MAPPING] if os.path.isfile(MAPPING) else ["-viewonly"]
    run(["stream", "-app", app] + profiles[quality] + input_args + base)

if __name__ == "__main__":
    main()
