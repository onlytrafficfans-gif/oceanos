"""Ocean Keys core: passwords and API keys in the system keyring, with
rotation reminders.

Secrets are stored ONLY in the Secret Service keyring (KDE Wallet on Ocean OS)
through `secret-tool`. The list file ~/.config/ocean-keys/items.json holds
names, dates and providers, never a secret. Nothing here needs root.

"Rotate" cannot create a new key at a provider by itself (each provider needs
you signed in on its website). It opens the provider's key page, stores the new
key you paste, keeps the old one until you confirm you deleted it there, and
starts the reminder clock again.
"""
import datetime as _dt
import json
import os
import secrets
import string
import subprocess
import uuid
from pathlib import Path

SECRET_TOOL = os.environ.get("OCEAN_KEYS_SECRET_TOOL", "secret-tool")
APP = "ocean-keys"

PROVIDERS = {
    "anthropic": ("Anthropic (Claude)", "https://console.anthropic.com/settings/keys", "claude"),
    "openai": ("OpenAI (ChatGPT)", "https://platform.openai.com/api-keys", "chatgpt"),
    "google": ("Google AI (Gemini)", "https://aistudio.google.com/apikey", None),
    "xai": ("xAI (Grok)", "https://console.x.ai", None),
    "moonshot": ("Moonshot (Kimi)", "https://platform.moonshot.ai/console/api-keys", None),
    "perplexity": ("Perplexity", "https://www.perplexity.ai/settings/api", None),
    "github": ("GitHub", "https://github.com/settings/tokens", None),
    "supabase": ("Supabase", "https://supabase.com/dashboard/account/tokens", None),
    "huggingface": ("Hugging Face", "https://huggingface.co/settings/tokens", None),
    "other": ("Other", "", None),
}
KINDS = ("password", "apikey")


class KeysError(Exception):
    """A problem worded for the person."""


def today():
    return _dt.date.today()


def config_dir():
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "ocean-keys"


def _items_path():
    return config_dir() / "items.json"


def load_items():
    try:
        data = json.loads(_items_path().read_text())
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as e:
        raise KeysError(f"The Ocean Keys list could not be read ({e}).")
    return data if isinstance(data, list) else []


def save_items(items):
    d = config_dir()
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    p = _items_path()
    tmp = p.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(items, f, indent=1)
    os.replace(tmp, p)


# ------------------------------------------------------------ keyring
def _attrs(item_id, slot="current"):
    return ["app", APP, "id", item_id, "slot", slot]


def _secret_tool(args, stdin=None):
    try:
        r = subprocess.run([SECRET_TOOL] + args, input=stdin, capture_output=True,
                           text=True, timeout=30)
    except FileNotFoundError:
        raise KeysError("The keyring tool (secret-tool) is missing, so nothing can be stored safely.")
    except subprocess.TimeoutExpired:
        raise KeysError("The keyring did not answer. Unlock KDE Wallet and try again.")
    return r


def store_secret(item_id, label, secret, slot="current"):
    if not secret:
        raise KeysError("Nothing to save: the secret is empty.")
    r = _secret_tool(["store", "--label", f"Ocean Keys: {label}"] + _attrs(item_id, slot), secret)
    if r.returncode != 0:
        raise KeysError("The keyring refused to save this. Unlock KDE Wallet and try again.")


def get_secret(item_id, slot="current"):
    r = _secret_tool(["lookup"] + _attrs(item_id, slot))
    if r.returncode != 0:
        return None
    return r.stdout.rstrip("\n")


def clear_secret(item_id, slot="current"):
    _secret_tool(["clear"] + _attrs(item_id, slot))


# ------------------------------------------------------------ items
def add_item(name, kind, secret, provider="other", username="", url="",
             rotate_days=90, note="", items=None):
    if kind not in KINDS:
        raise KeysError("Pick password or API key.")
    if provider not in PROVIDERS:
        provider = "other"
    items = load_items() if items is None else items
    item = {"id": uuid.uuid4().hex, "name": name.strip() or "Untitled", "kind": kind,
            "provider": provider, "username": username, "url": url,
            "created": today().isoformat(), "rotated": today().isoformat(),
            "rotate_days": int(rotate_days or 0), "note": note,
            "old_pending": False, "use_for_chat": False}
    store_secret(item["id"], item["name"], secret)
    items.append(item)
    save_items(items)
    return item


def find(items, item_id):
    for it in items:
        if it["id"] == item_id:
            return it
    raise KeysError("That entry no longer exists.")


def days_left(item, on=None):
    """Days until rotation is due (negative = overdue); None = no reminder."""
    if not item.get("rotate_days"):
        return None
    last = _dt.date.fromisoformat(item["rotated"])
    return (last + _dt.timedelta(days=item["rotate_days"]) - (on or today())).days


def status_text(item, on=None):
    d = days_left(item, on)
    if item.get("old_pending"):
        return ("Delete the old key at the service, then confirm" if item["kind"] == "apikey"
                else "Check the new password works, then confirm")
    if d is None:
        return "No reminder"
    if d < 0:
        return f"Overdue by {-d} day{'s' if d != -1 else ''}"
    if d == 0:
        return "Due today"
    return f"Due in {d} day{'s' if d != 1 else ''}"


def due_items(items, on=None, within=7):
    out = []
    for it in items:
        d = days_left(it, on)
        if it.get("old_pending") or (d is not None and d <= within):
            out.append(it)
    return out


def rotate(item_id, new_secret, items=None):
    """Store a new secret; keep the old one until the person confirms they
    deleted it at the provider. Also updates Chat's key if linked."""
    items = load_items() if items is None else items
    it = find(items, item_id)
    old = get_secret(item_id)
    if old is not None and old == new_secret:
        raise KeysError("That is the same key as before. Create a new one on the provider's page.")
    if old is not None:
        store_secret(item_id, it["name"] + " (old)", old, slot="previous")
    store_secret(item_id, it["name"], new_secret)
    it["rotated"] = today().isoformat()
    it["old_pending"] = old is not None
    save_items(items)
    if it.get("use_for_chat"):
        sync_to_chat(it, new_secret)
    return it


def confirm_old_deleted(item_id, items=None):
    items = load_items() if items is None else items
    it = find(items, item_id)
    clear_secret(item_id, slot="previous")
    it["old_pending"] = False
    save_items(items)
    return it


def delete_item(item_id, items=None):
    items = load_items() if items is None else items
    it = find(items, item_id)
    clear_secret(item_id)
    clear_secret(item_id, slot="previous")
    items.remove(it)
    save_items(items)


def sync_to_chat(item, secret):
    """Give the Chat button this key (Claude or ChatGPT only)."""
    target = PROVIDERS.get(item.get("provider"), (None, None, None))[2]
    if not target:
        return False
    import sys
    sys.path.insert(0, os.environ.get("OCEAN_AI_LIB", "/usr/lib/ocean-ai"))
    from oceanai import core as ai
    s = ai.load_settings()
    s.setdefault(target, {})["key"] = secret
    ai.save_settings(s)
    return True


def generate_password(length=20, symbols=True):
    length = max(8, min(int(length), 128))
    alphabet = string.ascii_letters + string.digits + ("!@#$%^&*-_=+?" if symbols else "")
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(length))
        if (any(c.islower() for c in pw) and any(c.isupper() for c in pw)
                and any(c.isdigit() for c in pw)
                and (not symbols or any(not c.isalnum() for c in pw))):
            return pw
