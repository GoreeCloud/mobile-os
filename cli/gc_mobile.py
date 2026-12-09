#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Read-only development foundation. No build, flash or remote-write operations."""
import argparse
import json
import os
import platform
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GIB = 1024**3
SHA = re.compile(r"[0-9a-f]{40}")
MIN_RAM = 64 * GIB
MIN_DISK = 400 * GIB
MIN_CPU = 16

def read_json(path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)

def host_report(workspace):
    if not workspace.is_dir():
        raise ValueError("workspace must be an existing directory")
    ram = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    return {"linux": platform.system() == "Linux",
            "arch": platform.machine(),
            "cpu": os.cpu_count() or 0, "ram_bytes": ram,
            "free_bytes": shutil.disk_usage(workspace).free,
            "kvm": os.access("/dev/kvm", os.R_OK | os.W_OK),
            "git": shutil.which("git") is not None,
            "repo": shutil.which("repo") is not None}

def preflight(report):
    checks = {
        "linux_x86_64": report["linux"] is True and report["arch"] == "x86_64",
        "cpu": report["cpu"] >= MIN_CPU,
        "ram": report["ram_bytes"] >= MIN_RAM,
        "disk": report["free_bytes"] >= MIN_DISK,
        "kvm": report["kvm"] is True,
        "git": report["git"] is True,
        "repo": report["repo"] is True,
    }
    return {"status": "preflight-passed" if all(checks.values()) else "blocked",
            "checks": checks, "observed": report,
            "note": "Resource preflight only; toolchain, source, and build qualification still required."}

def exact_keys(obj, keys):
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ValueError("unexpected record fields")

def sha(value):
    return isinstance(value, str) and SHA.fullmatch(value) is not None and value != "0"*40

def validate_source(lock):
    exact_keys(lock, ("schema", "baseline", "references"))
    if type(lock["schema"]) is not int or lock["schema"] != 1:
        raise ValueError("unsupported source schema")
    b = lock["baseline"]
    exact_keys(b, ("url", "tag", "tag_object", "commit", "status"))
    if (b["url"] != "https://android.googlesource.com/platform/manifest"
            or not isinstance(b["tag"], str)
            or not re.fullmatch(r"android-[0-9]+\.[0-9]+\.[0-9]+_r[0-9]+", b["tag"])
            or not sha(b["tag_object"]) or not sha(b["commit"])
            or b["status"] != "candidate"):
        raise ValueError("invalid candidate baseline")
    expected = {"LineageOS dre": "https://github.com/LineageOS/android_device_oneplus_dre",
                "hardened_malloc": "https://github.com/GrapheneOS/hardened_malloc"}
    if not isinstance(lock["references"], list):
        raise ValueError("invalid references")
    seen = set()
    for r in lock["references"]:
        exact_keys(r, ("name", "url", "commit", "license", "status"))
        name = r["name"]
        if (not isinstance(name, str) or name not in expected or name in seen
                or r["url"] != expected[name] or not sha(r["commit"])
                or r["status"] != "reference-only"
                or not isinstance(r["license"], str) or not r["license"].strip()):
            raise ValueError("invalid reference")
        seen.add(name)
    if seen != set(expected):
        raise ValueError("missing reference")
    return {"status": "candidate-record-valid", "commit": b["commit"],
            "note": "Structural validation only; not a full manifest, source audit or signature verification."}

def validate_devices(data):
    exact_keys(data, ("schema", "targets"))
    if type(data["schema"]) is not int or data["schema"] != 1 or not isinstance(data["targets"], list):
        raise ValueError("unsupported device schema")
    expected = {"cuttlefish": ("x86_64", "development"), "dre": ("arm64", "experimental"),
                "pixel-reference": ("arm64", "unselected")}
    seen = set()
    for t in data["targets"]:
        exact_keys(t, ("id", "architecture", "tier", "qualified", "flash_allowed", "relock_allowed"))
        ident = t["id"]
        if (not isinstance(ident, str) or ident not in expected or ident in seen
                or (t["architecture"], t["tier"]) != expected[ident]
                or any(t[k] is not False for k in ("qualified", "flash_allowed", "relock_allowed"))):
            raise ValueError("invalid unqualified target policy")
        seen.add(ident)
    if seen != set(expected):
        raise ValueError("missing device target")
    return data

def main(argv=None):
    parser = argparse.ArgumentParser(prog="gc-mobile", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    host = sub.add_parser("preflight", help="read-only build host resource check")
    host.add_argument("--workspace", type=Path, required=True)
    sub.add_parser("source-check", help="validate candidate pin record")
    sub.add_parser("targets", help="show unqualified target policy")
    args = parser.parse_args(argv)
    try:
        if args.command == "preflight":
            result = preflight(host_report(args.workspace))
            code = 2 if result["status"] == "blocked" else 0
        elif args.command == "source-check":
            result = validate_source(read_json(ROOT / "manifests/source-lock.json"))
            code = 0
        else:
            result = validate_devices(read_json(ROOT / "device/support.json"))
            code = 0
        print(json.dumps(result, indent=2, sort_keys=True))
        return code
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "error", "error": type(exc).__name__}), file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
