"""Check that Italian posts carry the same code blocks as their English source.

Usage: check_translations.py <posts_dir> [--only slug1,slug2]
For every <posts_dir>/<slug>/index.en.md the sibling index.it.md must exist
and contain the same ordered list of code blocks (fenced ``` / ~~~ blocks and
raw <pre>...</pre> blocks), language and content byte for byte. Prose is free.
"""
import re
import sys
from pathlib import Path

FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
PRE_BLOCK = re.compile(r"<pre\b.*?</pre>", re.DOTALL | re.IGNORECASE)


def _fenced_blocks(text: str) -> list[tuple[int, tuple[str, str, str]]]:
    blocks = []
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        match = FENCE_OPEN.match(lines[i])
        if not match or (match.group(1)[0] == "`" and "`" in match.group(2)):
            i += 1
            continue
        fence, info = match.group(1), match.group(2).strip()
        closer = re.compile(r"^ {0,3}" + re.escape(fence[0]) + "{%d,}\\s*$" % len(fence))
        start, body = i, []
        i += 1
        while i < len(lines) and not closer.match(lines[i]):
            body.append(lines[i])
            i += 1
        blocks.append((start, ("fence", info, "\n".join(body))))
        i += 1
    return blocks


def extract_blocks(text: str) -> list[tuple[str, str, str]]:
    """Return code blocks in document order as (kind, info, content)."""
    line_offsets = []
    offset = 0
    for line in text.split("\n"):
        line_offsets.append(offset)
        offset += len(line) + 1
    fenced = _fenced_blocks(text)
    ordered = [(line_offsets[pos], block) for pos, block in fenced]
    spans = [(line_offsets[pos], _span_end(text, line_offsets, pos)) for pos, _ in fenced]
    for match in PRE_BLOCK.finditer(text):
        # A <pre> inside a fenced block is plain content, not a separate block.
        if any(start < match.start() < end for start, end in spans):
            continue
        ordered.append((match.start(), ("pre", "", match.group(0))))
    return [block for _, block in sorted(ordered, key=lambda item: item[0])]


def _span_end(text: str, line_offsets: list[int], start_line: int) -> int:
    lines = text.split("\n")
    match = FENCE_OPEN.match(lines[start_line])
    fence = match.group(1)
    closer = re.compile(r"^ {0,3}" + re.escape(fence[0]) + "{%d,}\\s*$" % len(fence))
    for i in range(start_line + 1, len(lines)):
        if closer.match(lines[i]):
            return line_offsets[i] + len(lines[i])
    return len(text)


def _describe(block: tuple[str, str, str]) -> str:
    kind, info, content = block
    first = content.split("\n", 1)[0][:60]
    return f"{kind} {info!r} starting {first!r}"


def compare(en_text: str, it_text: str) -> list[str]:
    en, it = extract_blocks(en_text), extract_blocks(it_text)
    problems = []
    if len(en) != len(it):
        problems.append(f"code block count differs: en={len(en)} it={len(it)}")
    for index, (a, b) in enumerate(zip(en, it), start=1):
        if a != b:
            problems.append(f"code block #{index} differs: en {_describe(a)} / it {_describe(b)}")
    return problems


def main(argv: list[str]) -> int:
    args = list(argv)
    only = None
    if "--only" in args:
        at = args.index("--only")
        if at + 1 >= len(args):
            print("usage: check_translations.py <posts_dir> [--only slug1,slug2]", file=sys.stderr)
            return 2
        only = {s for s in args[at + 1].split(",") if s}
        del args[at : at + 2]
    if len(args) != 1:
        print("usage: check_translations.py <posts_dir> [--only slug1,slug2]", file=sys.stderr)
        return 2
    root = Path(args[0])
    failures = 0
    for en_file in sorted(root.glob("*/index.en.md")):
        slug = en_file.parent.name
        if only is not None and slug not in only:
            continue
        it_file = en_file.with_name("index.it.md")
        if not it_file.is_file():
            print(f"{slug}: missing index.it.md", file=sys.stderr)
            failures += 1
            continue
        for problem in compare(en_file.read_text(), it_file.read_text()):
            print(f"{slug}: {problem}", file=sys.stderr)
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
