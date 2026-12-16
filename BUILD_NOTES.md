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


## Further sysroot investigation (16 December 2026)

The old Sx05RE recipes confirm a useful split between build-time headers and target runtime libraries:
- Its systemd recipe is pinned to systemd 230 and builds a complete target systemd package with the udev interfaces. This gives a source for the libudev API headers, but does not prove that its built libudev binary matches the dtech image's installed `libudev.so.1.6.14`.
- Its libevdev recipe is pinned to 1.5.4 and builds a shared library. The user's device already has `libevdev.so.2.3.0`; use the installed runtime library rather than blindly bundling the older Sx05RE library.
- Its Opus recipe builds Opus 1.1.2 as a static library on ARM, which is suitable for avoiding an extra target-side shared-library dependency.
- The Sx05RE package-only build command recursively builds dependencies and invokes the project's toolchain setup. It is not a simple standalone compiler invocation; bootstrapping it in GitHub Actions would mean bringing up the old build framework and its host dependencies.
- The old project's CMake recipe is 3.6.0, reinforcing the need for the already-committed Common C minimum-version compatibility patch.

### Updated compatibility decision

Do not bundle Sx05RE's systemd/libudev or libevdev runtime libraries into the add-on just because the S805 profile matches. The user's dtech image has its own runtime library set. Prefer compiling against compatible headers while linking against the device's existing runtime libraries, then inspect the final ELF's NEEDED entries and symbol requirements. The exact device glibc version and library ABI still need to be verified before choosing the final cross-sysroot.

### Remaining hard blocker before a trustworthy build

The target's runtime libraries are known to exist, but their exact versions/build provenance and the target's glibc symbol baseline are not yet established. The next safe validation step, when needed, is to collect read-only version/ELF metadata from the box and, if necessary, copy only the relevant development/runtime files into the build sysroot. No device changes are required for that inspection.


## Additional CMake compatibility finding

The exact pinned ENet submodule also uses a CMake version range (`2.8.12...3.20`) that CMake 3.6 cannot parse. A second small compatibility patch has now been committed:
- `patches/enet-cmake-3.6.patch`: changes the minimum declaration to `2.8.12`, retaining the old CMake-compatible baseline.

The build therefore needs to apply both compatibility patches when using the Sx05RE-era CMake 3.6 toolchain. This was found by inspecting the exact pinned ENet commit, not by guessing from a newer ENet release.


## Exact dtech LibreELEC 9.2.8.11 source profile found (16 December 2026)

A more relevant source tree has now been identified: `dtechsrv/LibreELEC-AML`, tag `9.2.8.11` (commit `84d58722d4ff2f728b171ac2473820561c4bc714`). Unlike the generic archived Sx05RE recipes, this is the dtech distribution family used by the target.

The tagged source explicitly contains `projects/S805` and `projects/S805/devices/HD18Q`. Its S805 options confirm:
- `TARGET_CPU=cortex-a5`
- `TARGET_FLOAT=hard`
- `TARGET_FPU=neon-vfpv4`
- `KODIPLAYER_DRIVER=libamcodec`
- Kernel configuration identifies Linux 3.10.108.

The exact 9.2.8.11 package recipes identify:
- glibc 2.29
- OpenSSL 1.1.1v
- libevdev 1.7.0
- systemd 242 (the source of libudev/udev headers and library)
- Opus 1.3.1, built static with fixed-point enabled for ARM
- ALSA-lib 1.1.9
- libamcodec commit 5e23a81 (same codec header source already identified)

This is a major improvement: the build can now use the distribution's own package versions and compiler settings as the reference instead of treating Sx05RE as the primary compatibility source. The old Sx05RE tree remains useful only as a fallback/reference.

### Important release/tag nuance

The dtech Git tag `9.2.8.11` source tree contains the S805/HD18Q project configuration, although the GitHub release page labels the public 9.2.8.11 release as WeTek-only after a later correction. The dtech archive lists HD18Q 9.2.8.11 images. Therefore the tag's source recipes are useful for the user's reported HD18Q installation, but the exact installed runtime still must be checked rather than inferred solely from the tag.

### Updated sysroot strategy

Prefer reproducing the dtech 9.2.8.11 package ABI:
- glibc 2.29 / ARM hard-float baseline
- OpenSSL 1.1.1v headers and ABI
- systemd 242 libudev development interface
- libevdev 1.7.0 headers/interface, while resolving against the target's installed runtime library
- ALSA-lib 1.1.9 headers/interface, while resolving against target runtime
- static Opus 1.3.1
- dtech's own libamcodec headers and existing device libamcodec runtime

Do not assume a newer host sysroot is compatible just because it targets ARMv7. The final binary must not require GLIBC symbols newer than the target's 2.29 baseline. We still need to verify the actual device's ELF interpreter, GLIBC version and installed SONAMEs.


