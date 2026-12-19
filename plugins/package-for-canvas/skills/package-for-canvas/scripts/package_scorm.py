#!/usr/bin/env python3
"""Packages a static dashboard folder as a SCORM 1.2 ZIP to upload to a Canvas course.

    python3 package_scorm.py <folder> [<output.zip>] [--title "Course-facing title"]

Leaves the folder unchanged. In the ZIP it adds imsmanifest.xml and scorm-completion.js,
a small script that tells Canvas the dashboard was opened (nothing else is recorded),
and loads that script from index.html. Checks that the folder will work inside Canvas
first: index.html at the root, relative paths, no http:// links, nothing hidden or secret.
Standard library only; reads only the folder and makes no network requests.
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

BRIDGE_NAME = "scorm-completion.js"

# Finds the LMS's SCORM 1.2 API, marks the activity completed, and closes the session
# when the page goes away. Outside an LMS it does nothing.
BRIDGE = """// Tells the LMS (SCORM 1.2) that this page was opened. Records nothing else.
(function () {
  var win = window, api = null;
  for (var hops = 0; win && hops < 10 && !api; hops++) {
    try { api = win.API || null; } catch (e) {}
    if (win.parent === win) break;
    win = win.parent;
  }
  if (!api && window.opener) { try { api = window.opener.API || null; } catch (e) {} }
  if (!api || String(api.LMSInitialize("")) !== "true") return;
  api.LMSSetValue("cmi.core.lesson_status", "completed");
  api.LMSCommit("");
  var done = false;
  function finish() { if (done) return; done = true; api.LMSCommit(""); api.LMSFinish(""); }
  window.addEventListener("pagehide", finish);
  window.addEventListener("beforeunload", finish);
})();
"""

MANIFEST = """<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier={ident} version="1.0"
  xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2"
  xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.imsproject.org/xsd/imscp_rootv1p1p2 imscp_rootv1p1p2.xsd
                      http://www.imsglobal.org/xsd/imsmd_rootv1p2p1 imsmd_rootv1p2p1.xsd
                      http://www.adlnet.org/xsd/adlcp_rootv1p2 adlcp_rootv1p2.xsd">
  <metadata>
    <schema>ADL SCORM</schema>
    <schemaversion>1.2</schemaversion>
  </metadata>
  <organizations default="org1">
    <organization identifier="org1">
      <title>{title}</title>
      <item identifier="item1" identifierref="res1">
        <title>{title}</title>
      </item>
    </organization>
  </organizations>
  <resources>
    <resource identifier="res1" type="webcontent" adlcp:scormtype="sco" href="index.html">
{files}
    </resource>
  </resources>
</manifest>
"""

SKIP_FILES = {".ds_store", "thumbs.db", "desktop.ini"}
SKIP_DIRS = {"node_modules", "__pycache__"}
SECRET_NAMES = {"credentials.json", "secrets.json", "local.settings.json", "appsettings.json",
                "id_rsa", "id_ed25519"}
SECRET_EXTS = {"pem", "key", "pfx", "p12"}
TEXT_EXTS = {"html", "htm", "css", "js", "mjs"}
ROOT_ABSOLUTE = re.compile(r"""(?:\b(?:src|href)\s*=\s*["']|url\(\s*["']?|fetch\(\s*["'])/(?!/)""", re.I)
PLAIN_HTTP = re.compile(r"""(?:\b(?:src|href)\s*=\s*["']|url\(\s*["']?|fetch\(\s*["'])http://""", re.I)
MAX_ZIP = 500 * 1024 * 1024


def collect(root: Path, out: Path) -> tuple[list[tuple[Path, str]], list[str]]:
    files, problems = [], []
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if any(p.startswith(".") or p.lower() in SKIP_DIRS for p in rel_parts):
            continue
        if path.is_dir() or path.name.lower() in SKIP_FILES or path.resolve() == out:
            continue
        rel = "/".join(rel_parts)
        ext = path.suffix.lower().lstrip(".")
        if path.is_symlink():
            problems.append(f"{rel}: symbolic links are not allowed")
        elif path.name.lower() in SECRET_NAMES or ext in SECRET_EXTS or path.name.lower().startswith(".env"):
            problems.append(f"{rel}: looks like a credentials or configuration file; remove it")
        elif rel.lower() in ("imsmanifest.xml", BRIDGE_NAME):
            problems.append(f"{rel}: the script writes this file itself; remove it from the folder")
        elif ext == "zip":
            problems.append(f"{rel}: remove ZIP files from the folder")
        else:
            if ext in TEXT_EXTS:
                text = path.read_text(encoding="utf-8", errors="replace")
                if ROOT_ABSOLUTE.search(text):
                    problems.append(f"{rel}: a path starts with '/'; use relative paths (data/x.json, not /data/x.json)")
                if PLAIN_HTTP.search(text):
                    problems.append(f"{rel}: loads something over http://; Canvas blocks it, use https://")
            files.append((path, rel))
    return files, problems


def main() -> int:
    ap = argparse.ArgumentParser(description="Package a static dashboard as SCORM 1.2 for Canvas.")
    ap.add_argument("folder", type=Path)
    ap.add_argument("output", type=Path, nargs="?")
    ap.add_argument("--title", help="title shown in Canvas (default: the page's <title>)")
    args = ap.parse_args()

    root = args.folder.resolve()
    out = (args.output or Path(f"{root.name}-scorm.zip")).resolve()
    index = root / "index.html"
    if not index.is_file():
        print(f"error: {index} not found. The folder must contain index.html directly.")
        return 1
    html = index.read_text(encoding="utf-8")
    if not re.search(r"</head\s*>", html, re.I):
        print("error: index.html has no </head>; add a <head> section.")
        return 1

    files, problems = collect(root, out)
    if problems:
        print("Not packaged. Fix these first:")
        for p in problems:
            print(f"  - {p}")
        return 1

    match = re.search(r"<title[^>]*>(.*?)</title\s*>", html, re.I | re.S)
    title = (args.title or (match.group(1).strip() if match else "") or root.name).strip()
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "dashboard"
    html = re.sub(r"</head\s*>", f'<script src="{BRIDGE_NAME}"></script>\n</head>', html, count=1, flags=re.I)

    names = sorted([rel for _, rel in files] + [BRIDGE_NAME])
    manifest = MANIFEST.format(
        ident=quoteattr(f"{slug}-scorm12"),
        title=escape(title),
        files="\n".join(f"      <file href={quoteattr(n)}/>" for n in names),
    )

    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("imsmanifest.xml", manifest)
        zf.writestr(BRIDGE_NAME, BRIDGE)
        for path, rel in files:
            if rel == "index.html":
                zf.writestr(rel, html)
            else:
                zf.write(path, rel)
    size = out.stat().st_size
    print(f'Packaged {len(files)} files as SCORM 1.2 ("{title}") into {out} ({size:,} bytes).')
    if size > MAX_ZIP:
        print("warning: over 500 MB; Canvas may refuse the upload.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
