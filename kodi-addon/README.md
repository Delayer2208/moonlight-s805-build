# Moonlight S805 Kodi add-on

Kodi 18 / Python 2.7 launcher for the native Moonlight Embedded client on Amlogic S805.

The add-on expects the native executable at:

`/storage/.kodi/addons/script.moonlight.s805/bin/moonlight`

It provides PC pairing, game listing, and three streaming presets. Streaming loads the bundled SDL GameControllerDB mapping file when packaged; if that file is absent, it safely starts in view-only mode rather than failing before the stream begins. The native executable is being built separately for the target LibreELEC 9.2.8.11 ARM hard-float environment; this source-only add-on is not yet an installable package.

The current launcher explicitly selects the Amlogic platform and requires the PC IP address (automatic mDNS discovery is intentionally disabled in the S805 build).


## Shortcuts and brightness

The normal add-on entry keeps the Pair / List games / Stream menu. To launch a Sunshine app directly, add these entries to `/storage/.kodi/userdata/favourites.xml`:

```xml
<favourite name="Moonlight - Playnite">RunScript(script.moonlight.s805,Playnite)</favourite>
<favourite name="Moonlight - Desktop">RunScript(script.moonlight.s805,Desktop)</favourite>
```

A direct shortcut skips the Moonlight menu and game list, but still asks for streaming quality and shows the brightness slider before starting. Brightness is an adjustment from the current S805 video brightness: -50 is darker, +50 is brighter, and 0 leaves it unchanged. The chosen adjustment is saved for next time and the original device value is restored after streaming.
