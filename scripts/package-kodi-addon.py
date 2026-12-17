#!/usr/bin/env python3
"""Build a Kodi 18 ZIP from the add-on sources and a target ARM Moonlight binary."""
import argparse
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
    if len(data) < 40 or data[:4] != b"\x7fELF":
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
    parser.add_argument("--controller-db", help="Optional SDL GameControllerDB file to bundle from the pinned upstream checkout")
    parser.add_argument("--aml-library", required=True, help="Compiled libmoonlight-aml.so for the Amlogic decoder")
    parser.add_argument("--gamestream-library", required=True, help="Target libgamestream.so.4")
    parser.add_argument("--common-library", required=True, help="Target libmoonlight-common.so.4")
    parser.add_argument("--output", default="dist/script.moonlight.s805-0.1.0.zip")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    binary = Path(args.binary).resolve()
    aml_library = Path(args.aml_library).resolve()
    gamestream_library = Path(args.gamestream_library).resolve()
    common_library = Path(args.common_library).resolve()
    if not binary.is_file():
        raise SystemExit("Moonlight executable not found: " + str(binary))
    check_arm_hard_float(binary)
    if not aml_library.is_file():
        raise SystemExit("Amlogic decoder library not found: " + str(aml_library))
    check_arm_hard_float(aml_library)

    addon_xml = source / "addon.xml"
    if not addon_xml.is_file():
        raise SystemExit("Add-on XML is missing")
    mapping_source = Path(args.controller_db).resolve() if args.controller_db else source / "resources" / "gamecontrollerdb.txt"
    if not mapping_source.is_file() or mapping_source.stat().st_size == 0:
        raise SystemExit("Controller mapping database is missing; pass --controller-db or stage it under resources/")
    root = ET.parse(str(addon_xml)).getroot()
    if root.attrib.get("id") != ADDON_ID:
        raise SystemExit("Unexpected Kodi add-on ID")

    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="moonlight-s805-") as temp:
        staging = Path(temp) / ADDON_ID
        shutil.copytree(str(source), str(staging))
        staged_mapping = staging / "resources" / "gamecontrollerdb.txt"
        if args.controller_db:
            staged_mapping.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(mapping_source), str(staged_mapping))
        bindir = staging / "bin"
        bindir.mkdir(exist_ok=True)
        target_binary = bindir / "moonlight"
        shutil.copy2(str(binary), str(target_binary))
        target_binary.chmod(target_binary.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        libdir = bindir / "lib"
        libdir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(aml_library), str(libdir / "libmoonlight-aml.so"))
        shutil.copy2(str(gamestream_library), str(libdir / "libgamestream.so.4"))
        shutil.copy2(str(common_library), str(libdir / "libmoonlight-common.so.4"))
        with zipfile.ZipFile(str(output), "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in sorted(staging.rglob("*")):
                if path.is_file():
                    archive.write(str(path), str(Path(ADDON_ID) / path.relative_to(staging)))
    print("Created " + str(output))


if __name__ == "__main__":
    main()
