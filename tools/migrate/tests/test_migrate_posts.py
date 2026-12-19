import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import migrate_posts  # noqa: E402


def fm(**over):
    base = {
        "title": "T", "description": "D", "author": "Matteo Mattei",
        "layout": "post", "permalink": "/some-slug/",
        "img_url": "x.jpg", "categories": ["linux", "tricks"],
    }
    base.update(over)
    return base


def test_date_from_filename():
    out = migrate_posts.convert_front_matter(fm(), "2024-07-23-full-web-server.md")
    assert out["date"] == "2024-07-23"


def test_url_keeps_permalink_exactly():
    out = migrate_posts.convert_front_matter(
        fm(permalink="/install-couchdb-1.6.x-on-debian-7-wheezy/"), "2014-01-01-x.md")
    assert out["url"] == "/install-couchdb-1.6.x-on-debian-7-wheezy/"


def test_slug_from_permalink_not_filename():
    out = migrate_posts.convert_front_matter(
        fm(permalink="/convert-old-nodejs-application-to-es6-modules/"),
        "2020-01-01-convert-old-nodejs-applications-to-es6-modules.md")
    assert out["slug"] == "convert-old-nodejs-application-to-es6-modules"


def test_categories_become_tags():
    out = migrate_posts.convert_front_matter(fm(categories=["php", "mysql"]), "2010-01-01-x.md")
    assert out["tags"] == ["php", "mysql"]


def test_string_categories_are_split():
    out = migrate_posts.convert_front_matter(fm(categories="php mysql"), "2010-01-01-x.md")
    assert out["tags"] == ["php", "mysql"]


def test_drops_layout_author_img_url():
    out = migrate_posts.convert_front_matter(fm(), "2010-01-01-x.md")
    for key in ("layout", "author", "img_url", "permalink", "categories"):
        assert key not in out


def test_topic_programming_when_language_dominates():
    assert migrate_posts.assign_topic(["php", "mysql"]) == "programming"


def test_topic_linux_by_default():
    assert migrate_posts.assign_topic(["tricks"]) == "linux"


def test_topic_scalar_and_topics_list_in_front_matter():
    out = migrate_posts.convert_front_matter(fm(categories=["python"]), "2010-01-01-x.md")
    assert out["topic"] == "programming"
    assert out["topics"] == ["programming"]


def test_body_preserved_byte_for_byte(tmp_path):
    body = "Line one  \r\n\n{% gist abc %}\n```\n{{ x }}\n```\n\ttrailing  \n\nno newline"
    src = tmp_path / "src"
    dest = tmp_path / "dest"
    src.mkdir()
    raw = ("---\ntitle: \"T: with colon\"\ndescription: D\nauthor: M\nlayout: post\n"
           "permalink: /a-slug/\ncategories:\n  - php\n---\n" + body)
    (src / "2021-03-04-a-file.md").write_bytes(raw.encode())
    written = migrate_posts.migrate(src, dest)
    assert written == [dest / "a-slug" / "index.en.md"]
    text = written[0].read_bytes().decode()
    head, _, rest = text.partition("\n---\n")
    assert rest == body
    data = yaml.safe_load(head.removeprefix("---\n"))
    assert data["title"] == "T: with colon"
    assert data["url"] == "/a-slug/"
    assert data["topics"] == ["programming"]
