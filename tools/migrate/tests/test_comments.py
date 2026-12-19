import gzip
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import comments  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "disqus-sample.xml"


def _gz(tmp_path):
    out = tmp_path / "sample.xml.gz"
    with FIXTURE.open("rb") as src, gzip.open(out, "wb") as dst:
        shutil.copyfileobj(src, dst)
    return out


def test_thread_path_normalises_http_nowww_noslash():
    assert comments.thread_path("http://matteomattei.com/foo") == "/foo/"
    assert comments.thread_path("https://www.matteomattei.com/foo/index.html?x=1#c") == "/foo/"
    assert comments.thread_path("http://matteomattei.com") == "/"
    assert comments.thread_path("http://example.org/foo/") is None


def test_thread_path_accepts_old_github_pages_host():
    assert comments.thread_path("http://matteomattei.github.io/foo/") == "/foo/"
    assert comments.thread_path("http://matteomattei.github.io/projects/archimede/") == "/projects/archimede/"


def test_extract_merges_threads_on_same_path_sorted(tmp_path):
    result = comments.extract(_gz(tmp_path))
    assert [c["id"] for c in result["/sample-post/"]] == ["p1", "p9", "p2", "p5"]
    assert not any("github.io" in k for k in result)


def test_extract_skips_deleted_and_spam(tmp_path):
    result = comments.extract(_gz(tmp_path))
    ids = {c["id"] for cs in result.values() for c in cs}
    assert "p3" not in ids and "p4" not in ids
    assert len(ids) == 7


def test_extract_keeps_parent_links(tmp_path):
    result = comments.extract(_gz(tmp_path))
    by_id = {c["id"]: c for c in result["/sample-post/"]}
    assert by_id["p1"]["parent"] is None
    assert by_id["p2"]["parent"] == "p1"
    assert by_id["p5"]["parent"] is None  # parent was deleted
    assert [c["id"] for c in result["/sample-post/"]] == ["p1", "p9", "p2", "p5"]
    assert by_id["p2"]["name"] == "Anonymous"
    assert by_id["p1"]["html"] == "<p>First <b>comment</b></p>"


def test_extract_outputs_no_username_or_email(tmp_path):
    result = comments.extract(_gz(tmp_path))
    for cs in result.values():
        for c in cs:
            assert set(c) == {"id", "parent", "name", "date", "html"}
    dumped = json.dumps(result)
    for needle in ("invented.test", "alice_inv", "bob_inv", "192.0.2", "isAnonymous"):
        assert needle not in dumped


def test_unmapped_threads_listed_in_report(tmp_path):
    out_dir = tmp_path / "data"
    report = tmp_path / "report.md"
    stats = comments.build(_gz(tmp_path), {"/sample-post/", "/sample-page/"}, out_dir, report)
    assert sorted(p.name for p in out_dir.glob("*.json")) == ["sample-page.json", "sample-post.json"]
    text = report.read_text()
    assert "http://example.org/elsewhere/" in text
    assert "http://matteomattei.com/gone-post/" in text
    assert "Orphan replies: 1" in text
    assert "Total visible comments: 7" in text
    assert "Alice" not in text and "First" not in text
    data = json.loads((out_dir / "sample-post.json").read_text())
    assert [c["id"] for c in data] == ["p1", "p9", "p2", "p5"]
    assert stats["orphans"] == 1


def test_emails_masked_in_text_and_author_name(tmp_path):
    result = comments.extract(_gz(tmp_path))
    c = result["/sample-page/"][0]
    assert c["name"] == "e***@example.test"
    assert "j***@example.test" in c["html"]
    assert "john.doe" not in c["html"]
    assert 'href="http://x.test/a@b.test"' in c["html"]  # attributes untouched


def test_mask_emails_format():
    assert comments.mask_emails("john.doe@gmail.com") == "j***@gmail.com"
    assert comments.mask_html('<a href="x">a@b.co</a>') == '<a href="x">a***@b.co</a>'


def test_posts_with_unknown_thread_counted_in_report(tmp_path):
    report = tmp_path / "report.md"
    stats = comments.build(_gz(tmp_path), {"/sample-post/", "/sample-page/"}, tmp_path / "d", report)
    assert stats["skipped"] == 1
    assert "Posts skipped (thread id missing or unknown): 1" in report.read_text()
