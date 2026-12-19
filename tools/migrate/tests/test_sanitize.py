import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sanitize import sanitize  # noqa: E402


def test_sanitize_strips_script_and_event_handlers():
    out = sanitize('<p onclick="x()">hi</p><script>alert(1)</script><img src=x onerror=alert(1)>'
                   '<style>p{}</style><div>kept</div>')
    assert out == "<p>hi</p>kept"


def test_sanitize_rejects_javascript_href():
    out = sanitize('<a href="  JaVa\tScript:alert(1)">click</a> <a href="data:text/html,x">d</a>')
    assert "<a" not in out and "javascript" not in out.lower()
    assert "click" in out


def test_sanitize_adds_rel_nofollow_ugc():
    out = sanitize('<a href="http://x.test/?a=1&b=2" target="_blank" style="x">l</a>')
    assert out == '<a href="http://x.test/?a=1&amp;b=2" rel="nofollow ugc">l</a>'


def test_sanitize_escapes_text_and_keeps_allowlist():
    out = sanitize("<pre><code>a &lt; b</code></pre><blockquote>q<br>r</blockquote> 1 < 2")
    assert out == "<pre><code>a &lt; b</code></pre><blockquote>q<br>r</blockquote> 1 &lt; 2"


def test_sanitize_unclosed_script_drops_rest():
    assert sanitize("<p>a</p><script>alert(1)") == "<p>a</p>"


def test_sanitize_entity_obfuscated_javascript_href():
    out = sanitize('<a href="jav&#x09;ascript:alert(1)">x</a><a href="&#106;avascript:alert(1)">y</a>')
    assert "<a" not in out and "javascript" not in out.lower()


def test_sanitize_attribute_quote_breakout_is_escaped():
    out = sanitize('<a href=\'http://x.test/" onmouseover="alert(1)\'>x</a>')
    assert out == '<a href="http://x.test/&quot;onmouseover=&quot;alert(1)" rel="nofollow ugc">x</a>'
