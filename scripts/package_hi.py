#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Make the small HelixScreen package for the Creality Hi from a K2 package.

    python3 scripts/package_hi.py helixscreen-k2.zip OUT.tar.gz

The K2 package's program runs on the Hi as it is. This leaves out what a Hi never
shows (pictures of other printers and filament systems, helper programs, service
files), takes the pages of ui_xml/ from this tree, and writes the Hi's settings.
"""

import gzip
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = ("assets/images/units/", "assets/web/", "assets/remote_screen/")
PRINTERS = "assets/images/printers/prerendered/"


def wanted(name):
    if name.startswith(PRINTERS):
        return name.startswith((PRINTERS + "creality-hi", PRINTERS + "generic"))
    if name.startswith(SKIP) or name.endswith("/"):
        return False
    return name.startswith(("assets/", "ui_xml/", "config/printer_database.d/")) or name in (
        "bin/helix-screen", "release_info.json")


def main():
    package, out = sys.argv[1:3]
    files = {}
    with zipfile.ZipFile(package) as z:
        for name in z.namelist():
            if wanted(name):
                files[name] = z.read(name)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.check_call(["cp", "-R", str(ROOT / "ui_xml"), tmp])
        subprocess.check_call([sys.executable, str(ROOT / "scripts/minify_xml_tree.py"), tmp + "/ui_xml"])
        for name in files:
            # Translations are compiled when the K2 package is built
            if name.startswith("ui_xml/") and "/translations/" not in name:
                files[name] = Path(tmp, name).read_bytes()
    for name in ("LICENSE", "LICENSE-EXCEPTIONS.md", "COPYRIGHT"):
        files[name] = (ROOT / name).read_bytes()
    settings = json.loads(files["assets/config/presets/hi.json"])
    # The Hi's screen lies on its side
    settings["display"].update(rotate=270, rotation_probed=True)
    files["config/settings.json"] = json.dumps(settings, indent=2).encode()
    # No date in it, so the same files always make the same package
    with open(out, "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z, tarfile.open(fileobj=z, mode="w") as tar:
        for name in sorted(files):
            info = tarfile.TarInfo(name)
            info.size = len(files[name])
            info.mode = 0o755 if name.startswith("bin/") else 0o644
            tar.addfile(info, io.BytesIO(files[name]))
    print(f"{out}: {len(files)} files, {sum(map(len, files.values())) >> 20} MB unpacked")


if __name__ == "__main__":
    main()
