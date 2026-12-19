import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_translations  # noqa: E402

FRONT = "---\ntitle: T\n---\n"
CODE = "```bash\n# keep me\nssh 10.0.0.1\n```\n"


def _post(root, slug, en_body, it_body=None):
    folder = root / slug
    folder.mkdir(parents=True)
    (folder / "index.en.md").write_text(FRONT + en_body)
    if it_body is not None:
        (folder / "index.it.md").write_text(FRONT + it_body)
    return root


def test_missing_it_file_fails(tmp_path, capsys):
    root = _post(tmp_path, "a", "Text\n" + CODE)
    assert check_translations.main([str(root)]) == 1
    assert "a" in capsys.readouterr().err


def test_identical_code_blocks_pass(tmp_path):
    root = _post(tmp_path, "a", "Text\n" + CODE, "Testo\n" + CODE)
    assert check_translations.main([str(root)]) == 0


def test_translated_comment_in_code_fails(tmp_path, capsys):
    translated = CODE.replace("keep me", "tienimi")
    root = _post(tmp_path, "a", "Text\n" + CODE, "Testo\n" + translated)
    assert check_translations.main([str(root)]) == 1
    assert "a" in capsys.readouterr().err


def test_changed_ip_in_code_fails(tmp_path):
    root = _post(tmp_path, "a", CODE, CODE.replace("10.0.0.1", "10.0.0.2"))
    assert check_translations.main([str(root)]) == 1


def test_dropped_code_block_fails(tmp_path):
    root = _post(tmp_path, "a", CODE + "\nmid\n\n" + CODE, "mezzo\n" + CODE)
    assert check_translations.main([str(root)]) == 1


def test_prose_differences_ignored(tmp_path):
    root = _post(tmp_path, "a", "One\n" + CODE + "Two\n", "Uno\n\nDue frasi\n" + CODE + "Tre\n")
    assert check_translations.main([str(root)]) == 0


def test_language_change_fails(tmp_path):
    root = _post(tmp_path, "a", CODE, CODE.replace("bash", "sh"))
    assert check_translations.main([str(root)]) == 1


def test_tilde_and_long_fences_are_compared(tmp_path):
    en = "~~~~\nx\n~~~~\n"
    root = _post(tmp_path, "a", en, "~~~~\ny\n~~~~\n")
    assert check_translations.main([str(root)]) == 1


def test_pre_blocks_are_compared(tmp_path):
    en = "<pre>\nls -l\n</pre>\n"
    ok = _post(tmp_path / "ok", "a", en, "Testo\n" + en)
    assert check_translations.main([str(ok)]) == 0
    bad = _post(tmp_path / "bad", "a", en, "<pre>\nls -a\n</pre>\n")
    assert check_translations.main([str(bad)]) == 1


def test_only_limits_checked_posts(tmp_path):
    root = _post(tmp_path, "a", CODE, CODE)
    _post(root, "b", CODE)
    assert check_translations.main([str(root), "--only", "a"]) == 0
    assert check_translations.main([str(root), "--only", "b"]) == 1
