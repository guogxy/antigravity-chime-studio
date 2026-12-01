#!/usr/bin/env python3
"""Automated verification suite for Chime Studio plugin."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import chime  # noqa: E402
import chime_core  # noqa: E402


class TestPluginManifestAndStructure(unittest.TestCase):
    def test_plugin_json_schema_compliance(self) -> None:
        manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        allowed_keys = {
            "$schema", "name", "displayName", "description", "version",
            "disabled", "logo", "suggestedPrompts", "skills", "author",
            "homepage", "repository", "license", "keywords", "extensions",
        }
        self.assertTrue(set(manifest.keys()).issubset(allowed_keys))
        self.assertRegex(manifest["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        for forbidden_prefix in ("antigravity", "gemini", "claude", "cursor"):
            self.assertFalse(manifest["name"].lower().startswith(forbidden_prefix))
            self.assertFalse(manifest["displayName"].lower().startswith(forbidden_prefix))
        self.assertTrue((ROOT / manifest["logo"]).is_file())
        self.assertLessEqual(len(manifest["suggestedPrompts"]), 3)
        self.assertGreaterEqual(len(manifest["suggestedPrompts"]), 1)

    def test_hooks_json_structure_and_relative_paths(self) -> None:
        hooks = json.loads((ROOT / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("chime-studio", hooks)
        group = hooks["chime-studio"]
        self.assertIsInstance(group["SessionStart"], list)
        self.assertIsInstance(group["Stop"], list)
        self.assertIsInstance(group["PreToolUse"], list)
        for entry in group["PreToolUse"]:
            self.assertIn("matcher", entry)
            self.assertIsInstance(entry["hooks"], list)
            for h in entry["hooks"]:
                self.assertIn("./scripts/hook_runner.py", h["command"])
                self.assertNotIn("${PLUGIN_ROOT}", h["command"])
        for flat_event in ("SessionStart", "Stop"):
            for h in group[flat_event]:
                self.assertIn("./scripts/hook_runner.py", h["command"])
                self.assertNotIn("${PLUGIN_ROOT}", h["command"])

    def test_skill_frontmatter_matches_directory(self) -> None:
        skill_dir = ROOT / "skills" / "chime-studio"
        text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        m = re.search(r"^---\n(.*?)\n---", text, re.S)
        self.assertIsNotNone(m)
        fm = m.group(1)
        self.assertIn("name: chime-studio", fm)
        self.assertIn("description:", fm)

    def test_all_bundled_sounds_valid_wav(self) -> None:
        manifest = chime_core.load_builtin_manifest()
        self.assertEqual(len(manifest), 16)
        for item in manifest:
            wav_path = ROOT / "assets" / "sounds" / item["file"]
            self.assertTrue(wav_path.is_file(), f"Missing {wav_path}")
            with wave.open(str(wav_path), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getsampwidth(), 2)
                self.assertEqual(wf.getframerate(), 44100)
                self.assertGreater(wf.getnframes(), 4000)

    def test_all_presets_reference_valid_sounds(self) -> None:
        for pid, preset in chime_core.PRESETS.items():
            for ev_key, snd in preset["events"].items():
                self.assertIn(ev_key, chime_core.EVENT_META)
                if snd.startswith("sys:") and sys.platform != "darwin":
                    continue
                resolved = chime_core.resolve_sound_spec(snd)
                self.assertIsNotNone(resolved, f"Preset {pid}.{ev_key} -> {snd} did not resolve")


class TestCliAndHookRunner(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.env = os.environ.copy()
        self.env["CHIME_STUDIO_DATA_DIR"] = self.tmp.name
        self.env["CHIME_STUDIO_DRY_RUN"] = "1"
        os.environ["CHIME_STUDIO_DATA_DIR"] = self.tmp.name
        os.environ["CHIME_STUDIO_DRY_RUN"] = "1"

    def tearDown(self) -> None:
        os.environ.pop("CHIME_STUDIO_DATA_DIR", None)
        os.environ.pop("CHIME_STUDIO_DRY_RUN", None)
        self.tmp.cleanup()

    def run_hook(self, mode: str, payload: dict) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "./scripts/hook_runner.py", mode],
            cwd=str(ROOT),
            env=self.env,
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=False,
        )

    def test_cli_set_preset_import_and_volume(self) -> None:
        self.assertEqual(chime.main(["status"]), 0)
        self.assertEqual(chime.main(["list"]), 0)
        self.assertEqual(chime.main(["presets"]), 0)

        # Switch using Chinese alias
        self.assertEqual(chime.main(["set", "ask_question", "复古金币", "--enable"]), 0)
        cfg = chime_core.load_config()
        self.assertEqual(cfg["events"]["ask_question"]["sound"], "coin-collect")

        # Apply preset
        self.assertEqual(chime.main(["preset", "cyber-neon"]), 0)
        cfg = chime_core.load_config()
        self.assertEqual(cfg["activePreset"], "cyber-neon")
        self.assertEqual(cfg["events"]["task_complete"]["sound"], "cyber-pulse")

        # Volume percent & per-event
        self.assertEqual(chime.main(["volume", "65"]), 0)
        self.assertEqual(chime.main(["volume", "40", "--event", "command_run"]), 0)
        cfg = chime_core.load_config()
        self.assertAlmostEqual(cfg["volume"], 0.65)
        self.assertAlmostEqual(cfg["events"]["command_run"]["volume"], 0.40)

        # Import custom sound & bind
        sample_wav = ROOT / "assets" / "sounds" / "coin-collect.wav"
        self.assertEqual(
            chime.main(["import", str(sample_wav), "--name", "my-custom-bell", "--bind", "task_complete"]),
            0,
        )
        cfg = chime_core.load_config()
        self.assertEqual(cfg["events"]["task_complete"]["sound"], "custom:my-custom-bell")
        self.assertIsNotNone(chime_core.resolve_sound_spec("custom:my-custom-bell"))

        # Remove custom sound
        self.assertEqual(chime.main(["remove-custom", "my-custom-bell"]), 0)
        self.assertIsNone(chime_core.resolve_sound_spec("custom:my-custom-bell"))

        # Mute / unmute / reset
        self.assertEqual(chime.main(["mute"]), 0)
        self.assertFalse(chime_core.load_config()["enabled"])
        self.assertEqual(chime.main(["unmute"]), 0)
        self.assertTrue(chime_core.load_config()["enabled"])
        self.assertEqual(chime.main(["reset"]), 0)
        self.assertEqual(chime_core.load_config()["activePreset"], "apple-clean")

    def test_hook_contracts_all_events(self) -> None:
        r_start = self.run_hook("session_start", {"hookEventName": "SessionStart"})
        self.assertEqual(r_start.returncode, 0)
        self.assertEqual(json.loads(r_start.stdout), {})

        r_ask = self.run_hook("ask_question", {"toolCall": {"name": "ask_question"}, "hookEventName": "PreToolUse"})
        self.assertEqual(r_ask.returncode, 0)
        self.assertEqual(json.loads(r_ask.stdout), {"decision": "allow"})

        r_cmd = self.run_hook("command_run", {"toolCall": {"name": "run_command"}, "hookEventName": "PreToolUse"})
        self.assertEqual(r_cmd.returncode, 0)
        self.assertEqual(json.loads(r_cmd.stdout), {"decision": "allow"})

        r_stop = self.run_hook("stop", {"terminationReason": "NO_TOOL_CALL", "fullyIdle": True})
        self.assertEqual(r_stop.returncode, 0)
        self.assertEqual(json.loads(r_stop.stdout), {"decision": "stop"})

        r_err = self.run_hook("stop", {"terminationReason": "ERROR", "error": "boom"})
        self.assertEqual(r_err.returncode, 0)
        self.assertEqual(json.loads(r_err.stdout), {"decision": "stop"})

        r_cancel = self.run_hook("stop", {"terminationReason": "USER_CANCELED"})
        self.assertEqual(r_cancel.returncode, 0)
        self.assertEqual(json.loads(r_cancel.stdout), {"decision": "stop"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
