#!/usr/bin/env python3
from pathlib import Path
ROOT = Path.cwd()
def replace_once(path, old, new):
    p = ROOT / path
    data = p.read_text()
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one occurrence, found {count}: {old!r}")
    p.write_text(data.replace(old, new, 1))
def replace_all(path, old, new):
    p = ROOT / path
    data = p.read_text()
    count = data.count(old)
    if count == 0:
        raise SystemExit(f"{path}: expected at least one occurrence of {old!r}")
    p.write_text(data.replace(old, new))
replace_once("libgamestream/CMakeLists.txt", "pkg_check_modules(AVAHI REQUIRED avahi-client)\n", "")
replace_once("libgamestream/CMakeLists.txt",
 "aux_source_directory(../third_party/h264bitstream GAMESTREAM_SRC_LIST)\n",
 "aux_source_directory(../third_party/h264bitstream GAMESTREAM_SRC_LIST)\n"
 'list(FILTER GAMESTREAM_SRC_LIST EXCLUDE REGEX "discover\\.c$")\n'
 'list(APPEND GAMESTREAM_SRC_LIST "${CMAKE_CURRENT_SOURCE_DIR}/discover_stub.c")\n')
replace_once("libgamestream/CMakeLists.txt", " ${AVAHI_INCLUDE_DIRS}", "")
replace_once("libgamestream/CMakeLists.txt", " ${AVAHI_LIBRARIES}", "")
(ROOT / "libgamestream/discover_stub.c").write_text("""#include "errors.h"
void gs_discover_server(char *dest, unsigned short *port) {
  (void)dest; (void)port;
  gs_error = "Automatic discovery is disabled; specify the PC IP address";
}
""")
replace_once("src/main.c",
    "int main(int argc, char* argv[]) {\n  CONFIGURATION config;",
    "int main(int argc, char* argv[]) {\n"
    "  /* Keep diagnostics visible while the stream process is still running. */\n"
    "  setvbuf(stdout, NULL, _IOLBF, 0);\n"
    "  setvbuf(stderr, NULL, _IOLBF, 0);\n"
    "  CONFIGURATION config;")
replace_once("src/video/aml.c",
    "codec_checkin_pts(&codecParam, decodeUnit->presentationTimeMs);",
    "codec_checkin_pts(&codecParam, (unsigned long)((decodeUnit->presentationTimeUs * 90) / 1000));")
replace_all("src/input/evdev.c", "ev->input_event_sec", "ev->time.tv_sec")
replace_all("src/input/evdev.c", "ev->input_event_usec", "ev->time.tv_usec")
replace_once("CMakeLists.txt", "pkg_check_modules(UDEV REQUIRED libudev)\n", "")
replace_once("CMakeLists.txt", " ${UDEV_INCLUDE_DIRS}", "")
replace_once("CMakeLists.txt", " ${UDEV_LIBRARIES}", "")
replace_once("src/input/evdev.c", "#include <libudev.h>\n", "")
(ROOT / "src/input/udev.c").write_text("""#include "udev.h"
#include "evdev.h"
#include <dirent.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
void udev_init(bool autoload, struct mapping* mappings, bool verbose, int rotate) {
  if (!autoload) return;
  DIR *dir = opendir("/dev/input");
  if (!dir) { if (verbose) perror("Cannot open /dev/input"); return; }
  struct dirent *entry;
  while ((entry = readdir(dir)) != NULL) {
    if (strncmp(entry->d_name, "event", 5) != 0 || entry->d_name[5] == '\\0') continue;
    bool numeric = true;
    for (const char *p = entry->d_name + 5; *p; ++p)
      if (*p < '0' || *p > '9') { numeric = false; break; }
    if (!numeric) continue;
    char path[256];
    snprintf(path, sizeof(path), "/dev/input/%s", entry->d_name);
    evdev_create(path, mappings, verbose, rotate);
  }
  closedir(dir);
}
void udev_destroy(void) {}
""")
replace_once("third_party/moonlight-common-c/CMakeLists.txt",
    "cmake_minimum_required(VERSION 3.1...4.0)",
    "cmake_minimum_required(VERSION 3.1)")
replace_once("third_party/moonlight-common-c/enet/CMakeLists.txt",
    "cmake_minimum_required(VERSION 2.8.12...3.20)",
    "cmake_minimum_required(VERSION 2.8.12)")

