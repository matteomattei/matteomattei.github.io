"""Convert Jekyll posts (_posts/*.md) into Hugo page bundles."""
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
FILENAME_DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})-")
FRONT_MATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)


def load_programming_categories() -> frozenset:
    data = yaml.safe_load((HERE / "topics.yaml").read_text(encoding="utf-8"))
    return frozenset(data["programming"])


def normalize_categories(categories) -> list:
    if categories is None:
        return []
    if isinstance(categories, str):
        return categories.split()
    return [str(c) for c in categories]


def assign_topic(categories: list) -> str:
    programming = load_programming_categories()
    return "programming" if any(c in programming for c in categories) else "linux"


def convert_front_matter(jekyll: dict, filename: str) -> dict:
    match = FILENAME_DATE.match(Path(filename).name)
    if not match:
        raise ValueError(f"no date in file name: {filename}")
    permalink = jekyll["permalink"]
    tags = normalize_categories(jekyll.get("categories"))
    topic = assign_topic(tags)
    return {
        "title": jekyll["title"],
        "description": jekyll.get("description", ""),
        "date": match.group(1),
        "url": permalink,
        "slug": permalink.strip("/"),
        "topic": topic,
        "topics": [topic],
        "tags": tags,
    }


def split_post(raw: str) -> tuple:
    match = FRONT_MATTER.match(raw)
    if not match:
        raise ValueError("missing front matter")
    return yaml.safe_load(match.group(1)), raw[match.end():]


def render(front: dict, body: str) -> str:
    dumped = yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=10000)
    return f"---\n{dumped}---\n{body}"


def migrate(src_dir: Path, dest_dir: Path) -> list:
    written = []
    for src in sorted(Path(src_dir).glob("*.md")):
        raw = src.read_bytes().decode("utf-8")
        jekyll, body = split_post(raw)
        front = convert_front_matter(jekyll, src.name)
        out = Path(dest_dir) / front["slug"] / "index.en.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(render(front, body).encode("utf-8"))
        written.append(out)
    return written


def write_report(paths: list, report: Path) -> None:
    rows, counts = [], {}
    for path in paths:
        front, _ = split_post(path.read_bytes().decode("utf-8"))
        counts[front["topic"]] = counts.get(front["topic"], 0) + 1
        title = str(front["title"]).replace("|", "\\|")
        rows.append((str(front["date"]), title, ", ".join(front["tags"]), front["topic"]))
    rows.sort()
    lines = ["# Topic assignment report", "", "To review: change the topic in the post front matter (`topic` and `topics`).", ""]
    lines += [f"- {topic}: {n}" for topic, n in sorted(counts.items())]
    lines += ["", "| date | title | categories | topic |", "|---|---|---|---|"]
    lines += [f"| {d} | {t} | {c} | {tp} |" for d, t, c, tp in rows]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    root = HERE.parents[1]
    result = migrate(root / "_posts", root / "content" / "posts")
    write_report(result, HERE / "topics-report.md")
    print(f"migrated {len(result)} posts", file=sys.stderr)
