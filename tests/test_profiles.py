# SPDX-License-Identifier: Apache-2.0
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("profile_contract", ROOT / "cli/profile_contract.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class Profiles(unittest.TestCase):
    def setUp(self):
        self.c = m.load(ROOT / "profiles/catalog.json")
        self.plan = {"schema": 1, "selected": "personal", "profiles": [
            {"id": "personal", "template": "personal", "label": "Personal", "mode": "active"},
            {"id": "business-a", "template": "business", "label": "Business A", "mode": "background"},
            {"id": "business-b", "template": "business", "label": "Business B", "mode": "paused"},
            {"id": "private", "template": "private", "label": "Private", "mode": "locked"}]}
    def test_catalog(self):
        self.assertEqual(len(m.validate_catalog(self.c)["templates"]), 11)
    def test_multiple_same_template(self):
        result = m.validate_plan(self.c, self.plan)
        self.assertEqual(result["profile_count"], 4)
        self.assertEqual(result["security_counts"]["isolated"], 2)
        self.assertFalse(result["runtime_verified"])
    def test_exact_ten(self):
        for i in range(6):
            self.plan["profiles"].append(dict(id=f"custom-{i}", template="custom", label="Custom", mode="paused"))
        self.assertEqual(m.validate_plan(self.c, self.plan)["profile_count"], 10)
        self.plan["profiles"].append(dict(id="extra", template="custom", label="Extra", mode="paused"))
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_duplicate_id(self):
        self.plan["profiles"].append(copy.deepcopy(self.plan["profiles"][1]))
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_second_parent(self):
        self.plan["profiles"][1]["template"] = "personal"
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_no_parent(self):
        self.plan["profiles"][0]["template"] = "custom"
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_parent_pause(self):
        self.plan["profiles"][0]["mode"] = "paused"
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_double_selection(self):
        self.plan["profiles"][1]["mode"] = "active"
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_locked_selection(self):
        self.plan["selected"] = "private"
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_second_private(self):
        self.plan["profiles"][1]["template"] = "private"
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_second_work(self):
        for p in self.plan["profiles"][1:3]: p["template"] = "work"
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_unknown_mode(self):
        self.plan["profiles"][1]["mode"] = "unrestricted"
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_unknown_field(self):
        self.plan["profiles"][1]["android_user_id"] = 0
        with self.assertRaises(ValueError): m.validate_plan(self.c, self.plan)
    def test_default_deny(self):
        self.c["default_sharing"] = "allow"
        with self.assertRaises(ValueError): m.validate_catalog(self.c)
    def test_security_downgrade(self):
        self.c["templates"][4]["security"] = "isolated"
        with self.assertRaises(ValueError): m.validate_catalog(self.c)
    def test_bool_schema(self):
        self.c["schema"] = True
        with self.assertRaises(ValueError): m.validate_catalog(self.c)
    def test_invalid_capacity(self):
        self.c["max_profiles"] = 20
        with self.assertRaises(ValueError): m.validate_catalog(self.c)
    def test_overlay_only_custom(self):
        root = ET.fromstring(m.overlay(self.c))
        self.assertEqual(root.tag, "user-types")
        self.assertEqual(len(root), 1)
        self.assertEqual(root[0].attrib, {"name": m.SECURITY["isolated"], "max-allowed-per-parent": "9"})
        self.assertEqual(len(root[0]), 0)
    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "plan.json"
            p.write_text('{"schema":1,"schema":2}')
            with self.assertRaises(ValueError): m.load(p)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "plan.json"
            p.write_text(json.dumps(self.plan))
            result = subprocess.run([sys.executable, "-B", str(ROOT / "cli/profile_contract.py"),
                                     "validate-plan", str(p)], capture_output=True)
            self.assertEqual(result.returncode, 0)
            self.assertFalse(json.loads(result.stdout)["runtime_verified"])
            p.write_text("{}")
            result = subprocess.run([sys.executable, "-B", str(ROOT / "cli/profile_contract.py"),
                                     "validate-plan", str(p)], capture_output=True)
            self.assertEqual(result.returncode, 1)
    def test_no_device_mutation_command(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "cli/profile_contract.py"),
                                 "create-profile"], capture_output=True)
        self.assertEqual(result.returncode, 2)

if __name__ == "__main__":
    unittest.main()