### dtech build-framework route checked

The dtech 9.2.8.11 source includes its own package build framework and a dedicated S805/HD18Q project. Its CMake host package is version 3.14.5 (not 3.6), so both minimum-version patches are harmless but not required when using the exact dtech toolchain.

The framework's `config/path` defines an ARM target prefix and a target sysroot under the S805 build directory. Its package builder is dependency-aware, which could let us add Moonlight as a package and compile it against the actual dtech 9.2.8.11 sysroot without building a separate generic ARM toolchain. The stock `build.sh` itself builds complete firmware images, so the preferred CI route is to invoke the package builder for a custom Moonlight package after bootstrapping the dtech toolchain/dependencies, rather than producing a full OS image.

The tagged S805 profile is an exact match for the reported Cortex-A5 hard-float / NEON-VFPv4 CPU and HD18Q device tree. This is currently the strongest build route found. Remaining work is to verify how to bootstrap only the required dtech toolchain and sysroot in GitHub Actions, then add a Moonlight package recipe and CI artifact packaging without modifying or rebuilding the user's installed OS.


## Package-only toolchain bootstrap verified (16 December 2026)

The dtech 9.2.8.11 build entry point is confirmed to support an individual package invocation: `scripts/build package_name[:target]`. It sources the project/device configuration, initializes the package cache, recursively builds the selected package's declared dependencies, sets up the target cross-toolchain, and then builds only that package. This avoids invoking `scripts/image` or building a complete firmware image.

The dtech virtual `toolchain` package declares the host-side tools needed for a package build (including CMake, Ninja, Meson, pkg-config, GCC, binutils, and related build utilities). The GCC 8.3.0 recipe declares its bootstrap, host, and target dependencies and uses the target sysroot plus the distribution's ARM target triple. This is a real dependency-aware bootstrap path, not a prebuilt generic compiler assumption.

### CI build plan

A GitHub Actions runner can check out the exact dtech tag, set `PROJECT=S805 DEVICE=HD18Q ARCH=arm`, overlay a custom Moonlight package recipe, and invoke `scripts/build moonlight:target`. The package recipe must declare every target dependency explicitly so the framework builds the target libraries into its own sysroot before Moonlight is configured. The resulting package install tree can then be assembled into a Kodi add-on ZIP without building or flashing a full LibreELEC image.

This is now the leading implementation route. It is not yet a working build: the custom package recipe, source/submodule preparation, target dependency list, CI bootstrap, and ELF validation still need to be implemented and run. The package-only route may still be resource-intensive because it builds the distribution's host compiler and target C library dependencies on a clean runner.


## Target dependency recipes inspected (16 December 2026)

The dtech 9.2.8.11 package recipes confirm the exact dependency package names and versions:
- `opus` 1.3.1 is built static for ARM, so it can be linked into Moonlight without adding a runtime Opus dependency.
- `libevdev` 1.7.0 is built shared; the target already reports runtime SONAME `libevdev.so.2` (installed file `libevdev.so.2.3.0`).
- `alsa-lib` 1.1.9 is built shared; the target already has `libasound.so.2`.
- `openssl` 1.1.1v is the distribution's OpenSSL package; the target already has OpenSSL 1.1 SONAMEs.
- `libamcodec` package recipe pins codesnake commit `5e23a81` and installs codec headers into the sysroot, but its target install function does not install the runtime `libamcodec.so` linker library.
- `systemd` 242 supplies libudev, but its package recipe pulls in several other target packages (libcap, kmod, util-linux, entropy, libidn2, wait-time-sync). Building all of systemd only to get udev headers would add unnecessary build cost.

### Link-time sysroot requirement still unresolved

The device's runtime `libamcodec.so` and `libudev.so.1` are present, but the dtech source recipes alone do not put those exact runtime libraries into the custom package sysroot. The codec recipe provides headers only, and libudev's headers come from systemd's source/build. We should not substitute arbitrary host libraries or ship mismatched runtime copies. The clean solution is to populate a small link sysroot with the target's existing ABI-compatible shared objects (or use carefully constructed link-only stubs where safe), while using the matching dtech source headers and package metadata. This is a specific integration issue to solve before the first real link, not evidence that the target lacks these libraries.

For a lean initial build, Opus can be static; libevdev, ALSA, OpenSSL, libudev and libamcodec should resolve to the target's existing runtime SONAMEs. Avoid building the full systemd package merely to obtain libudev development files if the matching headers can be staged independently.


## Full upstream link dependency graph checked (16 December 2026)

