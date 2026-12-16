#!/usr/bin/env python3
"""Build a Kodi 18 ZIP from the add-on sources and a target ARM Moonlight binary."""
import argparse
import os
import shutil
import stat
import struct
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ADDON_ID = "script.moonlight.s805"


def check_arm_hard_float(path):
    data = Path(path).read_bytes()[:40]
    if len(data) < 40 or data[:4] != b"\\x7fELF":
        raise SystemExit("Moonlight executable is not a valid ELF file")
    if data[4] != 1 or data[5] != 1:
        raise SystemExit("Expected a 32-bit little-endian ARM executable")
    machine = struct.unpack_from("<H", data, 18)[0]
    flags = struct.unpack_from("<I", data, 36)[0]
    if machine != 40:
        raise SystemExit("Expected ELF machine ARM (EM_ARM)")
    if not (flags & 0x400):
        raise SystemExit("ELF does not advertise the ARM hard-float ABI")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, help="Path to the compiled ARM hard-float moonlight executable")
    parser.add_argument("--source", default="kodi-addon", help="Kodi add-on source directory")
    parser.add_argument("--output", default="dist/script.moonlight.s805-0.1.0.zip")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    binary = Path(args.binary).resolve()
    if not binary.is_file():
        raise SystemExit("Moonlight executable not found: " + str(binary))
    check_arm_hard_float(binary)

    addon_xml = source / "addon.xml"
    mapping = source / "resources" / "gamecontrollerdb.txt"
    if not addon_xml.is_file() or not mapping.is_file() or mapping.stat().st_size == 0:
        raise SystemExit("Add-on XML or bundled controller mapping database is missing")
    root = ET.parse(str(addon_xml)).getroot()
    if root.attrib.get("id") != ADDON_ID:
        raise SystemExit("Unexpected Kodi add-on ID")

    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="moonlight-s805-") as temp:
        staging = Path(temp) / ADDON_ID
        shutil.copytree(str(source), str(staging))
        bindir = staging / "bin"
        bindir.mkdir(exist_ok=True)
        target_binary = bindir / "moonlight"
        shutil.copy2(str(binary), str(target_binary))
        target_binary.chmod(target_binary.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        with zipfile.ZipFile(str(output), "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in sorted(staging.rglob("*")):
                if path.is_file():
                    archive.write(str(path), str(Path(ADDON_ID) / path.relative_to(staging)))
    print("Created " + str(output))


if __name__ == "__main__":
    main()
