"""Check that every legacy URL path exists in a built site directory.

Usage: check_urls.py <site_dir> <urls_file>
A path ending in "/" maps to <path>/index.html. Blank lines and lines
starting with "#" in the urls file are ignored.
"""
import sys
from pathlib import Path


def read_paths(urls_file: Path) -> list[str]:
    lines = (line.strip() for line in urls_file.read_text().splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def target_for(site_dir: Path, url_path: str) -> Path:
    relative = url_path.lstrip("/")
    if url_path.endswith("/"):
        relative += "index.html"
    return site_dir / relative


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check_urls.py <site_dir> <urls_file>", file=sys.stderr)
        return 2
    site_dir, urls_file = Path(argv[0]), Path(argv[1])
    missing = [p for p in read_paths(urls_file) if not target_for(site_dir, p).is_file()]
    for path in missing:
        print(path, file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
