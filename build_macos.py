# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Build a Mac app, or prepare a checked release for both architectures."""

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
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


def build_archive(python: Path, architecture: str, dist: Path, work: Path) -> Path:
    """Build, check and package one architecture."""
    release = dist / f"{NAME}-{VERSION}-macOS-{architecture}"
    env = os.environ.copy()
    if platform.machine() == "arm64" and architecture == "x86_64":
        # Intel Python runs under Rosetta. Recent Xcode tools are ARM-only.
        helpers = work / "native-tools"
        helpers.mkdir(parents=True)
        for name in ("lipo", "install_name_tool"):
            helper = helpers / name
            helper.write_text(f'#!/bin/sh\nexec /usr/bin/arch -arm64 /usr/bin/{name} "$@"\n')
            helper.chmod(0o700)
        env["PATH"] = os.pathsep.join((str(helpers), os.environ.get("PATH", os.defpath)))
    subprocess.run(
        [
            str(python),
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--distpath",
            str(dist),
            "--workpath",
            str(work / "pyinstaller"),
            str(HERE / "SimpleIRC-macOS.spec"),
        ],
        cwd=HERE,
        env=env,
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
    return archive


def prepare_release(arm64_python: Path, intel_python: Path) -> Path:
    """Run the project checks and stage both archives before exposing the release."""
    dist = HERE / "dist"
    target = dist / f"{NAME}-{VERSION}-macOS-release"
    if target.exists():
        raise SystemExit(f"Release folder already exists: {target}")
    pythons = {"arm64": arm64_python.absolute(), "x86_64": intel_python.absolute()}
    for architecture, python in pythons.items():
        actual = subprocess.check_output(
            [str(python), "-c", "import platform; print(platform.machine())"], text=True
        ).strip()
        if actual != architecture:
            raise SystemExit(f"{python} runs as {actual}; expected {architecture}.")

    test_env = os.environ.copy()
    arm_python = pythons["arm64"]
    test_env["PATH"] = os.pathsep.join((str(arm_python.parent), os.environ.get("PATH", os.defpath)))
    if (arm_python.parents[1] / "pyvenv.cfg").is_file():
        test_env["VIRTUAL_ENV"] = str(arm_python.parents[1])
    subprocess.run([str(arm_python), str(HERE / "check.py")], cwd=HERE, env=test_env, check=True)
    dist.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".macOS-release-", dir=dist) as temporary:
        staging = Path(temporary)
        ready = staging / "release"
        ready.mkdir()
        archives = []
        for architecture, python in pythons.items():
            work = staging / architecture
            work.mkdir()
            archive = build_archive(python, architecture, work, work / "build")
            archives.append(archive.rename(ready / archive.name))
        write_checksums(archives)
        write_latest_version(ready)
        ready.rename(target)
    return target


def main() -> None:
    if sys.platform != "darwin":
        raise SystemExit("Run build_macos.py on macOS.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--arm64-python", type=Path, help="Apple Silicon Python with build and dev dependencies"
    )
    parser.add_argument("--x86-64-python", type=Path, help="Intel Python with build dependencies")
    args = parser.parse_args()
    if args.arm64_python or args.x86_64_python:
        if not (args.arm64_python and args.x86_64_python):
            parser.error("provide both --arm64-python and --x86-64-python for a dual-architecture release")
        target = prepare_release(args.arm64_python, args.x86_64_python)
        print("Release assets ready in", target)
        return

    dist = HERE / "dist"
    archive = build_archive(Path(sys.executable), platform.machine(), dist, HERE / "build")
    archives = sorted(dist.glob(f"{NAME}-{VERSION}-macOS-*.zip"))
    write_checksums(archives)
    write_latest_version(dist)
    print("Built", archive)


if __name__ == "__main__":
    main()
