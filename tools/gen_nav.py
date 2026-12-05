#!/usr/bin/env python3
"""Regenerate the `nav:` block of mkdocs.yml from the front matter in docs/.

Order is Hugo's: `weight` ascending (pages without one sort last), ties broken
by path so the order does not change when titles are translated. Entry titles
are each page's `linkTitle` (falling back to `title`), so translating the front
matter is all a translator has to do; mkdocs.yml needs no hand edit.

Usage: gen_nav.py [--docs docs] [--config mkdocs.yml]
The block between the BEGIN/END GENERATED NAV markers is replaced in place.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

BEGIN = "# BEGIN GENERATED NAV (tools/gen_nav.py) - do not edit by hand"
END = "# END GENERATED NAV"


def front_matter(path: Path) -> dict:
    text = path.read_text()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    fm = {}
    if m:
        for key in ("title", "linkTitle", "weight"):
            k = re.search(rf"^{key}:\s*(.+)$", m.group(1), re.M)
            if k:
                fm[key] = k.group(1).strip().strip('"').strip("'")
    return fm


def label(path: Path) -> str:
    fm = front_matter(path)
    return fm.get("linkTitle") or fm.get("title") or path.stem


def weight(path: Path) -> int:
    w = front_matter(path).get("weight")
    return int(w) if w and w.lstrip("-").isdigit() else 10**6


def entries(docs: Path, directory: Path) -> list[tuple[int, str, object]]:
    """(weight, sort path, entry) for each child page / sub-section."""
    out = []
    for child in sorted(directory.iterdir()):
        if child.is_dir():
            idx = child / "index.md"
            if not idx.exists():
                continue
            out.append((weight(idx), child.name, (label(idx), section(docs, child))))
        elif child.suffix == ".md" and child.name != "index.md":
            out.append((weight(child), child.name, (label(child), child.relative_to(docs).as_posix())))
    return sorted(out, key=lambda e: (e[0], e[1]))


def section(docs: Path, directory: Path) -> list:
    items: list = [(None, (directory / "index.md").relative_to(docs).as_posix())]
    items += [e[2] for e in entries(docs, directory)]
    return items


def render(items: list, indent: int) -> list[str]:
    pad = " " * indent
    lines = []
    for title, target in items:
        if isinstance(target, list):
            lines.append(f"{pad}- {json.dumps(title, ensure_ascii=False)}:")
            lines += render(target, indent + 4)
        elif title is None:
            lines.append(f"{pad}- {target}")
        else:
            lines.append(f"{pad}- {json.dumps(title, ensure_ascii=False)}: {target}")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", type=Path, default=Path("docs"))
    ap.add_argument("--config", type=Path, default=Path("mkdocs.yml"))
    a = ap.parse_args()
    docs = a.docs
    top = [(label(docs / "index.md"), "index.md")]
    top += [e[2] for e in entries(docs, docs)]
    block = "\n".join([BEGIN, "nav:"] + render(top, 2) + [END])
    cfg = a.config.read_text()
    pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
    assert pattern.search(cfg), "markers not found in mkdocs.yml"
    a.config.write_text(pattern.sub(lambda _: block, cfg))
    print(f"nav written: {len(top)} top-level entries")


if __name__ == "__main__":
    main()
