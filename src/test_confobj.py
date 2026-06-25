# test_confobj_strict.py
from pathlib import Path
from confobj import ConfObj


def mk(tmp_path: Path, contents: str) -> Path:
    p = tmp_path / "test.conf"
    p.write_text(contents)
    return p


def test_commented_keys_are_invisible_to_api(tmp_path):
    initial = """[a]
# b = 3
"""
    p = mk(tmp_path, initial)
    conf = ConfObj(str(p))

    # commented key should not be visible
    assert not conf.has_key("a.b")
    assert conf.get_key("a.b") is None

    # setting the same key should NOT modify the commented line; it should add a new uncommented one
    conf.set_key("a.b", 4)
    assert conf.lines[0].strip() == "[a]"
    assert conf.lines[1].strip() == "b = 4"
    assert conf.lines[2].strip() == "# b = 3"

    # del_key should delete only the uncommented one
    conf.del_key("a.b")
    assert conf.lines[0].strip() == "[a]"
    assert conf.lines[1].strip() == "# b = 3"
    assert len(conf.lines) == 2
    assert not conf.has_key("a.b")


def test_comment_uncomment_do_not_affect_other_lines(tmp_path):
    initial = """[a]
# note
x = 1
# y = 2
z
[b]
"""
    p = mk(tmp_path, initial)
    conf = ConfObj(str(p))

    # normal API ignores commented keys
    assert conf.has_key("a.x")
    assert not conf.has_key("a.y")
    assert conf.get_key("a.x") == "1"
    assert conf.get_key("a.y") is None

    # uncomment_key only affects the specific key
    conf.uncomment_key("a.y")
    assert conf.lines[2].strip() == "x = 1"
    assert conf.lines[3].strip() == "y = 2"
    assert conf.has_key("a.y")
    assert conf.get_key("a.y") == "2"

    # comment_key only affects the specific key
    conf.comment_key("a.x")
    assert conf.lines[2].strip() == "#x = 1"
    assert not conf.has_key("a.x")
    assert conf.get_key("a.x") is None

    # section-level operations
    conf.comment_section("a")
    assert conf.lines[0].strip() == "#[a]"
    assert conf.lines[1].strip() == "# note"
    assert conf.lines[2].strip() == "#x = 1"
    assert conf.lines[3].strip() == "#y = 2"
    assert conf.lines[4].strip() == "#z"

    conf.uncomment_section("a")
    assert conf.lines[0].strip() == "[a]"
    assert conf.lines[1].strip() == "note"
    assert conf.lines[2].strip() == "x = 1"
    assert conf.lines[3].strip() == "y = 2"
    assert conf.lines[4].strip() == "z"


def test_set_key_adds_when_only_commented_exists(tmp_path):
    initial = """[s]
# key = old
"""
    p = mk(tmp_path, initial)
    conf = ConfObj(str(p))

    conf.set_key("s.key", "new")
    assert conf.lines[0].strip() == "[s]"
    assert conf.lines[1].strip() == "key = new"
    assert conf.lines[2].strip() == "# key = old"


def test_uncomment_section_makes_keys_visible(tmp_path):
    initial = """[s]
# a = 1
#b
"""
    p = mk(tmp_path, initial)
    conf = ConfObj(str(p))

    # initially not visible
    assert not conf.has_key("s.a")
    assert not conf.has_key("s.b")

    # uncomment section -> valid lines become visible
    conf.uncomment_section("s")
    assert conf.lines[0].strip() == "[s]"
    assert conf.lines[1].strip() == "a = 1"
    assert conf.lines[2].strip() == "b"
    assert conf.has_key("s.a")
    assert conf.get_key("s.a") == "1"
    assert conf.has_key("s.b")
    assert conf.get_key("s.b") is None


def test_write_and_reload_persists_only_uncommented_keys(tmp_path):
    initial = """[x]
# a = 1
"""
    p = mk(tmp_path, initial)
    conf = ConfObj(str(p))

    conf.set_key("x.b", 2)
    conf.write()

    conf2 = ConfObj(str(p))
    assert conf2.lines[0].strip() == "[x]"
    assert conf2.lines[1].strip() == "b = 2"
    assert conf2.lines[2].strip() == "# a = 1"
    assert not conf2.has_key("x.a")
    assert conf2.has_key("x.b")
    assert conf2.get_key("x.b") == "2"


def test_key_with_and_without_value(tmp_path):
    initial = """[x]
a
b = 3

[z]
"""
    p = mk(tmp_path, initial)
    conf = ConfObj(str(p))

    # key with value
    assert conf.has_key("x.b")
    assert conf.get_key("x.b") == "3"

    # key without value
    assert conf.has_key("x.a")
    assert conf.get_key("x.a") is None

    # non-existent key
    assert not conf.has_key("z.z")
    assert conf.get_key("z.z") is None


def test_add_key_with_and_without_value(tmp_path):
    initial = """[y]
"""
    p = mk(tmp_path, initial)
    conf = ConfObj(str(p))

    # add key without value
    conf.set_key("y.empty", None)
    assert conf.lines[1].strip() == "empty"
    assert conf.has_key("y.empty")
    assert conf.get_key("y.empty") is None

    # add key with value
    conf.set_key("y.num", 42)
    assert conf.lines[2].strip() == "num = 42"
    assert conf.has_key("y.num")
    assert conf.get_key("y.num") == "42"

    # update key with new value
    conf.set_key("y.num", 99)
    assert conf.lines[2].strip() == "num = 99"
    assert conf.get_key("y.num") == "99"


def test_insert_line_with_line_number(tmp_path):
    initial = """[a]
x = 1
"""
    p = mk(tmp_path, initial)
    conf = ConfObj(str(p))

    # Insert a comment at the top
    ok = conf.insert_line("# top comment", line_number=0)
    assert ok
    assert conf.lines[0].strip() == "# top comment"
    assert conf.lines[1].strip() == "[a]"

    # Insert a new section after existing lines
    ok = conf.insert_line("[b]", line_number=len(conf.lines))
    assert ok
    assert conf.lines[-1].strip() == "[b]"

    # Insert a key inside section a (after header)
    ok = conf.insert_line("y = 2", line_number=2)
    assert ok
    assert conf.lines[2].strip() == "y = 2"

    # Insert a bare key at the end of section b
    ok = conf.insert_line("z", line_number=len(conf.lines))
    assert ok
    assert conf.lines[-1].strip() == "z"

    # Invalid line should return False and not change lines
    before = list(conf.lines)
    ok = conf.insert_line("!invalid", line_number=1)
    assert not ok
    assert conf.lines == before


def test_find_key_line(tmp_path):
    initial = """[a]
x = 1
# y = 2
z
[b]
w = 5
"""
    p = tmp_path / "test.conf"
    p.write_text(initial)
    conf = ConfObj(str(p))

    # Existing uncommented key
    idx = conf.find_key_line("a", "x")
    assert idx is not None
    assert conf.lines[idx].strip() == "x = 1"

    # Commented key should not be found
    idx = conf.find_key_line("a", "y")
    assert idx is None

    # Bare key without value
    idx = conf.find_key_line("a", "z")
    assert idx is not None
    assert conf.lines[idx].strip() == "z"

    # Key in another section
    idx = conf.find_key_line("b", "w")
    assert idx is not None
    assert conf.lines[idx].strip() == "w = 5"

    # Non-existent key
    idx = conf.find_key_line("a", "missing")
    assert idx is None
