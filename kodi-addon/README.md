# Moonlight S805 Kodi add-on

Kodi 18 / Python 2.7 launcher for the native Moonlight Embedded client on Amlogic S805.

The add-on expects the native executable at:

`/storage/.kodi/addons/script.moonlight.s805/bin/moonlight`

It provides PC pairing, game listing, and three streaming presets. Streaming loads the bundled SDL GameControllerDB mapping file when packaged; if that file is absent, it safely starts in view-only mode rather than failing before the stream begins. The native executable is being built separately for the target LibreELEC 9.2.8.11 ARM hard-float environment; this source-only add-on is not yet an installable package.

The current launcher explicitly selects the Amlogic platform and requires the PC IP address (automatic mDNS discovery is intentionally disabled in the S805 build).
