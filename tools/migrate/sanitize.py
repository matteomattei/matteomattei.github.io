"""Allowlist HTML sanitizer for archived Disqus comments (stdlib only)."""
from html import escape
from html.parser import HTMLParser

ALLOWED = {"p", "br", "a", "code", "pre", "b", "i", "u", "em", "strong", "blockquote"}
VOID = {"br"}
DROP_CONTENT = {"script", "style"}
REL = "nofollow ugc"


def _safe_href(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = "".join(ch for ch in value if ord(ch) > 0x20 and ord(ch) != 0x7F)
    if cleaned.lower().startswith(("http://", "https://")):
        return cleaned
    return None


class _Sanitizer(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.stack: list[tuple[str, bool]] = []  # (tag, emitted)
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in DROP_CONTENT:
            self.skip += 1
            return
        if self.skip or tag not in ALLOWED:
            return
        if tag in VOID:
            self.out.append(f"<{tag}>")
            return
        if tag == "a":
            href = _safe_href(dict(attrs).get("href"))
            if href is None:
                self.stack.append((tag, False))
                return
            self.out.append(f'<a href="{escape(href, quote=True)}" rel="{REL}">')
        else:
            self.out.append(f"<{tag}>")
        self.stack.append((tag, True))

    def handle_startendtag(self, tag, attrs):
        if tag in DROP_CONTENT or tag in VOID:
            if tag in VOID and not self.skip:
                self.out.append(f"<{tag}>")
            return
        # self-closing non-void tags carry no content: nothing to emit

    def handle_endtag(self, tag):
        if tag in DROP_CONTENT:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip or tag not in ALLOWED or tag in VOID:
            return
        for idx in range(len(self.stack) - 1, -1, -1):
            if self.stack[idx][0] == tag:
                self._close_to(idx)
                return

    def _close_to(self, idx: int) -> None:
        while len(self.stack) > idx:
            name, emitted = self.stack.pop()
            if emitted:
                self.out.append(f"</{name}>")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(escape(data, quote=False))

    def result(self) -> str:
        self._close_to(0)
        return "".join(self.out)


def sanitize(html: str) -> str:
    parser = _Sanitizer()
    parser.feed(html)
    parser.close()
    return parser.result()
