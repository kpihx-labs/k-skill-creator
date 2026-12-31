#!/usr/bin/env python3
"""Zero-PII, zero-secret and k-ui design-kernel guard for skill repos.

    python3 scripts/check_skill_pii.py <skill_dir> [--json report.json]

Scans text and Office/PDF metadata for personal data, secrets, hardcoded
workstation paths and em-dashes, and (for authoring/visual skills) verifies
k-ui Law 5, litote discipline, OS-first policy and engine-choice markers.
No personal names or secret values are embedded in this script.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import zipfile

TEXT_EXT = {
    ".md",
    ".py",
    ".sh",
    ".css",
    ".html",
    ".js",
    ".mjs",
    ".ts",
    ".tsx",
    ".jsx",
    ".json",
    ".tex",
    ".txt",
    ".rst",
    ".adoc",
    ".bib",
    ".yaml",
    ".yml",
    ".toml",
    ".makefile",
    ".gitignore",
}
SECRET_FILENAME = re.compile(
    r"(?:^|[-_.])(?:env|secret|credential|private[_-]?key)(?:$|[-_.])", re.IGNORECASE
)
HARDCODED_HOME = re.compile(r"/home/[a-z][a-z0-9_-]+", re.IGNORECASE)
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<!\d)0[1-9](?:[ .-]?\d{2}){4}(?!\d)")
SECRET_VALUE = re.compile(
    r"(?:AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|glpat-[A-Za-z0-9_-]{16,}|"
    r"sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:password|passwd|api[_-]?key|secret[_-]?key)\s*[:=]\s*['\"][^'\"]{8,}['\"])",
    re.IGNORECASE,
)
SAFE_EMAIL_HOSTS = {"example.com", "example.org", "example.net", "localhost"}
SIGNATURE_ASSET = re.compile(
    r"(?:signature|sign_[a-z]+)\.(?:png|jpg|jpeg|webp)$", re.IGNORECASE
)
VISUAL_SCOPES = {"content-authoring", "templates-workflow", "operations-visual", "web"}
FORBIDDEN_PII_XML = re.compile(
    r"<(?:dc:creator|cp:lastModifiedBy)>([^<]+)</>", re.IGNORECASE
)
GENERIC_AUTHORS = {
    "template",
    "k-presentation",
    "k-pdf",
    "k-tex",
    "kpihx",
    "kpihx-labs",
    "author",
    "anonymous",
    "n/a",
    "",
}


def scan_text(text: str, rel: str) -> list[str]:
    issues: list[str] = []
    for n, line in enumerate(text.splitlines(), 1):
        loc = f"{rel}:{n}"
        if HARDCODED_HOME.search(line):
            issues.append(f"{loc}: hardcoded /home/<user> path")
        for m in EMAIL.finditer(line):
            addr = m.group(0)
            host = addr.split("@", 1)[1].lower()
            if (
                host in SAFE_EMAIL_HOSTS
                or addr.startswith("git@")
                or host in {"github.com", "gitlab.com"}
            ):
                continue
            issues.append(f"{loc}: real-looking email address")
        if PHONE.search(line) and "00000000" not in line:
            issues.append(f"{loc}: real-looking phone number")
        if SECRET_VALUE.search(line):
            issues.append(f"{loc}: possible secret token or private key")
        if "\u2014" in line:
            issues.append(f"{loc}: em-dash U+2014 (k-ui Law 2)")
    return issues


def scan_archive(path: pathlib.Path, rel: str) -> list[str]:
    issues: list[str] = []
    if path.suffix.lower() not in {".pptx", ".docx", ".xlsx"}:
        return issues
    try:
        with zipfile.ZipFile(path) as z:
            core = z.read("docProps/core.xml").decode("utf-8", errors="ignore")
    except (zipfile.BadZipFile, KeyError, OSError):
        return issues
    for author in FORBIDDEN_PII_XML.findall(core):
        if author.strip().lower() not in GENERIC_AUTHORS and "kπ" not in author.lower():
            issues.append(f"{rel}: personal author metadata in docProps/core.xml")
    return issues


def scan(root: pathlib.Path) -> dict:
    root = pathlib.Path(root).resolve()
    issues: list[str] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or ".git" in p.relative_to(root).parts:
            continue
        rel = str(p.relative_to(root))
        if SECRET_FILENAME.search(p.name):
            issues.append(f"{rel}: secret/env filename")
        if SIGNATURE_ASSET.search(p.name):
            issues.append(f"{rel}: personal signature image asset")
        if p.suffix.lower() in TEXT_EXT:
            issues.extend(
                scan_text(p.read_text(encoding="utf-8", errors="ignore"), rel)
            )
        issues.extend(scan_archive(p, rel))

    skill_md = root / "SKILL.md"
    markers: dict[str, bool] = {}
    if skill_md.is_file():
        text = skill_md.read_text(encoding="utf-8", errors="ignore")
        fm = (
            text.split("---", 2)[1]
            if text.startswith("---") and text.count("---") >= 2
            else ""
        )
        scope = re.search(r"^\s*scope\s*:\s*(\S+)", fm, re.MULTILINE)
        scope_val = scope.group(1) if scope else ""
        lower = text.lower()
        is_visual = scope_val in VISUAL_SCOPES or any(
            k in lower
            for k in ("slide", "presentation", "pdf", "latex", "ui", "web page")
        )
        if is_visual:
            markers = {
                "k-ui": "k-ui" in lower,
                "litote": "litote" in lower,
                "os-first": ("os-first" in lower or "prefers-color-scheme" in lower),
                "law5": ("cherry-picking" in lower or "law 5" in lower),
                "zero-pii": ("pii" in lower or "secret" in lower),
            }
            if "slide" in lower or "presentation" in lower:
                markers["engine-choice"] = "pi-ui-html" in lower and "pptx" in lower
                markers["locked-litote"] = (
                    "litote.py" in lower or "non-relaxable" in lower
                )
            for key, ok in markers.items():
                if not ok:
                    issues.append(
                        f"SKILL.md: missing required k-ui design-kernel marker '{key}'"
                    )
        if "license:" in fm:
            lic = re.search(r"^\s*license\s*:\s*(\S+)", fm, re.MULTILINE)
            license_txt = root / "LICENSE.txt"
            if lic and lic.group(1) == "Apache-2.0" and not license_txt.is_file():
                issues.append("SKILL.md declares Apache-2.0 but LICENSE.txt is missing")
    return {"root": str(root), "markers": markers, "issues": issues, "ok": not issues}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("skill", type=pathlib.Path, default=pathlib.Path("."), nargs="?")
    ap.add_argument("--json", type=pathlib.Path, default=None)
    args = ap.parse_args(argv)
    result = scan(args.skill)
    if args.json:
        args.json.write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    if result["issues"]:
        print(f"[check_skill_pii] FAILED ({len(result['issues'])} issue(s)):")
        for item in result["issues"]:
            print("  - " + item)
        return 1
    print(
        f"[check_skill_pii] CLEAN: {result['root']} "
        f"(markers: {', '.join(result['markers']) or 'n/a'})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
