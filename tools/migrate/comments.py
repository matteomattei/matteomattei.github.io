"""Convert a Disqus XML export into static per-page JSON files.

Usage (from repo root):
    tools/migrate/.venv/bin/python tools/migrate/comments.py
"""
import gzip
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sanitize import sanitize  # noqa: E402

NS = {"d": "http://disqus.com", "i": "http://disqus.com/disqus-internals"}
DSQ_ID = "{http://disqus.com/disqus-internals}id"
SITE_HOSTS = {"matteomattei.com", "www.matteomattei.com", "matteomattei.github.io"}
ROOT = Path(__file__).resolve().parents[2]


EMAIL_RE = re.compile(r"([A-Za-z0-9._%+-])[A-Za-z0-9._%+-]*@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)")
TAG_RE = re.compile(r"(<[^>]*>)")


def mask_emails(text: str) -> str:
    return EMAIL_RE.sub(lambda m: f"{m.group(1)}***@{m.group(2)}", text)


def mask_html(html: str) -> str:
    """Mask emails in text nodes only, leaving tags and attributes untouched."""
    return "".join(p if p.startswith("<") else mask_emails(p) for p in TAG_RE.split(html))


def thread_path(link: str) -> str | None:
    parts = urlsplit((link or "").strip())
    if (parts.hostname or "").lower() not in SITE_HOSTS:
        return None
    path = parts.path or "/"
    if path.endswith("index.html"):
        path = path[: -len("index.html")]
    if not path.startswith("/"):
        path = "/" + path
    if not path.endswith("/"):
        path += "/"
    return path


def path_key(path: str) -> str:
    return path.strip("/").replace("/", "-")


def _text(node: ET.Element, tag: str) -> str:
    child = node.find(f"d:{tag}", NS)
    return (child.text or "").strip() if child is not None and child.text else ""


def _parse(xml_gz: Path):
    """Return (threads: key -> comments, orphans, first link per key)."""
    with gzip.open(xml_gz, "rb") as fh:
        root = ET.parse(fh).getroot()

    keys: dict[str, str] = {}
    links: dict[str, str] = {}
    for thread in root.findall("d:thread", NS):
        link = _text(thread, "link")
        keys[thread.get(DSQ_ID)] = thread_path(link) or link
        links.setdefault(keys[thread.get(DSQ_ID)], link)

    posts = root.findall("d:post", NS)
    hidden = {
        p.get(DSQ_ID)
        for p in posts
        if _text(p, "isDeleted") == "true" or _text(p, "isSpam") == "true"
    }
    threads: dict[str, list[dict]] = {}
    orphans = 0
    skipped = 0
    for post in posts:
        if post.get(DSQ_ID) in hidden:
            continue
        thread_el = post.find("d:thread", NS)
        key = keys.get(thread_el.get(DSQ_ID)) if thread_el is not None else None
        if not key:
            skipped += 1
            continue
        parent_el = post.find("d:parent", NS)
        parent = parent_el.get(DSQ_ID) if parent_el is not None else None
        if parent in hidden:
            parent = None
            orphans += 1
        author = post.find("d:author", NS)
        name = _text(author, "name") if author is not None else ""
        threads.setdefault(key, []).append({
            "id": post.get(DSQ_ID),
            "parent": parent,
            "name": mask_emails(name) or "Anonymous",
            "date": _text(post, "createdAt"),
            "html": mask_html(sanitize(post.findtext("d:message", default="", namespaces=NS))),
        })
    for items in threads.values():
        items.sort(key=lambda c: (c["date"], c["id"]))
    return threads, orphans, links, skipped


def extract(xml_gz: Path) -> dict[str, list[dict]]:
    """Visible comments by thread path (or raw link for foreign threads)."""
    return _parse(xml_gz)[0]


def build(xml_gz: Path, legacy_paths: set[str], out_dir: Path, report: Path) -> dict:
    threads, orphans, links, skipped = _parse(xml_gz)
    out_dir.mkdir(parents=True, exist_ok=True)
    mapped = {p: c for p, c in threads.items() if p in legacy_paths}
    unmapped = {p: c for p, c in threads.items() if p not in legacy_paths}
    for path, items in mapped.items():
        target = out_dir / f"{path_key(path)}.json"
        target.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    total = sum(len(c) for c in threads.values())
    counts = Counter({p: len(c) for p, c in mapped.items()})
    lines = [
        "# Disqus comments archive report", "",
        f"Total visible comments: {total}",
        f"Mapped to site paths: {sum(counts.values())}",
        f"Orphan replies: {orphans} (parent deleted or spam, kept with parent=null)",
        f"Posts skipped (thread id missing or unknown): {skipped}", "",
        "## Comments per path", "",
    ]
    lines += [f"- {n} `{p}`" for p, n in sorted(counts.items(), key=lambda x: (-x[1], x[0]))]
    lines += ["", "## Unmapped threads", ""]
    if unmapped:
        lines += [f"- {len(c)} {links.get(p, p)}" for p, c in sorted(unmapped.items(), key=lambda x: (-len(x[1]), x[0]))]
    else:
        lines.append("None.")
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"total": total, "mapped": sum(counts.values()), "orphans": orphans, "skipped": skipped,
            "unmapped": {p: len(c) for p, c in unmapped.items()}}


def main() -> None:
    legacy = {ln.strip() for ln in (ROOT / "tools/migrate/legacy-urls.txt").read_text().splitlines() if ln.strip()}
    stats = build(ROOT / ".private/disqus-export.xml.gz", legacy, ROOT / "data/comments",
                  ROOT / "tools/migrate/comments-report.md")
    print(f"total={stats['total']} mapped={stats['mapped']} orphans={stats['orphans']} "
          f"unmapped_threads={len(stats['unmapped'])}")


if __name__ == "__main__":
    main()
