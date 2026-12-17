# SPDX-License-Identifier: GPL-2.0-or-later
# Cross-build Moonlight Embedded for the dtech LibreELEC S805 toolchain.

PKG_NAME="moonlight-s805"
PKG_VERSION="2.7.1"
PKG_ARCH="arm"
PKG_LICENSE="GPL"
PKG_SITE="https://github.com/moonlight-stream/moonlight-embedded"
PKG_URL=""
PKG_DEPENDS_TARGET="toolchain pkg-config:host libevdev opus curl expat util-linux libamcodec alsa-lib"
PKG_LONGDESC="Moonlight Embedded native client with the Amlogic S805 hardware decoder."
PKG_TOOLCHAIN="cmake"
PKG_CMAKE_OPTS_TARGET="-DENABLE_SDL=OFF \
                      -DENABLE_FFMPEG=OFF \
                      -DENABLE_X11=OFF \
                      -DENABLE_CEC=OFF \
                      -DENABLE_PULSE=OFF"

unpack() {
  [ -n "${MOONLIGHT_SOURCE}" ] || die "MOONLIGHT_SOURCE must point to the recursive Moonlight source checkout"
  [ -d "${MOONLIGHT_SOURCE}/third_party/moonlight-common-c" ] || die "Moonlight Common C submodule is missing"
  mkdir -p "${PKG_BUILD}"
  cp -a "${MOONLIGHT_SOURCE}/." "${PKG_BUILD}/"
}

post_unpack() {
  [ -n "${MOONLIGHT_PATCHER}" ] || die "MOONLIGHT_PATCHER must point to scripts/apply-s805-patches.py"
  (cd "${PKG_BUILD}" && python3 "${MOONLIGHT_PATCHER}")
}

post_makeinstall_target() {
  [ -n "${MOONLIGHT_PACKAGER}" ] || die "MOONLIGHT_PACKAGER must point to scripts/package-kodi-addon.py"
  [ -n "${MOONLIGHT_SOURCE}" ] || die "MOONLIGHT_SOURCE is required for the controller database"
  [ -s "${INSTALL}/usr/bin/moonlight" ] || die "Moonlight executable was not installed"
  [ -s "${INSTALL}/usr/lib/libmoonlight-aml.so" ] || die "Amlogic decoder library was not installed"
  [ -s "${INSTALL}/usr/lib/libgamestream.so.4" ] || die "GameStream shared library was not installed"
  [ -s "${INSTALL}/usr/lib/libmoonlight-common.so.4" ] || die "Moonlight common shared library was not installed"
  [ -n "${MOONLIGHT_OUTPUT}" ] || die "MOONLIGHT_OUTPUT must name the output ZIP"
  [ -n "${MOONLIGHT_ADDON_SOURCE}" ] || die "MOONLIGHT_ADDON_SOURCE must point to kodi-addon sources"
  python3 "${MOONLIGHT_PACKAGER}" \
    --binary "${INSTALL}/usr/bin/moonlight" \
    --aml-library "${INSTALL}/usr/lib/libmoonlight-aml.so" \
    --gamestream-library "${INSTALL}/usr/lib/libgamestream.so.4" \
    --common-library "${INSTALL}/usr/lib/libmoonlight-common.so.4" \
    --source "${MOONLIGHT_ADDON_SOURCE}" \
    --controller-db "${MOONLIGHT_SOURCE}/third_party/SDL_GameControllerDB/gamecontrollerdb.txt" \
    --output "${MOONLIGHT_OUTPUT}"
}
