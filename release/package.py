#!/usr/bin/env python3
"""Build the two download packages of a release, dist/UEFPro-<version>-desktop.zip and -web.zip.

Files come from a commit, never from the working folder, so uncommitted changes and stray
files stay out. Two files exist only inside the packages and are kept next to this script:
DOC-TRUOC.txt (desktop) and uef-pro.css (web). {{VERSION}} and {{ICONS_VERSION}} in them are
filled in here. Needs Python 3.9+ and git, nothing to install.

Usage (from repo root):
  python3 release/package.py 1.3.0 --ref origin/main
"""
import argparse
import hashlib
import io
import json
import re
import subprocess
import tarfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def git(*args):
    run = subprocess.run(["git", "-C", str(ROOT), *args], stdout=subprocess.PIPE)
    if run.returncode:
        raise SystemExit(run.returncode)  # git has already printed the reason
    return run.stdout


def committed_files(ref):
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", ref))) as tar:
        return {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}


def folder(src, prefix, ext, target):
    """Every file under prefix with this extension, subfolders included, moved to target."""
    found = {target + name[len(prefix):]: data for name, data in src.items()
             if name.startswith(prefix) and name.endswith(ext)}
    if not found:
        raise SystemExit(f"no {ext} files in {prefix}")
    return found


def write(name, files, date):
    path = DIST / f"{name}.zip"
    with zipfile.ZipFile(path, "w") as z:
        for file in sorted(files):
            info = zipfile.ZipInfo(f"{name}/{file}", date)
            info.create_system = 3  # Unix, so the mode below counts wherever this runs
            info.external_attr = 0o100644 << 16  # the default 0600 would lock web servers out
            z.writestr(info, files[file], zipfile.ZIP_DEFLATED, 9)
    data = path.read_bytes()
    print(f"{path.relative_to(ROOT)}: {len(files)} files, {len(data)} bytes")
    print(f"  sha256 {hashlib.sha256(data).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description="Build the download packages of a release.")
    parser.add_argument("version", help="release number without the v, for example 1.3.0")
    parser.add_argument("--ref", default="HEAD", help="commit, branch or tag to package (default: HEAD)")
    args = parser.parse_args()

    commit, stamp, subject = git("log", "-1", "--format=%h%n%ct%n%s", args.ref).decode().split("\n")[:3]
    print(f"Packaging {args.version} from {commit} {subject}")
    src = committed_files(args.ref)
    if not re.search(rf"^## {re.escape(args.version)}$", src["documentation/CHANGELOG.md"].decode(), re.M):
        raise SystemExit(f'documentation/CHANGELOG.md in {commit} has no "## {args.version}" heading')

    icons_version = json.loads(src["icons/icons.json"])["version"]

    def template(name):
        text = src["release/" + name].decode()
        return text.replace("{{VERSION}}", args.version).replace("{{ICONS_VERSION}}", icons_version).encode()

    legal = {name: src[name] for name in ("OFL.txt", "AUTHOR.txt", "CONTRIBUTORS.txt")}
    desktop = {
        **legal,
        **folder(src, "fonts/ttf/", ".ttf", "TTF/"),
        **folder(src, "fonts/otf/", ".otf", "OTF/"),
        **folder(src, "fonts/variable/", ".ttf", "Variable/"),
        "Icons/UEFProIcons-Regular.ttf": src["fonts/icons/UEFProIcons-Regular.ttf"],
        # The byte order mark tells older Windows editors that the Vietnamese text is UTF-8.
        "Icons/DOC-TRUOC.txt": b"\xef\xbb\xbf" + template("DOC-TRUOC.txt"),
        **folder(src, "icons/svg/", ".svg", "Icons/SVG/"),
    }
    web = {
        **legal,
        "uef-pro.css": template("uef-pro.css"),
        **folder(src, "fonts/webfonts/", ".woff2", "fonts/"),
        "icons/UEFProIcons-Regular.woff2": src["fonts/icons/UEFProIcons-Regular.woff2"],
        "icons/uef-icons.css": src["fonts/icons/uef-icons.css"],
    }
    DIST.mkdir(exist_ok=True)
    date = time.gmtime(int(stamp))[:6]
    write(f"UEFPro-{args.version}-desktop", desktop, date)
    write(f"UEFPro-{args.version}-web", web, date)


if __name__ == "__main__":
    main()