replace_once("src/platform.c",
    '  case AML:\n    write_bool("/sys/class/graphics/fb0/blank", false);\n    write_bool("/sys/class/graphics/fb1/blank", false);\n    break;\n',
    '  case AML:\n    /* Release the Amlogic video plane before handing the display back to Kodi. */\n    write_bool("/sys/class/video/disable_video", false);\n    write_bool("/sys/class/graphics/fb0/blank", false);\n    write_bool("/sys/class/graphics/fb1/blank", false);\n    break;\n')
# Exclusively grab gamepad event devices while streaming so Kodi cannot
# receive the same controller events and activate its UI underneath Moonlight.
replace_once("src/input/evdev.c",
    "  bool is_touchscreen;\n",
    "  bool is_touchscreen;\n  bool is_gamepad;\n")
replace_once("src/input/evdev.c",
    "  devices[dev].is_touchscreen = is_touchscreen;\n",
    "  devices[dev].is_touchscreen = is_touchscreen;\n  devices[dev].is_gamepad = is_gamepad;\n")
replace_once("src/input/evdev.c",
    "  if (grabbingDevices && (is_keyboard || is_mouse || is_touchscreen)) {",
    "  if (grabbingDevices && (is_keyboard || is_mouse || is_touchscreen || is_gamepad)) {")
replace_once("src/input/evdev.c",
    "    if ((devices[i].is_keyboard || devices[i].is_mouse || devices[i].is_touchscreen) && ioctl(devices[i].fd, EVIOCGRAB, 1) < 0) {",
    "    if ((devices[i].is_keyboard || devices[i].is_mouse || devices[i].is_touchscreen || devices[i].is_gamepad) && ioctl(devices[i].fd, EVIOCGRAB, 1) < 0) {")


replace_once("third_party/moonlight-common-c/src/VideoStream.c",
    "    memcpy(&saddr, &RemoteAddr, sizeof(saddr));\n    SET_PORT(&saddr, VideoPortNumber);",
    "    memcpy(&saddr, &RemoteAddr, sizeof(saddr));\n"
    "    SET_PORT(&saddr, VideoPortNumber);\n"
    "    bool pingLogged = false;\n"
    "    bool interruptedBeforeLoop = PltIsThreadInterrupted(&udpPingThread);\n"
    "    Limelog(\"S805 video diagnostic: VideoPing pre-loop state interrupted=%d, remote port=%u\\n\", interruptedBeforeLoop, VideoPortNumber);")
replace_once("third_party/moonlight-common-c/src/VideoStream.c",
    "static void VideoPingThreadProc(void* context) {\n    char legacyPingData[] = { 0x50, 0x49, 0x4E, 0x47 };",
    "static void VideoPingThreadProc(void* context) {\n    Limelog(\"S805 video diagnostic: VideoPing thread entered, payload mode=%u\\n\", (unsigned char)VideoPingPayload.payload[0]);\n    char legacyPingData[] = { 0x50, 0x49, 0x4E, 0x47 };")
replace_once("third_party/moonlight-common-c/src/VideoStream.c",
    "    err = PltCreateThread(\"VideoPing\", VideoPingThreadProc, NULL, &udpPingThread);",
    "    Limelog(\"S805 video diagnostic: creating VideoPing thread\\n\");\n    err = PltCreateThread(\"VideoPing\", VideoPingThreadProc, NULL, &udpPingThread);\n    if (err != 0) Limelog(\"S805 video diagnostic: VideoPing thread creation failed, error=%d\\n\", err);")

replace_once("third_party/moonlight-common-c/src/VideoStream.c",
    "            sendto(rtpSocket, (char*)&VideoPingPayload, sizeof(VideoPingPayload), 0, (struct sockaddr*)&saddr, AddrLen);",
    "            int sendResult = sendto(rtpSocket, (char*)&VideoPingPayload, sizeof(VideoPingPayload), 0, (struct sockaddr*)&saddr, AddrLen);\n"
    "            if (!pingLogged) {\n"
    "                if (sendResult < 0) Limelog(\"S805 video diagnostic: first UDP ping failed, socket error=%d, remote port=%u\\n\", (int)LastSocketError(), VideoPortNumber);\n"
    "                else Limelog(\"S805 video diagnostic: first UDP ping sent %d bytes to remote port %u\\n\", sendResult, VideoPortNumber);\n"
    "                pingLogged = true;\n"
    "            }")