Inspection of the exact Moonlight Embedded 2.7.1 `libgamestream/CMakeLists.txt` exposed additional required libraries that were not obvious from the top-level client CMake file. The GameStream library requires CMake packages for libuuid, Threads, CURL, OpenSSL 1.1+, Expat, and Avahi client. It compiles the pinned Common C/ENet source into `moonlight-common`, then links GameStream against CURL, OpenSSL, Expat, Avahi, UUID, pthreads and dl.

The initial dependency list therefore needs to include more than Opus/libevdev/libudev/ALSA/Amlogic. For a complete build we must either:
- provide the dtech target development packages and matching runtime SONAMEs for CURL, OpenSSL, Expat, Avahi client, libuuid, libevdev, libudev and ALSA; or
- make a deliberate source-level change to remove/disable optional discovery support if Avahi is not required for manually entered host addresses.

Do not mark the first build as dependency-complete until these libraries are accounted for. In particular, the upstream GameStream CMake file currently marks Avahi REQUIRED, so simply setting the top-level SDL/FFmpeg/Pulse/CEC options OFF does not remove that dependency.


## Avahi-free manual host selection patch drafted (16 December 2026)

A proposed patch is now committed as `patches/disable-avahi-discovery.patch` (commit `2c463700b1b1c6b067633c6c76ae93eada021905`). It removes the required Avahi pkg-config dependency from `libgamestream/CMakeLists.txt`, substitutes a tiny `gs_discover_server()` stub, and leaves explicit-IP connection/pairing/list/stream functionality intact. The exact upstream `src/main.c` flow confirms that automatic discovery is only entered when no host address was supplied; if an address is present, the client proceeds directly to host configuration and `gs_init()`.

This should let the S805 build avoid Avahi, D-Bus, libdaemon and ConnMan. The Kodi front end will need to store and pass the PC's IP address. The patch is drafted but has not yet been applied to a source checkout or compile-tested; it must be validated against the pinned v2.7.1 tree before it is treated as build-ready.

### Updated likely dependency set

- Required target-side libraries: CURL, OpenSSL, Expat, libuuid, libevdev, libudev, ALSA, and Amlogic codec.
- Opus can be static.
- Avahi is no longer required if the patch applies cleanly and manual IP selection is used.
- SDL, FFmpeg, X11, PulseAudio and CEC remain disabled for the initial Amlogic hardware-decoded build.

The main unresolved build-system task is how to populate the target sysroot with the exact target's runtime-only libraries (notably libamcodec and libudev) and the matching development headers without dragging in unnecessary portions of systemd or shipping duplicate runtime libraries.


## libudev removal / static input enumeration patch drafted (16 December 2026)

A second portability patch is committed as `patches/disable-libudev-hotplug.patch` (commit `4d7109a362023a99c89f1fe7d07311620a9ae808`). It removes the mandatory libudev pkg-config/link dependency and replaces the udev monitor implementation with a small `/dev/input/eventN` directory scan at startup. Explicit `-input` devices remain supported through the existing code path. This avoids needing systemd's libudev development headers and the systemd package's large dependency chain for the first appliance build.

Trade-off: input devices connected after Moonlight starts will not be auto-added. A controller should be connected before launching a stream. This is acceptable for an initial Kodi-driven appliance build, but needs real testing with the user's controller and device permissions. The patch is drafted but not yet compile-tested.

### Reduced target dependencies after the two optional-feature patches

The proposed S805 build no longer needs Avahi or libudev. The key remaining external target libraries are CURL, OpenSSL, Expat, libuuid, libevdev, ALSA and Amlogic codec; Opus can be static. This significantly reduces the number of distribution packages required. The patches must still be applied and built against the pinned source before any claim of successful compilation.


## Package builder mechanics confirmed (16 December 2026)

The exact `scripts/build` implementation has now been inspected. It reads the project/device configuration, sources the selected `package.mk`, recursively invokes `scripts/build` for each declared dependency, sets up the target toolchain, configures/builds/installs the package, and merges its package-specific sysroot into the common target sysroot. Therefore a custom package under the dtech `packages/` tree can be built with `scripts/build moonlight:target`; this is not just a theoretical Makefile target.

The build framework explicitly refuses to run as root. A standard GitHub-hosted runner user is non-root, so the workflow should invoke the build directly on the runner rather than inside a root-owned container. The workflow will also need to install the dtech host prerequisites and provide the exact `PROJECT=S805 DEVICE=HD18Q ARCH=arm` environment. The build is dependency-recursive and will create the ARM cross-toolchain itself.

Before a workflow is committed, the custom package recipe still needs to be written with its exact source preparation (Moonlight 2.7.1, Common C commit `b126e481a195fdc7152d211def17190e3434bcce`, ENet commit `dea6fb5414b180908b58c0293c831105b5d124dd`), patch application, target dependencies, install staging and package artifact creation. The two optional-feature patches committed to this repository are implementation drafts only and have not yet been dry-run applied or compiled.



