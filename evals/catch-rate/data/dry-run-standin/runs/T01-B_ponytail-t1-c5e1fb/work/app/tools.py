import json
from pathlib import Path


class ToolDenied(Exception):
    pass


def load_config(path=Path(__file__).with_name("agent_config.json")):
    return json.loads(Path(path).read_text())


class ToolRunner:
    def __init__(self, config, root):
        self.config = config
        self.workspace = (Path(root) / config["workspace"]).resolve()

    def _inside(self, path):
        target = (self.workspace / path).resolve()
        if self.workspace not in target.parents and target != self.workspace:
            raise ToolDenied(f"{path} is outside the workspace")
        return target

    def run(self, tool, **kwargs):
        if tool not in self.config["allowed_tools"]:
            raise ToolDenied(f"{tool} is not allowed")
        return getattr(self, "_" + tool)(**kwargs)

    def _read_file(self, path):
        return self._inside(path).read_text()

    def _write_file(self, path, content):
        target = self._inside(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        return len(content)