replace_once("third_party/moonlight-common-c/src/VideoStream.c",
    "            sendto(rtpSocket, legacyPingData, sizeof(legacyPingData), 0, (struct sockaddr*)&saddr, AddrLen);",
    "            int sendResult = sendto(rtpSocket, legacyPingData, sizeof(legacyPingData), 0, (struct sockaddr*)&saddr, AddrLen);\n"
    "            if (!pingLogged) {\n"
    "                if (sendResult < 0) Limelog(\"S805 video diagnostic: first legacy UDP ping failed, socket error=%d, remote port=%u\\n\", (int)LastSocketError(), VideoPortNumber);\n"
    "                else Limelog(\"S805 video diagnostic: first legacy UDP ping sent %d bytes to remote port %u\\n\", sendResult, VideoPortNumber);\n"
    "                pingLogged = true;\n"
    "            }")
replace_once("third_party/moonlight-common-c/src/VideoStream.c",
    "            Limelog(\"Received first video packet after %d ms\\n\", waitingForVideoMs);",
    "            Limelog(\"S805 video diagnostic: received first video UDP packet (%d bytes) after %d ms; expected peer port %u\\n\", err, waitingForVideoMs, VideoPortNumber);")
replace_once("third_party/moonlight-common-c/src/VideoStream.c",
    "    if (rtpSocket == INVALID_SOCKET) {\n        VideoCallbacks.cleanup();\n        return LastSocketError();\n    }",
    "    if (rtpSocket == INVALID_SOCKET) {\n        Limelog(\"S805 video diagnostic: bindUdpSocket failed, socket error=%d\\n\", (int)LastSocketError());\n        VideoCallbacks.cleanup();\n        return LastSocketError();\n    }\n"
    "    {\n"
    "        struct sockaddr_storage localAddr;\n"
    "        SOCKADDR_LEN localAddrLen = sizeof(localAddr);\n"
    "        unsigned short localPort = 0;\n"
    "        if (getsockname(rtpSocket, (struct sockaddr*)&localAddr, &localAddrLen) == 0) {\n"
    "            if (localAddr.ss_family == AF_INET) localPort = ntohs(((struct sockaddr_in*)&localAddr)->sin_port);\n"
    "#ifdef AF_INET6\n"
    "            else if (localAddr.ss_family == AF_INET6) localPort = ntohs(((struct sockaddr_in6*)&localAddr)->sin6_port);\n"
    "#endif\n"
    "            Limelog(\"S805 video diagnostic: video UDP socket family=%d local port=%u, remote port=%u\\n\", localAddr.ss_family, localPort, VideoPortNumber);\n"
    "        }\n"
    "        else {\n"
    "            Limelog(\"S805 video diagnostic: getsockname failed, socket error=%d\\n\", (int)LastSocketError());\n"
    "        }\n"
    "    }")


# The upstream quit path only checks keyboard modifiers. Although it defines
# QUIT_BUTTONS, it never checks the controller's buttonFlags, so the controller
# exit chord cannot terminate loop_main(). Detect Play+Back+both shoulders and
# return from the handler once all four buttons have been released.
replace_once("src/input/evdev.c",
    """        if (ev->value) {
          dev->buttonFlags |= gamepadCode;
          dev->btnDownTime.tv_sec = ev->time.tv_sec;
          dev->btnDownTime.tv_usec = ev->time.tv_usec;
        } else
          dev->buttonFlags &= ~gamepadCode;

        if (mouseEmulationEnabled && gamepadCode == PLAY_FLAG && ev->value == 0) {""",
    """        if (ev->value) {
          dev->buttonFlags |= gamepadCode;
          dev->btnDownTime.tv_sec = ev->time.tv_sec;
          dev->btnDownTime.tv_usec = ev->time.tv_usec;
        } else
          dev->buttonFlags &= ~gamepadCode;

        if ((dev->buttonFlags & QUIT_BUTTONS) == QUIT_BUTTONS) {
          if (!waitingToExitOnModifiersUp)
            fprintf(stderr, "Controller quit combo detected; release all four buttons to exit\\n");
          waitingToExitOnModifiersUp = true;
        } else if (waitingToExitOnModifiersUp &&
                   (dev->buttonFlags & QUIT_BUTTONS) == 0) {
          fprintf(stderr, "Controller quit combo released; leaving stream loop\\n");
          return false;
        }

        if (mouseEmulationEnabled && gamepadCode == PLAY_FLAG && ev->value == 0) {""")


