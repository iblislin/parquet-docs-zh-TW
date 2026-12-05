#!/usr/bin/env python3
"""Build the English source tree (src-en/) from the two upstream repositories.

Inputs
  --site    checkout of apache/parquet-site   (branch `production`)
  --format  checkout of apache/parquet-format (the commit the site pins as the
            submodule `assets/parquet-format`)
  --out     root of this repository

What it does (see README.md, "Updating from upstream"):
  * mirrors content/en/docs/ into src-en/ with lowercase-hyphen path names
    (`File Format/Data Pages/_index.md` -> `file-format/data-pages/index.md`)
  * strips the ASF licence comment from the front matter (it lives in the
    repo-level LICENSE / NOTICE) and keeps title / linkTitle / weight /
    description
  * resolves the Hugo shortcodes:
      parquet-format      -> inlines the referenced parquet-format file
      format-versions     -> Markdown table rendered from data/implementations
      implementation-status -> Markdown tables rendered from data/implementations
      youtube             -> an <iframe> embed
  * rewrites links (Hugo URLs, sibling spec files, images) to relative paths
  * gives every heading an explicit `{#id}` so anchors survive translation
  * writes SLUG-MAPPING.md and copies the images that the pages reference

Run it with the Python from `requirements.txt` (needs PyYAML).
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import shutil
import sys
from pathlib import Path

import yaml

KEEP_KEYS = ("title", "linkTitle", "weight", "description")
IMAGE_EXT = (".png", ".gif", ".svg", ".jpg", ".jpeg")


# ----------------------------------------------------------------- slugs ---
def slug_part(part: str) -> str:
    return re.sub(r"\s+", "-", part.strip().lower())


def slug_path(rel: Path) -> str:
    parts = list(rel.parts)
    last = "index.md" if parts[-1] == "_index.md" else slug_part(parts[-1])
    return "/".join([slug_part(p) for p in parts[:-1]] + [last])


def url_of(new_rel: str) -> str:
    """Hugo URL (under /docs/) of a page given its src-en path."""
    p = new_rel[:-3]
    if p == "index":
        return "/docs/"
    if p.endswith("/index"):
        return "/docs/" + p[: -len("index")]
    return "/docs/" + p + "/"


# ----------------------------------------------------------- front matter ---
def split_front_matter(text: str) -> tuple[list[str], str]:
    lines = text.split("\n")
    assert lines[0].strip() == "---", "no front matter"
    end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    return lines[1:end], "\n".join(lines[end + 1:])


def clean_front_matter(fm_lines: list[str]) -> str:
    """Drop the licence comment and every key not in KEEP_KEYS."""
    out: list[str] = []
    keep = False
    for line in fm_lines:
        if line.startswith("#") or not line.strip():
            continue
        m = re.match(r"^([A-Za-z_]+):", line)
        if m:  # new top-level key
            keep = m.group(1) in KEEP_KEYS
        if keep:
            out.append(line.rstrip())
    return "---\n" + "\n".join(out) + "\n---\n"


def fm_value(fm: str, key: str) -> str | None:
    m = re.search(rf"^{key}:\s*(.+)$", fm, re.M)
    return m.group(1).strip().strip('"') if m else None


# --------------------------------------------------------------- fences ---
def split_fences(text: str) -> list[tuple[bool, str]]:
    """Split into (is_code, chunk) so rewrites skip fenced code blocks."""
    chunks: list[tuple[bool, str]] = []
    cur: list[str] = []
    in_code = False
    fence = ""
    for line in text.split("\n"):
        m = re.match(r"^\s*(```+|~~~+)", line)
        if m and not in_code:
            if cur:
                chunks.append((False, "\n".join(cur)))
            cur, in_code, fence = [line], True, m.group(1)[:3]
        elif in_code and line.strip().startswith(fence):
            cur.append(line)
            chunks.append((True, "\n".join(cur)))
            cur, in_code = [], False
        else:
            cur.append(line)
    if cur:
        chunks.append((in_code, "\n".join(cur)))
    return chunks


def _join(chunks, fn) -> str:
    # chunks were produced by splitting on "\n", re-join with "\n"
    return "\n".join(c if code else fn(c) for code, c in chunks)


# --------------------------------------------------------- heading anchors ---
def gh_slug(text: str) -> str:
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    t = re.sub(r"<[^>]+>", "", t)
    t = t.replace("`", "").replace("*", "")
    t = t.strip().lower()
    t = re.sub(r"[^\w\- ]", "", t)
    return t.replace(" ", "-")


def add_heading_ids(body: str) -> str:
    seen: dict[str, int] = {}

    def do(chunk: str) -> str:
        out = []
        for line in chunk.split("\n"):
            m = re.match(r"^(#{1,6})[ \t]+(.*?)[ \t]*$", line)
            if m and "{#" not in line:
                hashes, text = m.groups()
                text = re.sub(r"[ \t]+#+$", "", text)
                base = gh_slug(text) or "section"
                n = seen.get(base, 0)
                seen[base] = n + 1
                ident = base if n == 0 else f"{base}-{n}"
                line = f"{hashes} {text} {{#{ident}}}"
            out.append(line)
        return "\n".join(out)

    return _join(split_fences(body), do)


# ------------------------------------------------------------------ links ---
LINK_RE = re.compile(r"(\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
REFDEF_RE = re.compile(r"^(\[[^\]]+\]:\s*)(\S+)", re.M)


class Rewriter:
    def __init__(self, url_to_new: dict[str, str], fmt_to_new: dict[str, str],
                 format_sha: str):
        self.url_to_new = url_to_new
        self.fmt_to_new = fmt_to_new
        self.format_sha = format_sha

    def rel(self, from_new: str, to_new: str) -> str:
        return posixpath.relpath(to_new, posixpath.dirname(from_new) or ".")

    def target(self, from_new: str, dest: str, hugo_url: str | None) -> str:
        if re.match(r"^[a-z][a-z0-9+.-]*:", dest) or dest.startswith("#"):
            return dest
        path, _, frag = dest.partition("#")
        frag = f"#{frag}" if frag else ""
        # images
        if path.lower().endswith(IMAGE_EXT):
            name = posixpath.basename(path)
            return self.rel(from_new, f"images/{name}") + frag
        # spec files of apache/parquet-format living next to the page text
        base = posixpath.basename(path)
        if path in self.fmt_to_new or (base in self.fmt_to_new and "/" not in path):
            return self.rel(from_new, self.fmt_to_new[base]) + frag
        if path.startswith("src/"):
            return (f"https://github.com/apache/parquet-format/blob/"
                    f"{self.format_sha}/{path}{frag}")
        # Hugo site URLs
        if path.startswith("/docs"):
            u = posixpath.normpath(path) + "/"
        elif path.endswith("/") or "." not in posixpath.basename(path):
            u = posixpath.normpath(posixpath.join(hugo_url or "/docs/", path)) + "/"
        else:
            u = None
        if u:
            u = u if u.endswith("/") else u + "/"
            if u == "/docs//":
                u = "/docs/"
            if u in self.url_to_new:
                return self.rel(from_new, self.url_to_new[u]) + frag
            raise SystemExit(f"{from_new}: unresolved Hugo link {dest!r} -> {u}")
        if path.endswith(".md"):  # sibling page written as file name
            cand = posixpath.normpath(posixpath.join(posixpath.dirname(from_new), path.lower()))
            return posixpath.relpath(cand, posixpath.dirname(from_new) or ".") + frag
        return dest

    def apply(self, body: str, from_new: str, hugo_url: str | None) -> str:
        def do(chunk: str) -> str:
            chunk = LINK_RE.sub(
                lambda m: m.group(1) + self.target(from_new, m.group(2), hugo_url) + m.group(3),
                chunk)
            chunk = REFDEF_RE.sub(
                lambda m: m.group(1) + self.target(from_new, m.group(2), hugo_url), chunk)
            return chunk
        return _join(split_fences(body), do)


# ------------------------------------------------------- inline markdown ---
def cell(text) -> str:
    s = "" if text is None else str(text)
    s = re.sub(r"\s*\n\s*", " ", s.strip())
    return s.replace("|", "\\|")


def table(header: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(cell(h) for h in header) + " |",
           "|" + "|".join(" --- " for _ in header) + "|"]
    for r in rows:
        out.append("| " + " | ".join(cell(c) for c in r) + " |")
    return "\n".join(out)


# --------------------------------------------------------------- data ---
class Data:
    def __init__(self, site: Path):
        d = site / "data" / "implementations"
        self.categories = yaml.safe_load((d / "categories.yaml").read_text())
        self.engines = yaml.safe_load((d / "engines.yaml").read_text())
        self.legend = yaml.safe_load((d / "legend.yaml").read_text())
        self.releases = {str(k): v for k, v in
                         yaml.safe_load((d / "parquet-format-releases.yaml").read_text()).items()}
        self.features = {}
        for c in self.categories:
            f = d / "features" / f"{c['id']}.yaml"
            if f.exists():
                self.features[c["id"]] = yaml.safe_load(f.read_text())
        self.support = {}
        for e in self.engines:
            f = d / "support" / f"{e['id']}.yaml"
            if f.exists():
                self.support[e["id"]] = yaml.safe_load(f.read_text())

    def release(self, released_in) -> dict:
        r = self.releases.get(str(released_in))
        if not r:
            raise SystemExit(f"missing parquet-format release metadata for {released_in!r}")
        return r


def render_format_versions(data: Data, table_name: str) -> str:
    assert table_name in ("forward_incompatible", "forward_compatible")
    feats = []
    for c in data.categories:
        fd = data.features.get(c["id"])
        if not fd:
            continue
        for f in fd["features"]:
            if f.get("compatibility") != table_name:
                continue
            parts = str(f["released_in"]).split(".")
            nums = [int(p) for p in parts] + [0] * (3 - len(parts))
            feats.append(((nums[0], nums[1], nums[2], f["id"]), f))
    feats.sort(key=lambda x: x[0], reverse=True)
    rows = []
    for _, f in feats:
        name = f.get("version_display_name") or f["display_name"]
        url = f.get("feature_url") or f.get("spec_url")
        rel = data.release(f["released_in"])
        rows.append([
            f"[{name}]({url})" if url else name,
            f"[{f['released_in']}](https://github.com/apache/parquet-format/releases/tag/{rel['tag']})",
            f"[{rel['source_display']}]({rel['source_url']})",
            f.get("prs") or "",
            f.get("approval") or "",
            f.get("version_note") or "",
        ])
    return table(["Feature", "Release", "Source", "PRs", "Approved", "Notes"], rows)


def render_implementation_status(data: Data) -> str:
    out: list[str] = []
    engines = data.engines
    legend = data.legend["symbols"]

    def eng_release(engine, version):
        return ((engine.get("versions") or {}).get("releases") or {}).get(str(version))

    for cat in data.categories:
        cid = cat["id"]
        fd = data.features.get(cid)
        if not fd:
            continue
        out.append(f"### {cat['name']} {{#{cid}}}\n")
        if cat.get("description"):
            out.append(cat["description"] + "\n")
            if cat.get("spec_url"):
                out.append(f"[`{posixpath.basename(cat['spec_url'])}`]({cat['spec_url']})\n")
            if cat.get("spec_doc_url"):
                out.append(f"[{posixpath.basename(cat['spec_doc_url'])}]({cat['spec_doc_url']})\n")
        notes: list[str] = []

        def note_idx(text: str) -> int:
            if text not in notes:
                notes.append(text)
            return notes.index(text)

        rows = []
        for f in fd["features"]:
            if f.get("implementation_status") is False:
                continue
            first = f"[{f['display_name']}]({f['spec_url']})" if f.get("spec_url") else f["display_name"]
            if f.get("release_date"):
                year = str(f["release_date"])[:4]
                rel = data.release(f["released_in"])
                first += (f" <span class=\"format-version\">([{year}]"
                          f"(https://github.com/apache/parquet-format/releases/tag/{rel['tag']}))</span>")
            if f.get("note"):
                k = note_idx(f["note"])
                first += f" [<sup>{k + 1}</sup>](#note-{cid}-{k})"
            row = [first]
            for eng in engines:
                sd = data.support.get(eng["id"])
                sup = (sd.get("support") or {}).get(f["id"]) if sd else None
                status = sup["status"] if sup else "unknown"
                display = legend[status]["display"]
                notes_ref = ""
                url = ""
                earlier = ""
                if sup:
                    if sup.get("note"):
                        k = note_idx(sup["note"])
                        notes_ref = f" [({k + 1})](#note-{cid}-{k})"
                    since = None
                    rv, wv = sup.get("since_version_read"), sup.get("since_version_write")
                    if status == "full":
                        if rv and wv:
                            rr, wr = eng_release(eng, rv), eng_release(eng, wv)
                            rd = rr["release_date"] if rr else ""
                            wd = wr["release_date"] if wr else ""
                            if rd and wd:
                                if wd > rd:
                                    since = wv
                                    if str(rv) != str(wv):
                                        earlier = f"<sup>[R]({rr['release_notes_url']})</sup>"
                                elif wd < rd:
                                    since = rv
                                    if str(rv) != str(wv):
                                        earlier = f"<sup>[W]({wr['release_notes_url']})</sup>"
                                else:
                                    since = rv
                            elif rd:
                                since = rv
                            elif wd:
                                since = wv
                        elif rv:
                            since = rv
                        elif wv:
                            since = wv
                    elif status == "read" and rv:
                        since = rv
                    elif status == "write" and wv:
                        since = wv
                    if since:
                        r = eng_release(eng, since)
                        if r:
                            url = r.get("release_notes_url") or ""
                text = f"[{display}]({url}){earlier}" if url else display
                row.append(text + notes_ref)
            rows.append(row)
        out.append(table([cat["header"]] + [e["name"] for e in engines], rows) + "\n")
        if notes:
            out.append("**Notes:**\n")
            for k, n in enumerate(notes):
                out.append(f"<span id=\"note-{cid}-{k}\">({k + 1})</span>&nbsp;{n}\n")

    # ---- minimum version for read support, by year
    out.append("### Minimum Version for Read Support by Year {#read-support-by-year}\n")
    out.append("This table shows the minimum engine version required to read Parquet files using "
               "features introduced in each year. Only includes compression, encodings, physical "
               "types, and logical types. Features without a specified format version are assumed "
               "to have been added prior to 2023.\n")
    out.append("**Note:** This data was originally collected in December 2025, and not all data was "
               "backfilled. It is likely older releases of each engine support reading all features "
               "for 2023 and before. As volunteers have time they are invited to add more granular "
               "details on releases. Generally, versions are expected to be accurate for any year "
               "2025 and after.\n")
    excluded = ["encoding-bit-packed", "compression-lz4-deprecated", "compression-lzo",
                "logical-enum", "logical-uuid", "logical-bson", "logical-json", "logical-interval"]
    included = ["compressions", "encodings", "physical-types", "logical-types"]
    by_year: dict[str, list] = {"2023": [], "2024": [], "2025": [], "2026": []}
    excluded_names: list[str] = []
    for cat in data.categories:
        if cat["id"] not in included:
            continue
        fd = data.features.get(cat["id"])
        if not fd:
            continue
        for f in fd["features"]:
            if f.get("implementation_status") is False:
                continue
            if f["id"] in excluded:
                excluded_names.append(f["display_name"])
                continue
            rd = str(f.get("release_date") or "")
            year = rd[:4] if rd[:4] in ("2024", "2025", "2026") else "2023"
            by_year[year].append(f)
    if excluded_names:
        out.append("**Note:** The following features are excluded from this table: "
                   + ", ".join(excluded_names) + ".\n")

    rows = []
    for eng in engines:
        sd = data.support.get(eng["id"])
        row = [eng["display_name"]]
        cum_ver, cum_date, cum_missing, has_prior = "", "", [], False
        for year in ("2023", "2024", "2025", "2026"):
            min_ver, min_date, url = cum_ver, cum_date, ""
            missing = list(cum_missing) if has_prior else []
            if sd:
                for f in by_year[year]:
                    sup = (sd.get("support") or {}).get(f["id"])
                    if sup and sup["status"] in ("full", "read"):
                        fv, fdate = "", ""
                        vers = eng.get("versions") or {}
                        if sup.get("since_version_read"):
                            fv = str(sup["since_version_read"])
                            r = eng_release(eng, fv)
                            fdate = r["release_date"] if r else ""
                        elif vers.get("default"):
                            fv = str(vers["default"])
                            r = eng_release(eng, fv)
                            fdate = r["release_date"] if r else ""
                        if fv:
                            if not min_ver:
                                min_ver, min_date = fv, fdate
                            elif fdate and min_date and fdate > min_date:
                                min_ver, min_date = fv, fdate
                    else:
                        missing.append(f["display_name"])
                if min_ver:
                    r = eng_release(eng, min_ver)
                    if r:
                        url = r.get("release_notes_url") or ""
            cum_ver, cum_date = min_ver, min_date
            if missing:
                has_prior, cum_missing = True, missing
            if missing:
                row.append(f"<span class=\"status-none\" title=\"Missing: {', '.join(missing)}\">❌</span>")
            elif min_ver:
                txt = f"[{min_ver}]({url})" if url else min_ver
                if min_date:
                    txt += f"<br><small>({min_date})</small>"
                row.append(txt)
            else:
                row.append("-")
        rows.append(row)
    out.append(table(["Engine", "≤2023 Features", "2024 Features", "2025 Features",
                      "2026 Features"], rows) + "\n")
    return "\n".join(out)


# --------------------------------------------------------------- main ---
SHORTCODE_RE = re.compile(r"\{\{<\s*([\w-]+)\s*(.*?)\s*>\}\}")


def strip_format_file(text: str) -> str:
    text = re.sub(r"(?s)<!--.*?-->\n*", "", text, count=1)
    text = text.strip("\n\r ")
    # drop the leading title (ATX or setext): Hugo renders it from front matter
    text = re.sub(r"\A(?:#[ \t][^\n]*|[^\n]+\n=+[ \t]*\r?)(?:\n+|\Z)", "", text)
    return text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True, type=Path)
    ap.add_argument("--format", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--site-sha", required=True)
    ap.add_argument("--format-sha", required=True)
    a = ap.parse_args()

    docs = a.site / "content" / "en" / "docs"
    pages = sorted(p for p in docs.rglob("*.md"))
    mapping: dict[str, str] = {}
    for p in pages:
        mapping[str(p.relative_to(docs))] = slug_path(p.relative_to(docs))
    assert len(set(mapping.values())) == len(mapping), "slug collision"
    url_to_new = {url_of(v): v for v in mapping.values()}

    # spec file -> the page that embeds it
    fmt_to_new: dict[str, str] = {}
    for old, new in mapping.items():
        for m in SHORTCODE_RE.finditer((docs / old).read_text()):
            if m.group(1) == "parquet-format":
                fmt_to_new[m.group(2).strip().strip('"')] = new

    rw = Rewriter(url_to_new, fmt_to_new, a.format_sha)
    data = Data(a.site)
    src = a.out / "src-en"
    if src.exists():
        shutil.rmtree(src)
    used_images: set[str] = set()
    shortcodes_seen: dict[str, int] = {}

    for old, new in mapping.items():
        text = (docs / old).read_text()
        fm_lines, body = split_front_matter(text)
        fm = clean_front_matter(fm_lines)
        hugo_url = url_of(new)

        def expand(m: re.Match) -> str:
            name, args = m.group(1), m.group(2)
            shortcodes_seen[name] = shortcodes_seen.get(name, 0) + 1
            if name == "parquet-format":
                fname = args.strip().strip('"')
                content = strip_format_file((a.format / fname).read_text())
                # links inside the spec file are relative to parquet-format's root
                return rw.apply(content, new, hugo_url)
            if name == "format-versions":
                tn = re.search(r'table="([^"]+)"', args).group(1)
                return rw.apply(render_format_versions(data, tn), new, hugo_url)
            if name == "implementation-status":
                return rw.apply(render_implementation_status(data), new, hugo_url)
            if name == "youtube":
                vid = args.strip().strip('"')
                return (f'<iframe width="560" height="315" '
                        f'src="https://www.youtube.com/embed/{vid}" title="YouTube video" '
                        f'frameborder="0" allowfullscreen></iframe>')
            raise SystemExit(f"{old}: unhandled shortcode {name!r}")

        # Rewrite links only in hand-written text; the inlined spec files are
        # rewritten inside expand() (their relative links mean something else).
        placeholders: dict[str, str] = {}

        def stash(m: re.Match) -> str:
            key = f"@@SHORTCODE{len(placeholders)}@@"
            placeholders[key] = expand(m)
            return key

        body = SHORTCODE_RE.sub(stash, body)
        body = rw.apply(body, new, hugo_url)
        for k, v in placeholders.items():
            body = body.replace(k, v)
        body = add_heading_ids(body.strip("\n") + "\n")
        for img in re.findall(r"\(((?:\.\./)*(?:images/)[^)\s]+)\)", body):
            used_images.add(posixpath.basename(img))
        dest = src / new
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(fm + "\n" + body)

    # images (identical copies exist in both upstream repos; checked at build)
    (src / "images").mkdir(exist_ok=True)
    for name in sorted(used_images):
        cands = [a.site / "static" / "images" / name, a.format / "doc" / "images" / name]
        found = [c for c in cands if c.exists()]
        if not found:
            raise SystemExit(f"image {name} not found upstream")
        if len(found) == 2 and found[0].read_bytes() != found[1].read_bytes():
            raise SystemExit(f"image {name} differs between the two upstream repos")
        shutil.copy2(found[0], src / "images" / name)

    # mapping table
    lines = ["# Path mapping: upstream `content/en/docs/` to `src-en/`", "",
             "Generated by `tools/build_src_en.py`; do not edit by hand.", "",
             "| Upstream path (apache/parquet-site) | `src-en/` path | Official page |",
             "|---|---|---|"]
    for old, new in sorted(mapping.items(), key=lambda kv: kv[1]):
        lines.append(f"| `{old}` | `{new}` | <https://parquet.apache.org{url_of(new)}> |")
    lines += ["", "Spec files inlined from `apache/parquet-format`:", "",
              "| parquet-format file | Page that embeds it |", "|---|---|"]
    for f, new in sorted(fmt_to_new.items()):
        lines.append(f"| `{f}` | `{new}` |")
    (a.out / "SLUG-MAPPING.md").write_text("\n".join(lines) + "\n")
    (a.out / "upstream.json").write_text(json.dumps({
        "parquet-site": {"repo": "https://github.com/apache/parquet-site", "branch": "production",
                         "commit": a.site_sha},
        "parquet-format": {"repo": "https://github.com/apache/parquet-format",
                           "commit": a.format_sha,
                           "note": "commit pinned by parquet-site as assets/parquet-format"},
    }, indent=2) + "\n")
    print("pages:", len(mapping), "images:", sorted(used_images))
    print("shortcodes resolved:", shortcodes_seen)


if __name__ == "__main__":
    sys.exit(main())
