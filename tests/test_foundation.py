# SPDX-License-Identifier: Apache-2.0
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gc_mobile", ROOT / "cli/gc_mobile.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class Foundation(unittest.TestCase):
    def setUp(self):
        self.host = dict(linux=True, arch="x86_64", cpu=16, ram_bytes=m.MIN_RAM,
                         free_bytes=m.MIN_DISK, kvm=True, git=True, repo=True)
        self.lock = m.read_json(ROOT / "manifests/source-lock.json")
        self.devices = m.read_json(ROOT / "device/support.json")
    def test_preflight_threshold(self):
        self.assertEqual(m.preflight(self.host)["status"], "preflight-passed")
    def test_each_host_gate(self):
        for key, bad in (("linux", False), ("arch", "aarch64"), ("cpu", 15),
                         ("ram_bytes", m.MIN_RAM-1), ("free_bytes", m.MIN_DISK-1),
                         ("kvm", False), ("git", False), ("repo", False)):
            with self.subTest(key=key):
                self.assertEqual(m.preflight(dict(self.host, **{key:bad}))["status"], "blocked")
    def test_candidate(self):
        self.assertEqual(m.validate_source(self.lock)["status"], "candidate-record-valid")
    def test_source_invalid_pin(self):
        self.lock["baseline"]["commit"] = "main"
        with self.assertRaises(ValueError): m.validate_source(self.lock)
    def test_source_invalid_url(self):
        self.lock["baseline"]["url"] = "https://example.com"
        with self.assertRaises(ValueError): m.validate_source(self.lock)
    def test_source_cannot_approve(self):
        self.lock["baseline"]["status"] = "qualified"
        with self.assertRaises(ValueError): m.validate_source(self.lock)
    def test_source_duplicate(self):
        self.lock["references"].append(copy.deepcopy(self.lock["references"][0]))
        with self.assertRaises(ValueError): m.validate_source(self.lock)
    def test_source_missing(self):
        self.lock["references"].pop()
        with self.assertRaises(ValueError): m.validate_source(self.lock)
    def test_source_zero_hash(self):
        self.lock["baseline"]["tag_object"] = "0"*40
        with self.assertRaises(ValueError): m.validate_source(self.lock)
    def test_source_bool_schema(self):
        self.lock["schema"] = True
        with self.assertRaises(ValueError): m.validate_source(self.lock)
    def test_targets(self):
        self.assertEqual(len(m.validate_devices(self.devices)["targets"]), 3)
    def test_no_unsafe_flags(self):
        for flag in ("qualified", "flash_allowed", "relock_allowed"):
            with self.subTest(flag=flag):
                d = copy.deepcopy(self.devices)
                d["targets"][1][flag] = True
                with self.assertRaises(ValueError): m.validate_devices(d)
    def test_no_fake_hardened(self):
        self.devices["targets"][1]["tier"] = "hardened"
        with self.assertRaises(ValueError): m.validate_devices(self.devices)
    def test_duplicate_target(self):
        self.devices["targets"].append(copy.deepcopy(self.devices["targets"][0]))
        with self.assertRaises(ValueError): m.validate_devices(self.devices)
    def test_missing_target(self):
        self.devices["targets"].pop()
        with self.assertRaises(ValueError): m.validate_devices(self.devices)
    def test_cli_source(self):
        p = subprocess.run([sys.executable,str(ROOT/"cli/gc_mobile.py"),"source-check"],capture_output=True)
        self.assertEqual(p.returncode,0)
        self.assertEqual(json.loads(p.stdout)["status"],"candidate-record-valid")
    def test_cli_no_flash(self):
        p = subprocess.run([sys.executable,str(ROOT/"cli/gc_mobile.py"),"flash"],capture_output=True)
        self.assertEqual(p.returncode,2)
    def test_missing_workspace(self):
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run([sys.executable,str(ROOT/"cli/gc_mobile.py"),"preflight","--workspace",d+"/missing"],capture_output=True)
            self.assertEqual(p.returncode,1)

if __name__ == "__main__": unittest.main()
