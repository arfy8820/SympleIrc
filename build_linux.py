"""Build the Linux release (release 9.51): a folder with SimpleIRC, a program that runs
without Python installed, and install.sh, packed into one .tar.gz. From this folder, on
Windows, macOS or Linux, with Docker running, type:

    .venv\\Scripts\\python build_linux.py      (or .venv/bin/python on macOS and Linux)

It builds inside Debian 12 (tools/linux-build/Dockerfile), so the result runs on most
Linuxes from 2023 on: a program built on an older Linux runs on newer ones. The first
build makes that Debian, with wxPython built from source, and takes 20 to 40 minutes;
later builds take a few minutes. It installs exactly the packages and checksums in
requirements-build.txt, the lock file the Windows build uses.

When it is done:
    dist\\SimpleIRC-9.51-linux-x86_64.tar.gz   to put on the GitHub release
    dist\\SimpleIRC-9.51-checksums.txt          its SHA-256 checksum is added, beside those
                                               of the Windows files, whichever is built first
    dist\\latest-version.txt

Before it finishes, it starts the new program with --check, on a hidden screen, to make
sure it can load wxPython, the speech library and secure connections."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

from build_exe import (
    DOCUMENTS,
    HERE,
    NAME,
    VERSION,
    check_locked,
    copy_licences,
    write_checksums,
    write_latest_version,
)

IMAGE = "simpleirc-linux-build"
TOOLS = HERE / "tools" / "linux-build"
VENV = PurePosixPath("/opt/venv")  # where the Dockerfile installs the lock file's packages


def release_name(machine: str = "") -> str:
    """Such as SimpleIRC-9.51-linux-x86_64."""
    return f"{NAME}-{VERSION}-linux-{machine or platform.machine()}"


def archive_name(machine: str = "") -> str:
    return release_name(machine) + ".tar.gz"


def docker() -> str:
    found = shutil.which("docker")
    if found is None:
        raise SystemExit("Docker is not installed, or not on the PATH. The Linux build runs inside it.")
    return found


def build_image() -> None:
    """The Debian to build in, made once and then reused while nothing in it changes."""
    with tempfile.TemporaryDirectory(prefix="simpleirc-linux-") as folder:
        context = Path(folder)
        shutil.copyfile(TOOLS / "Dockerfile", context / "Dockerfile")
        shutil.copyfile(HERE / "requirements-build.txt", context / "requirements-build.txt")
        subprocess.run([docker(), "build", "-t", IMAGE, str(context)], check=True)


def build_in_container(dist: Path) -> Path:
    """Runs this script inside the image, with the code read only. Returns the archive."""
    dist.mkdir(parents=True, exist_ok=True)
    # On Linux and macOS the files it makes are yours; Docker on Windows does that itself.
    user = ["--user", "builder"]
    if sys.platform != "win32":
        user = ["--user", f"{os.getuid()}:{os.getgid()}"]  # pyright: ignore[reportAttributeAccessIssue]
    subprocess.run(
        [
            docker(),
            "run",
            "--rm",
            *user,
            "--env",
            "HOME=/tmp",
            "--env",
            "PYTHONDONTWRITEBYTECODE=1",
            "--volume",
            f"{HERE}:/src:ro",
            "--volume",
            f"{dist}:/out",
            IMAGE,
            str(VENV / "bin" / "python"),
            "/src/build_linux.py",
            "--inside",
            "/out",
        ],
        check=True,
    )
    archives = sorted(dist.glob(f"{NAME}-{VERSION}-linux-*.tar.gz"))
    if not archives:
        raise SystemExit("The build in Docker made no archive.")
    return archives[-1]


def run_pyinstaller(work: Path) -> Path:
    """The SimpleIRC folder, made by PyInstaller from SimpleIRC-linux.spec."""
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--distpath",
            str(work / "dist"),
            "--workpath",
            str(work / "build"),
            str(HERE / "SimpleIRC-linux.spec"),
        ],
        check=True,
    )
    return work / "dist" / NAME


def strip_wx(program: Path) -> None:
    """wxPython built from source keeps its debugging information, over 200 MB of it.
    Only that is taken out, and only from wxPython's own files: the speech library's
    were already made smaller, and stripping them again could spoil them."""
    files = sorted((program / "_internal" / "wx").glob("*.so*"))
    subprocess.run(["strip", "--strip-debug", *map(str, files)], check=True)


def check_program(program: Path) -> None:
    """--check, on a hidden screen with a session bus of its own, as a desktop would have."""
    command = ["dbus-run-session", "--", "xvfb-run", "-a", str(program), "--check"]
    result = subprocess.run(command, timeout=180)
    if result.returncode != 0:
        raise SystemExit(f"{program.name} --check failed (exit code {result.returncode}).")
    print(f"{program.name} --check passed.")


def assemble(program: Path, release: Path) -> None:
    """The release folder: install.sh, the SimpleIRC folder, the documents and licences.
    The release notes also go beside the program itself, where /whatsnew reads them."""
    release.mkdir(parents=True)
    shutil.copytree(program, release / NAME, symlinks=True)
    shutil.copyfile(HERE / "RELEASE-NOTES.md", release / NAME / "RELEASE-NOTES.md")
    for name in DOCUMENTS:
        shutil.copyfile(HERE / name, release / name)
    copy_licences(release / "licenses")
    shutil.copyfile(TOOLS / "install.sh", release / "install.sh")
    (release / "install.sh").chmod(0o755)


def is_runnable(path: Path, member: tarfile.TarInfo) -> bool:
    return member.isdir() or path.name in ("install.sh", NAME) or ".so" in path.name


def pack(release: Path, archive: Path) -> Path:
    """release as archive, everyone's to read, the programs and folders runnable, and
    nobody named as its owner."""

    def tidy(member: tarfile.TarInfo) -> tarfile.TarInfo:
        member.uid = member.gid = 0
        member.uname = member.gname = ""
        if not member.issym():
            member.mode = 0o755 if is_runnable(Path(member.name), member) else 0o644
        return member

    partial = archive.with_name(archive.name + ".part")
    with tarfile.open(partial, "w:gz") as tar:
        tar.add(release, arcname=release.name, filter=tidy)
    partial.replace(archive)
    return archive


def inside(out: Path) -> None:
    """What runs in the container: build, check, assemble and pack, into out."""
    check_locked()
    with tempfile.TemporaryDirectory(prefix="simpleirc-build-") as folder:
        work = Path(folder)
        program = run_pyinstaller(work)
        strip_wx(program)
        check_program(program / NAME)
        release = work / release_name()
        assemble(program, release)
        archive = pack(release, out / archive_name())
    print("Packed", archive.name)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--inside", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.inside:
        if sys.platform != "linux":
            raise SystemExit("--inside is for the build inside Docker.")
        inside(args.inside)
        return
    build_image()
    dist = HERE / "dist"
    archive = build_in_container(dist)
    sums = write_checksums([archive])
    write_latest_version(dist)
    print(sums.read_text(encoding="utf-8"), end="")
    print("Built", archive)


if __name__ == "__main__":
    main()
