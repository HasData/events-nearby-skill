"""Build the demo from a recorded run: the trimmed responses a live run cached, the last list it made, and meta.json
with the arguments --demo fills in for each command. Event tokens expire within minutes, so the demo keeps a placeholder
(the demo finds an event's details by its id).

    EVENTS_NEARBY_HOME=/tmp/rec python skills/events-nearby/scripts/events.py find Chicago --when weekend
    EVENTS_NEARBY_HOME=/tmp/rec python skills/events-nearby/scripts/events.py week Chicago
    EVENTS_NEARBY_HOME=/tmp/rec python skills/events-nearby/scripts/events.py details 8
    python tools/make_demo.py /tmp/rec
"""
import argparse
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "skills" / "events-nearby" / "demo"
DEFAULTS = {"find": {"city": "Chicago"}, "week": {"city": "Chicago"}, "details": {"event": "8"},
            "calendar": {"events": ["8", "13", "19"]}}
PHONE = re.compile(r"\(?\b[2-9]\d{2}\)?[ .-]\d{3}[ .-]\d{4}\b|\+\d{1,3}[ .-]?\(?\d{2,4}\)?[ .-]\d{2,4}[ .-]\d{2,4}")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def clean(x):
    if isinstance(x, dict):
        return {k: ("demo" if k == "token" else clean(v)) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    if isinstance(x, str):
        return PHONE.sub("[removed]", EMAIL.sub("[removed]", x))
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("home")
    a = ap.parse_args()
    home = Path(a.home)
    files = sorted((home / "cache").glob("*/*.json"))
    last = home / "last.json"
    if not files or not last.exists():
        raise SystemExit(f"no recording under {home}; the demo is left as it was")
    resp = DEMO / "responses"
    if resp.exists():
        shutil.rmtree(resp)
    resp.mkdir(parents=True)
    for f in files:
        (resp / f.name).write_text(json.dumps(clean(json.loads(f.read_text(encoding="utf-8"))), ensure_ascii=False, indent=1), encoding="utf-8")
    (DEMO / "last.json").write_text(json.dumps(clean(json.loads(last.read_text(encoding="utf-8"))), ensure_ascii=False, indent=1), encoding="utf-8")
    t0 = min(f.stat().st_mtime for f in files)
    meta = {"recorded_at": datetime.fromtimestamp(t0, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), **DEFAULTS}
    (DEMO / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"{len(files)} responses and the last list, recorded {meta['recorded_at']}")


if __name__ == "__main__":
    main()
