# Building the Moonlight S805 Kodi add-on

The validation workflow checks the patcher, Kodi Python/XML, and ZIP assembly. It does **not** compile the native ARM client. A real build uses the dtech LibreELEC-AML 9.2.8.11 S805 toolchain.

## Required source trees

1. A prepared dtech LibreELEC-AML checkout at the 9.2.8.11 revision used for the HD18Q S805 image.
2. Moonlight Embedded v2.7.1 checked out recursively, including Moonlight Common C and SDL_GameControllerDB submodules.
3. Python 3, CMake/Ninja and the normal host dependencies required by LibreELEC.

Do not run the build as root.

## Build

From a host machine with both source trees available:

```sh
git clone --recursive --branch v2.7.1 https://github.com/moonlight-stream/moonlight-embedded.git

git clone https://github.com/Delayer2208/moonlight-s805-build.git

cd moonlight-s805-build

./scripts/build-dtech-s805.sh /path/to/LibreELEC-AML /path/to/moonlight-embedded
```

The driver overlays the package recipe into `packages/misc/moonlight-s805` in the LibreELEC checkout and invokes its S805/HD18Q ARM target build. It does not flash or modify a running LibreELEC device.

The output defaults to:

```
dist/script.moonlight.s805-0.1.0.zip
```

An alternate output path can be supplied as the third argument to the driver.

## What the package includes

- 32-bit ARM hard-float Moonlight executable.
- The separately built `libmoonlight-aml.so` Amlogic decoder, placed beside the executable under `bin/lib`.
- SDL GameControllerDB for controller mapping.
- Kodi 18 Python add-on files.

The launcher adds the bundled decoder directory to `LD_LIBRARY_PATH` before starting Moonlight.

## Current validation boundary

GitHub Actions validates source patch application, Python/XML syntax, and ZIP contents using synthetic ARM ELF headers. Those fixtures are packaging tests only; they are **not** a compiled Moonlight executable. The ZIP is not considered release-ready until the dtech cross-build completes and the resulting executable and decoder library are verified as ARM hard-float ELF files.
