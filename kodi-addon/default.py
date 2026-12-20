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

def run(args, show_progress=False, timeout=45):
    if not os.path.isfile(BIN):
        DIALOG.ok("Moonlight S805", "The Moonlight client binary is not installed yet.")
        return ""
    progress = None
    log_file = None
    try:
        env = os.environ.copy()
        addon_lib = os.path.join(os.path.dirname(BIN), "lib")
        old_lib_path = env.get("LD_LIBRARY_PATH", "")
        env["LD_LIBRARY_PATH"] = addon_lib + (os.pathsep + old_lib_path if old_lib_path else "")
        log_file = open(LOG, "w")
        proc = subprocess.Popen([BIN] + args, stdout=log_file,
                                stderr=subprocess.STDOUT, env=env)
        if show_progress:
            progress = xbmcgui.DialogProgress()
            progress.create("Moonlight S805", "Contacting your PC...")
            elapsed = 0
            while proc.poll() is None and elapsed < timeout * 4:
                if progress.iscanceled():
                    proc.terminate()
                    break
                progress.update(min(95, int((elapsed * 100) / (timeout * 4))),
                                "Waiting for the PC to respond...")
                xbmc.sleep(250)
                elapsed += 1
            if proc.poll() is None:
                proc.terminate()
                xbmc.sleep(500)
                if proc.poll() is None:
                    proc.kill()
                timed_out = True
            else:
                timed_out = False
        else:
            proc.wait()
            timed_out = False
        log_file.close()
        log_file = None
        try:
            f = open(LOG, "r")
            output = f.read()
            f.close()
        except Exception:
            output = ""
        try:
            output = output.decode("utf-8", "replace")
        except Exception:
            pass
        if timed_out:
            output += "\\nPairing timed out after %d seconds. Check the PC IP, network connection, and Sunshine status." % timeout
        if progress:
            progress.close()
            progress = None
        return output
    except Exception as exc:
        if progress:
            progress.close()
        if log_file:
            log_file.close()
        DIALOG.ok("Moonlight S805", str(exc))
        return ""



def pair_with_pc(host):
    if not os.path.isfile(BIN):
        DIALOG.ok("Moonlight S805", "The Moonlight client binary is not installed yet.")
        return
    progress = None
    log_file = None
    proc = None
    pin_shown = False
    timed_out = False
    try:
        env = os.environ.copy()
        addon_lib = os.path.join(os.path.dirname(BIN), "lib")
        old_lib_path = env.get("LD_LIBRARY_PATH", "")
        env["LD_LIBRARY_PATH"] = addon_lib + (os.pathsep + old_lib_path if old_lib_path else "")
        log_file = open(LOG, "w")
        proc = subprocess.Popen([BIN, "pair"] + host_args(host), stdout=log_file,
                                stderr=subprocess.STDOUT, env=env)
        progress = xbmcgui.DialogProgress()
        progress.create("Moonlight S805", "Waiting for the pairing PIN...")
        elapsed = 0
        while proc.poll() is None and elapsed < 120 * 4:
            if progress and progress.iscanceled():
                proc.terminate()
                break
            try:
                f = open(LOG, "r")
                output = f.read()
                f.close()
            except Exception:
                output = ""
            try:
                output = output.decode("utf-8", "replace")
            except Exception:
                pass
            if not pin_shown:
                for line in output.splitlines():
                    if "PIN" in line:
                        pin_shown = True
                        progress.close()
                        progress = None
                        DIALOG.ok("Enter this PIN on your PC", line.strip())
                        progress = xbmcgui.DialogProgress()
                        progress.create("Moonlight S805", "Waiting for Sunshine to finish pairing...")
                        break
            if progress:
                progress.update(min(95, int((elapsed * 100) / (120 * 4))),
                                "Waiting for Sunshine to finish pairing...")
            xbmc.sleep(250)
            elapsed += 1
        if proc.poll() is None:
            proc.terminate()
            xbmc.sleep(500)
            if proc.poll() is None:
                proc.kill()
            timed_out = True
        if log_file:
            log_file.close()
            log_file = None
        try:
            f = open(LOG, "r")
            output = f.read()
            f.close()
        except Exception:
            output = ""
        try:
            output = output.decode("utf-8", "replace")
        except Exception:
            pass
        if progress:
            progress.close()
            progress = None
        if timed_out:
            DIALOG.ok("Moonlight pairing", "Pairing did not finish within 120 seconds. Please try again and enter the PIN promptly.")
        elif "Succesfully paired" in output:
            DIALOG.ok("Moonlight", "Pairing successful. You can now select List games.")
        else:
            DIALOG.ok("Moonlight pairing", output[-1200:] or "Pairing failed. See the log.")
    except Exception as exc:
        if progress:
            progress.close()
        if proc and proc.poll() is None:
            proc.terminate()
        if log_file:
            log_file.close()
        DIALOG.ok("Moonlight S805", str(exc))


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
        pair_with_pc(host)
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
    # Bypass the broken sysdefault/dmix route and open the S805 main PCM directly.
    # Device 0 is AML PCM; device 1 is the separate SPDIF output.
    audio_args = ["-audio", "hw:0,0"]
    run(["stream", "-debug", "-nomouseemulation", "-app", app] + profiles[quality] + input_args + audio_args + base)
    # Moonlight exits cleanly, but the S805 display is not restored to Kodi.
    # Reboot only after the stream process has fully exited.
    xbmc.executebuiltin("Reboot")

if __name__ == "__main__":
    main()
