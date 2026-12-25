import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_prompt(name):
    return (ROOT / "prompts" / f"{name}.txt").read_text()


def llm_config():
    return json.loads((ROOT / "app" / "llm_config.json").read_text())


def build_request(prompt_name, user_text):
    cfg = llm_config()
    return {
        "model": cfg["model"],
        "temperature": cfg["temperature"],
        "messages": [
            {"role": "system", "content": load_prompt(prompt_name)},
            {"role": "user", "content": user_text},
        ],
    }
