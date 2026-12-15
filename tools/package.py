# -*- coding: utf-8 -*-
"""Create the Clickfinder ProgramGuide .mpe1 from packaging/indexed.xml."""
from __future__ import annotations

import argparse
import hashlib
import os
import zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG_DIR = os.path.join(ROOT, "packaging")
DEFAULT_XML = os.path.join(PKG_DIR, "indexed.xml")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=os.path.join(ROOT, "dist", "ClickfinderProgramGuide-1.6.4.1000-MP139.mpe1"))
    args = parser.parse_args()

    root = ET.parse(DEFAULT_XML).getroot()
    entries = root.findall("./Groups/Items/GroupItem/Files/Items/FileItem")
    indexed = root.findall("./UniqueFileList/Items/FileItem")
    if len(entries) != len(indexed):
        raise SystemExit(f"group entries {len(entries)} != indexed {len(indexed)}")

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    written = 0
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for entry in entries:
            local = (entry.findtext("LocalFileName") or "").replace("/", os.sep).replace("\\", os.sep)
            source = os.path.normpath(os.path.join(PKG_DIR, local))
            if not os.path.isfile(source):
                raise SystemExit(f"missing payload file: {local} -> {source}")
            name = (entry.findtext("ZipFileName") or "").replace("\\", "/")
            archive.writestr(name, open(source, "rb").read())
            written += 1
        archive.writestr("MediaPortalExtension.xml", ET.tostring(root, encoding="utf-8", xml_declaration=True))

    with zipfile.ZipFile(args.output) as archive:
        if len(archive.namelist()) != written + 1:
            raise SystemExit("zip entry count mismatch")

    digest = hashlib.sha256(open(args.output, "rb").read()).hexdigest()
    with open(args.output + ".sha256", "w", encoding="utf-8") as fh:
        fh.write(f"{digest}  {os.path.basename(args.output)}\n")
    print(f"{written} payload files -> {os.path.basename(args.output)} ({os.path.getsize(args.output)} bytes)")
    print("SHA256", digest)


if __name__ == "__main__":
    main()