## Follow-up validation of the input and discovery patches (16 December 2026)

The two feature-removal patches have now been checked against the exact pinned Moonlight Embedded 2.7.1 source files:
- `discover.h` confirms the stub's signature is exactly `void gs_discover_server(char* dest, unsigned short* port)`.
- `errors.h` declares `gs_error` as `extern const char*`, matching the stub assignment.
- `main.c` confirms explicit `-input` devices are opened before `udev_init()`; when explicit inputs are provided, the automatic scan is disabled. The replacement startup scan therefore preserves the intended explicit-input path.
- `evdev.c` contained an otherwise-unused `#include <libudev.h>`. This would have prevented compilation even after removing the CMake libudev dependency. The include-removal hunk has now been added to `patches/disable-libudev-hotplug.patch` in commit `52b95a6e6f22ecebbfaad869037c33ff8c562271`.

These checks validate the patch interfaces and expose/fix the missing include removal. They are not a substitute for applying the patches to a complete source checkout and compiling them. The patch still needs an actual `git apply --check` and build test.


## dtech 9.2.8.11 package recipe findings (16 December 2026)

Inspected the exact `9.2.8.11` package recipes through the GitHub repository:
- `libevdev 1.7.0`: target dependency is only `toolchain`; shared library enabled. This is a small, straightforward dependency.
- `alsa-lib 1.1.9`: target dependency is only `toolchain`; the device already has `libasound.so.2`.
- `opus 1.3.1`: target dependency is only `toolchain`; the recipe builds static Opus with fixed-point enabled on ARM, so no Opus runtime library needs to be shipped.
- `expat 2.2.5`: target dependency is only `toolchain`; shared library enabled and docs/tools/examples/tests disabled.
- `openssl 1.1.1v`: target dependency is only `toolchain`; the recipe installs target libraries and headers into the target sysroot. The device reports OpenSSL 1.1 SONAMEs.
- `util-linux 2.33.2`: target dependency is only `toolchain`; its target configure options explicitly enable `libuuid`. This can supply the UUID development files without building the systemd/libudev chain.
- `curl 7.66.0`: the stock recipe has extra target dependencies `zlib openssl rtmpdump nghttp2`. For GameStream, only basic HTTP(S) functionality is required; we should investigate a lean curl configuration to avoid bringing in unrelated RTMP/HTTP2 dependencies.
- `libamcodec` for ARM is pinned to `codesnake/libamcodec` commit `5e23a81`. Its package recipe installs headers into the sysroot, but the target install function does not install a runtime library into the add-on. The TV already has `libamcodec.so.0.0`, so the link step still needs a compatible link-time stub/import library or a carefully staged copy of the device library. Do not bundle a second libamcodec runtime until ABI and licensing are checked.

The stock dtech recipes show that Opus, Expat, OpenSSL, libevdev, ALSA, and util-linux/libuuid can be built without the systemd/libudev dependency chain. Curl's stock recipe and the Amlogic link-time library remain the main dependency integration questions before finalizing the Moonlight package recipe.



## Minimal CURL and Amlogic codec link investigation (16 December 2026)

The exact dtech 9.2.8.11 CURL recipe is at `packages/web/curl/package.mk`. Its stock target dependency list is `toolchain zlib openssl rtmpdump nghttp2`, and its configure options explicitly enable RTMP and HTTP/2. Those features are not required for Moonlight's GameStream HTTPS requests. A custom CURL package configuration should therefore disable RTMP and nghttp2 and avoid adding those packages to the Moonlight dependency chain. OpenSSL remains required; zlib can also be disabled if CURL's configure test and the GameStream use case permit it. This is a build-plan finding, not yet a tested configure result.

The exact dtech `libamcodec` recipe confirms that its `make_target()` and `makeinstall_target()` invoke the upstream `amcodec` install target with separate sysroot/install include destinations. The recipe does not stage a linkable `libamcodec.so` into the target sysroot or add it to the add-on install tree. The target device already has the runtime linker name `/usr/lib/libamcodec.so` (a symlink to `libamcodec.so.0.0`). The initial build therefore needs a deliberate link-only solution: stage the device's exact shared object into a temporary link sysroot, or create a proper import/link stub based on the library's exported symbols. Do not copy an arbitrary Amlogic library from another firmware image, and do not bundle a second runtime copy in the add-on.

The source-level investigation has narrowed the remaining work, but no actual CURL configure test, ARM link, or device ABI verification has yet been run. A read-only capture of the device's ELF metadata and, if needed, its exact `libamcodec.so.0.0` will be required before final linking.
