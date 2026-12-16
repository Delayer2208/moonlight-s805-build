# SPDX-License-Identifier: GPL-2.0-or-later
# Cross-build Moonlight Embedded for the dtech LibreELEC S805 toolchain.

PKG_NAME="moonlight-s805"
PKG_VERSION="2.7.1"
PKG_ARCH="arm"
PKG_LICENSE="GPL"
PKG_SITE="https://github.com/moonlight-stream/moonlight-embedded"
PKG_URL=""
PKG_DEPENDS_TARGET="toolchain libevdev opus curl expat util-linux libamcodec alsa-lib"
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
