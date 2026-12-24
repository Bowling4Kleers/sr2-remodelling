"""Posts newly finished models to Discord. Runs on GitHub right after tools/update.py.

Needs DISCORD_WEBHOOK; without it nothing happens. data/announced.json remembers what was posted. The first
run only fills it, so the models that were finished before are not posted. Each model is posted once.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SITE = "https://genesisdone.github.io/sr2-remodelling/"
RAW = "https://raw.githubusercontent.com/genesisdone/sr2-remodelling/main/"
GREEN = 0x3BA55D
PER_MESSAGE = 10  # Discord allows ten cards in one message


def load(name, default=None):
    path = DATA / name
    return json.loads(path.read_text(encoding="utf8")) if path.is_file() else default


def save(names):
    text = json.dumps(sorted(names), ensure_ascii=False, indent=1) + "\n"
    (DATA / "announced.json").write_text(text, encoding="utf8", newline="\n")


def picture(state, plan):
    """The newest picture of the remake, never the one of the original."""
    names = [name for name in state.get("pictures", []) if name.startswith("latest_")]
    names.sort(key=lambda name: not name.startswith("latest_front"))
    if names:
        return f"{state['folder']}/{names[0]}"
    views = sorted((view for view in plan.get("pics") or [] if view.get("latest")), key=lambda view: view.get("view") != "front")
    return views[0]["latest"] if views else None


def plain(text):
    """Text without Discord formatting, links or mentions."""
    return re.sub(r"([\\*_~`|>\[\]()#<@])", r"\\\1", str(text))


def card(key, state, plan):
    single = re.fullmatch(r"SR2-(\d+)", key)
    result = {
        "title": plain(plan.get("name") or key)[:250],
        "url": SITE + (f"#model/{int(single[1])}" if single else "#plan/" + urllib.parse.quote(key)),
        "color": GREEN,
    }
    note = plain(state.get("note", ""))[:1000]
    if note:
        result["description"] = note
    fields = []
    if state.get("by"):
        fields.append({"name": "Made by", "value": plain(state["by"])[:200], "inline": True})
    triangles = state.get("tris") or plan.get("tris")
    if triangles:
        fields.append({"name": "Triangles", "value": f"{triangles[0]:,}", "inline": True})
    if fields:
        result["fields"] = fields
    image = picture(state, plan)
    if image and (ROOT / image).is_file():
        result["image"] = {"url": RAW + urllib.parse.quote(image)}
    return result


def send(webhook, cards):
    count = len(cards)
    body = {
        "content": "A new model is finished" if count == 1 else f"{count} new models are finished",
        "embeds": cards,
        "allowed_mentions": {"parse": []},
    }
    request = urllib.request.Request(
        webhook + "?wait=true", json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "sr2-remodelling"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        response.read()


def main(post=send):
    webhook = os.environ.get("DISCORD_WEBHOOK", "").strip()
    if not webhook:
        print("No DISCORD_WEBHOOK, so nothing is posted.")
        return
    states, plans = load("state.json", {}), load("plans.json", {})
    finished = [key for key, state in states.items() if state.get("status") == "finished"]
    announced = load("announced.json")
    if announced is None:
        save(finished)
        print(f"First run: {len(finished)} finished models noted, none posted.")
        return
    announced = set(announced)
    new = [key for key in finished if key not in announced]
    for start in range(0, len(new), PER_MESSAGE):
        keys = new[start : start + PER_MESSAGE]
        try:
            post(webhook, [card(key, states[key], plans.get(key, {})) for key in keys])
        except (urllib.error.URLError, OSError) as error:
            # Not noted as posted, so the next run tries again. The address is a secret: never print it.
            print(f"::warning::Discord did not take the post ({getattr(error, 'code', type(error).__name__)}). The next run tries again.")
            return
        announced.update(keys)
        save(announced)
        print("Posted:", ", ".join(keys))
        time.sleep(1)


if __name__ == "__main__":
    sys.exit(main())
