import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gists  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "gist-sample.json"


def _gist(files):
    return {"files": {n: {"filename": n, "content": c} for n, c in files.items()}}


def _fetch(data):
    return lambda gist_id: data


def test_single_file_gist_becomes_fenced_block():
    data = json.loads(FIXTURE.read_text())
    out = gists.replace_gist_tags("a\n\n{% gist u/abc123 %}\n\nb\n", _fetch(data))
    assert out == "a\n\n```python\nprint('hi')\n```\n\nb\n"


@pytest.mark.parametrize("name,lang", [("a.sh", "bash"), ("a.php", "php"), ("a.txt", "")])
def test_language_from_extension(name, lang):
    out = gists.replace_gist_tags("{% gist u/x %}", _fetch(_gist({name: "x\n"})))
    assert out == f"```{lang}\nx\n```"


def test_multi_file_gist_one_block_per_file_with_filename_caption():
    data = _gist({"a.sh": "echo a\n", "b.py": "print(1)\n"})
    out = gists.replace_gist_tags("{% gist u/x %}", _fetch(data))
    assert out == "`a.sh`\n\n```bash\necho a\n```\n\n`b.py`\n\n```python\nprint(1)\n```"


def test_gist_with_explicit_file_arg():
    data = _gist({"a.sh": "echo a\n", "b.py": "print(1)\n"})
    out = gists.replace_gist_tags("{% gist u/x b.py %}", _fetch(data))
    assert out == "```python\nprint(1)\n```"


def test_explicit_file_arg_missing_fails():
    with pytest.raises(ValueError):
        gists.replace_gist_tags("{% gist u/x nope.py %}", _fetch(_gist({"a.py": "x"})))


def test_bare_id_form():
    seen = []
    gists.replace_gist_tags("{% gist abc123 %}", lambda i: seen.append(i) or _gist({"a.py": "x"}))
    assert seen == ["abc123"]


def test_content_with_triple_backticks_uses_longer_fence():
    out = gists.replace_gist_tags("{% gist u/x %}", _fetch(_gist({"a.md": "```\nx\n```\n"})))
    assert out == "````\n```\nx\n```\n````"


def test_missing_trailing_newline_is_handled():
    out = gists.replace_gist_tags("{% gist u/x %}", _fetch(_gist({"a.py": "x"})))
    assert out == "```python\nx\n```"


def test_not_found_leaves_marker():
    def fetch(_):
        raise gists.GistNotFound("x")

    assert gists.replace_gist_tags("{% gist u/x %}", fetch) == "<!-- gist x not found -->"


def test_unrecognised_tag_fails_loudly():
    with pytest.raises(ValueError):
        gists.replace_gist_tags("{% gist %}", _fetch({}))
    with pytest.raises(ValueError):
        gists.replace_gist_tags("{% gist u/x a b %}", _fetch({}))


def test_no_gist_tags_left():
    out = gists.replace_gist_tags("{% gist u/x %}\n{% gist u/y %}\n", _fetch(_gist({"a.py": "x"})))
    assert "{% gist" not in out


def test_text_without_tags_is_unchanged():
    text = "no tags {% highlight %} here\n"
    assert gists.replace_gist_tags(text, _fetch({})) == text


def test_cache_contains_only_allowed_keys(tmp_path, monkeypatch):
    api = {
        "id": "abc",
        "owner": {"login": "someone", "email": "x@example.com"},
        "forks": [{"user": {"email": "y@example.com"}}],
        "files": {
            "a.py": {"filename": "a.py", "content": "x", "raw_url": "u", "truncated": True},
            "b.py": {"filename": "b.py", "content": "y", "raw_url": "v", "truncated": False},
        },
    }
    monkeypatch.setattr(gists, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(
        gists, "_get", lambda url: json.dumps(api).encode() if "api." in url else b"full"
    )
    result = gists.fetch_gist("abc")
    cached = json.loads((tmp_path / "abc.json").read_text())
    assert cached == result
    assert set(cached) == {"id", "files"}
    assert cached["files"]["a.py"] == {"filename": "a.py", "content": "full"}
    assert all(set(f) == {"filename", "content"} for f in cached["files"].values())
