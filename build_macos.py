"""Build a standalone Mac app and zip for the current Python architecture.

python build_macos.py
"""

import platform
import shutil
import subprocess
import sys
from pathlib import Path

from build_exe import (
    DOCUMENTS,
    HERE,
    NAME,
    VERSION,
    check,
    copy_licences,
    write_checksums,
    write_latest_version,
)


def main() -> None:
    if sys.platform != "darwin":
        raise SystemExit("Run build_macos.py on macOS.")
    dist = HERE / "dist"
    release = dist / f"{NAME}-{VERSION}-macOS-{platform.machine()}"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--distpath",
            str(dist),
            "--workpath",
            str(HERE / "build"),
            str(HERE / "SimpleIRC-macOS.spec"),
        ],
        cwd=HERE,
        check=True,
    )
    app = dist / f"{NAME}.app"
    check(app / "Contents" / "MacOS" / NAME)
    if release.exists():
        shutil.rmtree(release)
    release.mkdir()
    shutil.move(str(app), release / app.name)
    for name in DOCUMENTS:
        shutil.copyfile(HERE / name, release / name)
    copy_licences(release / "licenses")
    archive = Path(str(release) + ".zip")
    archive.unlink(missing_ok=True)
    subprocess.run(
        ["/usr/bin/ditto", "-c", "-k", "--keepParent", str(release), str(archive)],
        check=True,
    )
    archives = sorted(dist.glob(f"{NAME}-{VERSION}-macOS-*.zip"))
    write_checksums(archives)
    write_latest_version(dist)
    print("Built", release, "and", archive)


if __name__ == "__main__":
    main()
