import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_urls  # noqa: E402


def _site(tmp_path, files):
    site = tmp_path / "site"
    for rel in files:
        target = site / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x")
    return site


def _urls(tmp_path, text):
    path = tmp_path / "urls.txt"
    path.write_text(text)
    return path


def test_reports_missing_path(tmp_path, capsys):
    site = _site(tmp_path, ["a/index.html"])
    urls = _urls(tmp_path, "/a/\n/b/\n")
    assert check_urls.main([str(site), str(urls)]) == 1
    err = capsys.readouterr().err
    assert "/b/" in err
    assert "/a/" not in err


def test_dir_path_maps_to_index_html(tmp_path):
    site = _site(tmp_path, ["a/b/index.html", "index.html"])
    urls = _urls(tmp_path, "/\n/a/b/\n")
    assert check_urls.main([str(site), str(urls)]) == 0


def test_file_path_exact(tmp_path):
    site = _site(tmp_path, ["atom.xml"])
    assert check_urls.main([str(site), str(_urls(tmp_path, "/atom.xml\n"))]) == 0
    assert check_urls.main([str(site), str(_urls(tmp_path, "/feed.xml\n"))]) == 1


def test_ignores_blank_lines_and_comments(tmp_path):
    site = _site(tmp_path, ["a/index.html"])
    urls = _urls(tmp_path, "# comment\n\n   \n/a/\n")
    assert check_urls.main([str(site), str(urls)]) == 0