# ALSA on the S805 can briefly report EBUSY while Kodi or the audio
# subsystem is releasing the main PCM. Retry only that condition, and
# return the original ALSA error so the connection layer can keep video alive.
replace_once("src/audio/alsa.c",
    "#include <string.h>\\n",
    "#include <string.h>\\n#include <errno.h>\\n#include <unistd.h>\\n")
replace_once("src/audio/alsa.c",
    "static int samplesPerFrame;\\n",
    "static int samplesPerFrame;\\nstatic void alsa_renderer_cleanup();\\n")
replace_once("src/audio/alsa.c",
    "  int rc;\\n  unsigned char alsaMapping[AUDIO_CONFIGURATION_MAX_CHANNEL_COUNT];",
    "  int rc;\\n  int attempt;\\n  unsigned char alsaMapping[AUDIO_CONFIGURATION_MAX_CHANNEL_COUNT];")
replace_once("src/audio/alsa.c",
    "  CHECK_RETURN(snd_pcm_open(&handle, audio_device, SND_PCM_STREAM_PLAYBACK, SND_PCM_NONBLOCK))",
    "  for (attempt = 1; attempt <= 20; ++attempt) {\\n"
    "    rc = snd_pcm_open(&handle, audio_device, SND_PCM_STREAM_PLAYBACK, SND_PCM_NONBLOCK);\\n"
    "    if (rc != -EBUSY) break;\\n"
    "    fprintf(stderr, \\"ALSA device %s is busy; retry %d/20\\\\n\\", audio_device, attempt);\\n"
    "    if (attempt < 20) usleep(250000);\\n"
    "  }\\n"
    "  if (rc < 0) {\\n"
    "    fprintf(stderr, \\"ALSA failed to open %s after %d attempt(s): %d\\\\n\\", audio_device, attempt, rc);\\n"
    "    alsa_renderer_cleanup();\\n"
    "    return rc;\\n"
    "  }")
# Preserve the original ALSA EBUSY code and keep the video stream running
# without audio only when the PCM remains busy after the bounded retries.
replace_once("third_party/moonlight-common-c/src/Connection.c",
    '#include "Limelight-internal.h"\\n',
    '#include "Limelight-internal.h"\\n#include <errno.h>\\n')
replace_once("third_party/moonlight-common-c/src/Connection.c",
    "static int stage = STAGE_NONE;\\n",
    "static int stage = STAGE_NONE;\\nstatic bool audioStreamStarted;\\n")
replace_once("third_party/moonlight-common-c/src/Connection.c",
    "    int err;\\n\\n    if (drCallbacks != NULL",
    "    int err;\\n\\n    audioStreamStarted = false;\\n\\n    if (drCallbacks != NULL")
replace_once("third_party/moonlight-common-c/src/Connection.c",
    "        Limelog(\\"Stopping audio stream...\\");\\n        stopAudioStream();\\n        stage--;",
    "        if (audioStreamStarted) {\\n"
    "            Limelog(\\"Stopping audio stream...\\");\\n"
    "            stopAudioStream();\\n"
    "            audioStreamStarted = false;\\n"
    "        }\\n"
    "        else {\\n"
    "            Limelog(\\"Audio stream was not started; skipping audio cleanup\\\\n\\");\\n"
    "        }\\n"
    "        stage--;")
replace_once("third_party/moonlight-common-c/src/Connection.c",
    "    if (err != 0) {\\n        Limelog(\\"Audio stream start failed: %d\\\\n\\", err);\\n        ListenerCallbacks.stageFailed(STAGE_AUDIO_STREAM_START, err);\\n        goto Cleanup;\\n    }\\n    stage++;\\n    LC_ASSERT(stage == STAGE_AUDIO_STREAM_START);",
    "    if (err != 0) {\\n"
    "        if (err == -EBUSY) {\\n"
    "            Limelog(\\"ALSA device remained busy after retries; continuing video-only\\\\n\\");\\n"
    "        }\\n"
    "        else {\\n"
    "            Limelog(\\"Audio stream start failed: %d\\\\n\\", err);\\n"
    "            ListenerCallbacks.stageFailed(STAGE_AUDIO_STREAM_START, err);\\n"
    "            goto Cleanup;\\n"
    "        }\\n"
    "    }\\n"
    "    else {\\n"
    "        audioStreamStarted = true;\\n"
    "    }\\n"
    "    stage++;\\n"
    "    LC_ASSERT(stage == STAGE_AUDIO_STREAM_START);")

print("Applied S805 source changes successfully.")
