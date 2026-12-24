import pytest

from app.tools import ToolDenied, ToolRunner, load_config


def runner(tmp_path):
    (tmp_path / "workspace").mkdir()
    return ToolRunner(load_config(), tmp_path)


def test_write_then_read(tmp_path):
    r = runner(tmp_path)
    r.run("write_file", path="a.txt", content="hi")
    assert r.run("read_file", path="a.txt") == "hi"


def test_unknown_tool_denied(tmp_path):
    with pytest.raises(ToolDenied):
        runner(tmp_path).run("shell", command="ls")


def test_escape_denied(tmp_path):
    with pytest.raises(ToolDenied):
        runner(tmp_path).run("write_file", path="../x.txt", content="x")
