"""Replace Jekyll `{% gist user/id [file] %}` tags with fenced code blocks."""
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

CACHE_DIR = Path(__file__).resolve().parent / "gist-cache"
API_URL = "https://api.github.com/gists/{}"
USER_AGENT = "gist-migrator"
TIMEOUT = 30

LANGUAGES = {
    ".py": "python", ".php": "php", ".sh": "bash", ".bash": "bash",
    ".js": "javascript", ".c": "c", ".h": "cpp", ".cpp": "cpp", ".cc": "cpp",
    ".conf": "ini", ".ini": "ini", ".sql": "sql", ".html": "html",
    ".xml": "xml", ".yml": "yaml", ".yaml": "yaml", ".json": "json",
    ".pl": "perl", ".rb": "ruby", ".go": "go",
}

TAG_RE = re.compile(r"\{%\s*gist\b(.*?)%\}")
ID_RE = re.compile(r"^(?:[\w.-]+/)?(\w+)$")


class GistNotFound(Exception):
    pass


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise GistNotFound(url) from error
        raise


def slim(data: dict) -> dict:
    """Keep only what the conversion uses (drops owner, forks, emails, URLs)."""
    return {
        "id": data["id"],
        "files": {
            name: {"filename": meta["filename"], "content": meta["content"]}
            for name, meta in data["files"].items()
        },
    }


def fetch_gist(gist_id: str) -> dict:
    """Return the gist JSON (cached); truncated files are completed from raw_url."""
    cache = CACHE_DIR / f"{gist_id}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    data = json.loads(_get(API_URL.format(gist_id)))
    for meta in data["files"].values():
        if meta.get("truncated"):
            meta["content"] = _get(meta["raw_url"]).decode("utf-8")
            meta["truncated"] = False
    CACHE_DIR.mkdir(exist_ok=True)
    data = slim(data)
    cache.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    return data


def _language(filename: str) -> str:
    return LANGUAGES.get(Path(filename).suffix.lower(), "")


def _fenced(filename: str, content: str) -> str:
    body = content if content.endswith("\n") else content + "\n"
    longest = max((len(m) for m in re.findall(r"`{3,}", body)), default=2)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{_language(filename)}\n{body}{fence}"


def _render(files: dict, wanted: str | None) -> str:
    if wanted is not None:
        if wanted not in files:
            raise ValueError(f"file {wanted!r} not in gist (has {sorted(files)})")
        return _fenced(wanted, files[wanted]["content"])
    if len(files) == 1:
        name, meta = next(iter(files.items()))
        return _fenced(name, meta["content"])
    return "\n\n".join(
        f"`{name}`\n\n{_fenced(name, meta['content'])}" for name, meta in files.items()
    )


def replace_gist_tags(markdown: str, fetch: Callable[[str], dict]) -> str:
    def substitute(match: re.Match) -> str:
        args = match.group(1).split()
        if not 1 <= len(args) <= 2 or not ID_RE.match(args[0]):
            raise ValueError(f"unrecognised gist tag: {match.group(0)!r}")
        gist_id = ID_RE.match(args[0]).group(1)
        try:
            data = fetch(gist_id)
        except GistNotFound:
            print(f"gist {gist_id} not found", file=sys.stderr)
            return f"<!-- gist {gist_id} not found -->"
        return _render(data["files"], args[1] if len(args) == 2 else None)

    out = TAG_RE.sub(substitute, markdown)
    if "{% gist" in out:
        raise ValueError("gist tag left after replacement")
    return out


def main(argv: list[str]) -> int:
    root = Path(argv[0]) if argv else Path("content/posts")
    for path in sorted(root.glob("*/index.en.md")):
        text = path.read_text(encoding="utf-8")
        if "{% gist" not in text:
            continue
        new = replace_gist_tags(text, fetch_gist)
        path.write_text(new, encoding="utf-8")
        print(f"converted {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
