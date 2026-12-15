# SPDX-License-Identifier: Apache-2.0
"""Offline development contract, never an Android authorization authority."""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECURITY = {"primary": "existing-parent", "managed": "android.os.usertype.profile.MANAGED",
            "private": "android.os.usertype.profile.PRIVATE", "isolated": "com.goreecloud.profile.ISOLATED"}
TEMPLATES = {"personal": "primary", "work": "managed", "private": "private",
             **dict.fromkeys(("business", "family", "development", "finance", "testing",
                             "entertainment", "travel", "custom"), "isolated")}
SHARING = {"clipboard", "contacts", "calendar", "files", "notifications", "shortcuts",
           "media", "location", "ai_context"}
ID = re.compile(r"[a-z][a-z0-9-]{0,47}")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def keys(obj, expected):
    require(isinstance(obj, dict) and set(obj) == set(expected), "unexpected fields")

def load(path):
    def pairs(items):
        obj = {}
        for k, v in items:
            require(k not in obj, "duplicate JSON key")
            obj[k] = v
        return obj
    require(path.stat().st_size <= 65536, "input too large")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)

def validate_catalog(c):
    keys(c, ("schema", "status", "max_profiles", "security_types", "templates", "sharing", "default_sharing"))
    require(type(c["schema"]) is int and c["schema"] == 1 and c["status"] == "development-only",
            "unsupported development catalog")
    require(type(c["max_profiles"]) is int and 2 <= c["max_profiles"] <= 10, "unqualified capacity")
    require(c["security_types"] == SECURITY, "security type mapping changed")
    require(c["default_sharing"] == "deny" and isinstance(c["sharing"], list)
            and len(c["sharing"]) == len(SHARING) and set(c["sharing"]) == SHARING, "unsafe sharing")
    require(isinstance(c["templates"], list), "invalid templates")
    seen = set()
    for t in c["templates"]:
        keys(t, ("id", "label", "security", "glyph", "color"))
        require(isinstance(t["id"], str) and t["id"] in TEMPLATES and t["id"] not in seen,
                "invalid template identity")
        require(t["security"] == TEMPLATES[t["id"]], "template security mismatch")
        require(isinstance(t["label"], str) and 0 < len(t["label"]) <= 64
                and t["label"].isprintable(), "invalid label")
        require(isinstance(t["glyph"], str) and ID.fullmatch(t["glyph"]), "invalid glyph")
        require(isinstance(t["color"], str) and re.fullmatch(r"#[0-9a-fA-F]{6}", t["color"]), "invalid color")
        seen.add(t["id"])
    require(seen == set(TEMPLATES), "missing template")
    return c

def validate_plan(c, plan):
    validate_catalog(c)
    keys(plan, ("schema", "profiles", "selected"))
    require(type(plan["schema"]) is int and plan["schema"] == 1, "unsupported plan schema")
    profiles = plan["profiles"]
    require(isinstance(profiles, list) and 1 <= len(profiles) <= c["max_profiles"], "capacity exceeded")
    seen = set()
    counts = dict.fromkeys(SECURITY, 0)
    selected = []
    for p in profiles:
        keys(p, ("id", "template", "label", "mode"))
        require(isinstance(p["id"], str) and ID.fullmatch(p["id"]) and p["id"] not in seen, "invalid profile ID")
        require(isinstance(p["template"], str) and p["template"] in TEMPLATES, "unknown template")
        require(isinstance(p["label"], str) and 0 < len(p["label"]) <= 64 and p["label"].isprintable(), "invalid label")
        security = TEMPLATES[p["template"]]
        counts[security] += 1
        require(p["mode"] in ("active", "background", "paused", "locked"), "unknown mode")
        require(security != "primary" or p["mode"] in ("active", "background"), "parent cannot pause or lock independently")
        if p["mode"] == "active":
            selected.append(p["id"])
        seen.add(p["id"])
    require(counts["primary"] == 1, "exactly one existing primary parent required")
    require(counts["managed"] <= 1 and counts["private"] <= 1, "upstream managed/private capacity not qualified")
    require(len(selected) == 1 and plan["selected"] == selected[0], "one active selection required")
    return {"status": "development-plan-valid", "profile_count": len(profiles),
            "security_counts": counts, "default_sharing": "deny",
            "runtime_verified": False}

def overlay(c):
    validate_catalog(c)
    root = ET.Element("user-types", {"version": "0"})
    ET.SubElement(root, "profile-type", {"name": SECURITY["isolated"],
                  "max-allowed-per-parent": str(c["max_profiles"] - 1)})
    ET.indent(root)
    return '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("catalog")
    sub.add_parser("overlay-preview")
    plan = sub.add_parser("validate-plan")
    plan.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        c = validate_catalog(load(ROOT / "profiles/catalog.json"))
        if args.command == "overlay-preview":
            print(overlay(c), end="")
        else:
            result = c if args.command == "catalog" else validate_plan(c, load(args.file))
            print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"status": "error", "kind": type(exc).__name__}), file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
