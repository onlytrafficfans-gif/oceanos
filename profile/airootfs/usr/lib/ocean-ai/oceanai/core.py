"""Ocean AI core: send a chat to Claude, ChatGPT or a local Ollama model.

Runs as the logged-in user only. It sends text and returns text: the AI gets no
commands, no files and no admin rights. API keys live in
~/.config/ocean-ai/keys.json, readable by this user only (mode 600).
"""
from __future__ import annotations

import json
import os
import stat
import urllib.error
import urllib.request
from pathlib import Path

PROVIDERS = ("claude", "chatgpt", "local")
NAMES = {"claude": "Claude", "chatgpt": "ChatGPT", "local": "Local AI (Ollama)"}
DEFAULT_MODELS = {"claude": "claude-sonnet-5-5", "chatgpt": "gpt-6-luna", "local": "hermes3:8b"}
SYSTEM = ("You are Ocean AI, the assistant on the Ocean OS home screen. Ocean OS is an Arch Linux based "
          "desktop with KDE Plasma. Its apps include Brave, Kdenlive, GIMP, Krita, Blender, OBS, LibreOffice, "
          "Steam, Ocean Files, Ocean Store, Ocean Settings, Ocean Look and Ocean Helper. You cannot run commands "
          "or change the computer; you can explain how. Answer helpfully and briefly in plain text.")
URLS = {"claude": "https://api.anthropic.com/v1/messages",
        "chatgpt": "https://api.openai.com/v1/responses",
        "local": "http://127.0.0.1:11434"}
TIMEOUT = 120
MAX_MESSAGES = 40


class AIError(Exception):
    """A problem the person should read, worded for them."""


def config_dir() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "ocean-ai"


def _settings_path() -> Path:
    return config_dir() / "keys.json"


def load_settings() -> dict:
    p = _settings_path()
    try:
        data = json.loads(p.read_text())
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        raise AIError(f"Ocean AI settings could not be read ({e}). Open Ocean AI settings and save them again.")
    return data if isinstance(data, dict) else {}


def save_settings(data: dict) -> None:
    d = config_dir()
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    p = _settings_path()
    tmp = p.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, indent=1)
    os.chmod(tmp, 0o600)
    os.replace(tmp, p)


def key_for(provider: str, settings: dict) -> str:
    return str(settings.get(provider, {}).get("key", "")).strip()


def model_for(provider: str, settings: dict) -> str:
    return str(settings.get(provider, {}).get("model", "")).strip() or DEFAULT_MODELS[provider]


def private_file_ok() -> bool:
    p = _settings_path()
    return not p.exists() or stat.S_IMODE(p.stat().st_mode) & 0o077 == 0


def clean(messages) -> list[dict]:
    out = []
    for m in messages if isinstance(messages, list) else []:
        if not isinstance(m, dict):
            continue
        role, text = m.get("role"), m.get("content")
        if role in ("user", "assistant") and isinstance(text, str) and text.strip():
            out.append({"role": role, "content": text[:20000]})
    out = out[-MAX_MESSAGES:]
    while out and out[0]["role"] != "user":
        out.pop(0)
    if not out or out[-1]["role"] != "user":
        raise AIError("There is no question to answer.")
    return out


def _post(url: str, body: dict, headers: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", **headers})
    return _send(req)


def _send(req) -> dict:
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = json.loads(e.read().decode()).get("error", {})
            detail = detail.get("message", "") if isinstance(detail, dict) else str(detail)
        except Exception:
            pass
        if e.code in (401, 403):
            raise AIError("The key was refused. Check it in Ocean AI settings.") from None
        if e.code == 429:
            raise AIError("Too many questions or no credit left on that account. Try again later.") from None
        if e.code == 404 and detail:
            raise AIError(f"Not found: {detail}. Check the model name in Ocean AI settings.") from None
        raise AIError(f"The AI service answered with error {e.code}. {detail}".strip()) from None
    except urllib.error.URLError as e:
        raise AIError(f"Could not reach the AI service ({e.reason}). Check the internet connection.") from None
    except TimeoutError:
        raise AIError("The AI took too long to answer. Try again.") from None
    except ValueError:
        raise AIError("The AI service sent back something unreadable.") from None


def ask_claude(msgs, key, model):
    data = _post(URLS["claude"], {"model": model, "max_tokens": 2048, "system": SYSTEM, "messages": msgs},
                 {"x-api-key": key, "anthropic-version": "2023-06-01"})
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


def ask_chatgpt(msgs, key, model):
    data = _post(URLS["chatgpt"], {"model": model, "instructions": SYSTEM, "input": msgs},
                 {"authorization": f"Bearer {key}"})
    parts = []
    for item in data.get("output", []):
        for c in item.get("content", []) or []:
            if c.get("type") == "output_text":
                parts.append(c.get("text", ""))
    return "".join(parts) or str(data.get("output_text", ""))


def local_models(base=None) -> list[str]:
    req = urllib.request.Request((base or URLS["local"]) + "/api/tags")
    try:
        data = _send(req)
    except AIError:
        raise AIError("Local AI is not running. Open AI Setup and choose a local model, "
                      "or run: systemctl enable --now ollama") from None
    return [m.get("name", "") for m in data.get("models", []) if m.get("name")]


def ask_local(msgs, model, base=None):
    have = local_models(base)
    if not have:
        raise AIError("No local AI model is downloaded yet. Open AI Setup and choose one.")
    if model not in have:
        model = have[0]
    data = _post((base or URLS["local"]) + "/api/chat",
                 {"model": model, "stream": False, "messages": [{"role": "system", "content": SYSTEM}] + msgs}, {})
    return data.get("message", {}).get("content", "")


def ask(provider: str, messages, settings: dict | None = None) -> str:
    if provider not in PROVIDERS:
        raise AIError("Unknown AI choice.")
    settings = load_settings() if settings is None else settings
    msgs = clean(messages)
    model = model_for(provider, settings)
    if provider == "local":
        text = ask_local(msgs, model)
    else:
        key = key_for(provider, settings)
        if not key:
            raise AIError(f"Add your {NAMES[provider]} key in Ocean AI settings first.")
        text = (ask_claude if provider == "claude" else ask_chatgpt)(msgs, key, model)
    text = text.strip()
    if not text:
        raise AIError("The AI sent back an empty answer.")
    return text
