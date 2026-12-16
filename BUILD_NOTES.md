# Moonlight for Amlogic S805 / LibreELEC

This repository is the working area for a Moonlight Embedded build and Kodi integration targeting the user's Amlogic S805 (HD18Q) box.

## Confirmed target profile

- LibreELEC: dtech 9.2.8.11 (HD18Q.arm)
- Kodi: 18.9 Leia
- Kernel: 3.10.108
- CPU: ARMv7, Cortex-A5 (CPU part 0xc05), NEON/VFPv4
- ABI: 32-bit ARM hard-float
- Runtime Amlogic library: `/usr/lib/libamcodec.so`
- Runtime FFmpeg libraries include libavcodec.so.58 and libavutil.so.56
- Runtime OpenSSL libraries include libssl.so.1.1 and libcrypto.so.1.1
- Runtime libevdev and libudev shared libraries are present; development headers are not installed on the box.

## Source findings

- The supplied Moonlight Embedded 2.7.1 source includes `src/video/aml.c` and `cmake/FindAmlogic.cmake`.
- Moonlight's Amlogic CMake module searches for `codec.h` and `libamcodec.so`.
- The source archive omits its `moonlight-common-c` git submodule; it must be populated during the build.
- Moonlight requires Opus, libevdev, and libudev for its main client.
- The Sx05RE LibreELEC-derived source tree has an S805 project profile targeting `cortex-a5`, hard-float, and `neon-vfpv4`.
- Its S805 device profile `K1S2` explicitly builds the `meson8b_hd18q` device tree, matching the HD18Q board family.
- Its `libamcodec` package recipe installs the Amlogic headers under `/usr/include/amcodec` and builds the ARM library from the codesnake libamcodec source.

## Build constraints / next work

1. Establish a reproducible cross-build environment whose ABI and shared-library versions are compatible with LibreELEC 9.2.8.11.
2. Build/populate Moonlight Common C and the required Opus, libevdev, and libudev development dependencies.
3. Build Moonlight Embedded with the native Amlogic decoder enabled and optional SDL/X11/Pulse features disabled where unnecessary.
4. Verify the resulting ELF architecture, interpreter, and NEEDED libraries before packaging.
5. Build the Kodi launcher/add-on only after the streaming binary is verified.

No installable ZIP has been produced yet. Do not install anything on the device until the package has been tested.


## Additional S805-specific confirmation

The archived Sx05RE build tree is an older LibreELEC/AlexELEC-derived project with a dedicated S805 target. Its S805 project options specify:
- `TARGET_ARCH=arm`
- `TARGET_CPU="cortex-a5"`
- `TARGET_FLOAT="hard"`
- `TARGET_FPU="neon-vfpv4"`
- `KODIPLAYER_DRIVER="libamcodec"`

Its `K1S2` device options explicitly select `meson8b_hd18q.dtd` and `meson8b_hd18q.dtb`, matching the HD18Q family reported by the device.

The build system has a package-only command (`scripts/build package_name[:target]`) and its own cross-toolchain/sysroot. This is a more promising ABI-safe route than compiling against a generic Ubuntu ARM sysroot.

Caution: this archived S805 tree is from the 2018 Sx05RE generation, not the exact dtech LibreELEC 9.2.8.11 image. It is evidence for the correct CPU/ABI and Amlogic codec development package, not proof that its resulting binary will run unchanged on the user's installed image. The final binary must be checked against the target's actual runtime libraries.


## Moonlight build dependency map (source inspection)

The Moonlight Embedded 2.7.1 CMake configuration permits a minimal Amlogic-only build:
- Keep the Amlogic decoder enabled (requires `codec.h` and `libamcodec.so`).
- Keep ALSA audio enabled.
- Disable SDL, FFmpeg, X11, PulseAudio and CEC to avoid unrelated platform dependencies.
- Required client dependencies remain Opus, libevdev, libudev, pkg-config and Moonlight Common C.

The archived S805 build tree contains:
- `packages/addons/addon-depends/opus`: Opus 1.1.2, configured as a static library on ARM.
- `packages/sysutils/libevdev`: libevdev 1.5.4.
- `packages/sysutils/systemd`: systemd 230, which supplies the libudev development/runtime files in that distribution's sysroot.
- `packages/addons/addon-depends/enet`: ENet 1.3.13, but this is not automatically assumed to be the correct revision for Moonlight Common C. Common C declares ENet as its own git submodule from `cgutman/enet`; that exact submodule revision must be used.
- `packages/lang/gcc`: GCC 5.4.0 cross-compiler recipe.
- `packages/virtual/toolchain`: dependency group that assembles the build tools.

This suggests the Moonlight CMake configuration can be kept small and avoid SDL2/FFmpeg completely for this Amlogic hardware-decoder target. The Common C submodule and its ENet revision still need to be pinned to the revision expected by the supplied Moonlight Embedded source.

## Important compatibility caveat

The Sx05RE build tree is useful as a source of S805 build recipes and ABI flags, but it is not the user's exact LibreELEC 9.2.8.11 sysroot. The old build tree's GCC 5.4.0/glibc and package versions must not be assumed to match the installed dtech image. A resulting executable must be checked for ARM hard-float ABI, ELF interpreter, GLIBC symbol versions, and all shared-library dependencies against the actual device before packaging.


## Exact source revisions pinned for Moonlight Embedded 2.7.1

The Git tree for Moonlight Embedded tag `v2.7.1` identifies these exact submodule revisions:
- `moonlight-common-c`: `b126e481a195fdc7152d211def17190e3434bcce`
- `SDL_GameControllerDB`: `cbfc87488e446c446d5b5ded1d99a0df2273d499`

The matching Moonlight Common C tree pins its ENet submodule to:
- `cgutman/enet`: `dea6fb5414b180908b58c0293c831105b5d124dd`

This removes the risk of accidentally building the 2.7.1 client against today's incompatible Common C/ENet revisions. The Common C revision used by 2.7.1 depends on OpenSSL and ENet; it does not require Expat in that pinned revision.

The SDL controller database submodule is still needed by the upstream install rule even when SDL video/input support is disabled, unless that install rule is patched out. The safer first build is to fetch the pinned submodule as intended.

## First-build CMake configuration direction

For the S805 target, the upstream 2.7.1 CMake logic supports:
- Amlogic hardware video decoder enabled.
- ALSA audio enabled.
- SDL, FFmpeg, X11, PulseAudio and CEC disabled.
- Opus, libevdev, libudev and OpenSSL supplied by the ARM sysroot.
- The pinned Common C and ENet submodules populated.

This should avoid needing SDL2 and FFmpeg for the initial hardware-decoded client. The remaining work is constructing a compatible sysroot and testing the build, not changing the device.


## Confirmed Amlogic header and old CMake issue

The exact `libamcodec` revision referenced by the S805 package recipe is `codesnake/libamcodec` commit `5e23a81`; its source tree contains `amcodec/include/codec.h`. The package recipe installs those headers into the cross sysroot. This is the concrete source for the missing header required by Moonlight's `FindAmlogic.cmake`.

The Sx05RE toolchain recipe supplies CMake 3.6.0. The pinned Moonlight Common C CMakeLists currently declares `cmake_minimum_required(VERSION 3.1...4.0)`, using a version-range syntax newer than CMake 3.6. The build will need a tiny compatibility patch to change that declaration to `VERSION 3.1` (the source uses CMake features available in the older baseline), or use a newer host CMake executable. This is a build-time compatibility issue, not a change to the target device.
