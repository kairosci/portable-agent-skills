import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from validate_portability import audit_catalog, audit_skill  # noqa: E402
from sync_skills import normalize_skill  # noqa: E402


VALID_SKILL = """---
name: example-skill
description: Use when a task matches the example workflow.
license: MIT
metadata:
  source: test
---
# Example

## Cross-agent execution
Use available tools and disclose missing capabilities.
"""


class PortabilityAuditTests(unittest.TestCase):
    def write_skill(self, root: Path, text: str, folder: str = "example-skill") -> Path:
        skill_dir = root / folder
        skill_dir.mkdir(parents=True, exist_ok=True)
        (skill_dir / "SKILL.md").write_text(text)
        return skill_dir

    def test_accepts_standard_portable_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            path = self.write_skill(Path(temp), VALID_SKILL)
            self.assertEqual(audit_skill(path), [])

    def test_rejects_nonstandard_host_frontmatter(self):
        text = VALID_SKILL.replace("license: MIT\n", "disable-model-invocation: true\n")
        with tempfile.TemporaryDirectory() as temp:
            findings = audit_skill(self.write_skill(Path(temp), text))
            self.assertTrue(any("disable-model-invocation" in item for item in findings))

    def test_rejects_name_that_does_not_match_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            findings = audit_skill(self.write_skill(Path(temp), VALID_SKILL, "other-name"))
            self.assertTrue(any("name" in item and "directory" in item for item in findings))

    def test_rejects_missing_capability_adaptation_contract(self):
        text = VALID_SKILL.replace("## Cross-agent execution", "## Workflow")
        with tempfile.TemporaryDirectory() as temp:
            findings = audit_skill(self.write_skill(Path(temp), text))
            self.assertTrue(any("Cross-agent execution" in item for item in findings))

    def test_rejects_invalid_yaml_frontmatter(self):
        text = VALID_SKILL.replace("metadata:\n  source: test", "metadata: [broken")
        with tempfile.TemporaryDirectory() as temp:
            findings = audit_skill(self.write_skill(Path(temp), text))
            self.assertTrue(any("YAML" in item for item in findings))

    def test_catalog_enforces_exact_count(self):
        with tempfile.TemporaryDirectory() as temp:
            self.write_skill(Path(temp), VALID_SKILL)
            findings = audit_catalog(Path(temp), expected_count=150)
            self.assertTrue(any("expected 150" in item for item in findings))

    def test_normalization_removes_host_extensions_and_preserves_intent(self):
        text = """---
name: example-skill
description: Use when needed.
disable-model-invocation: true
allowed-tools: Read, Write, Bash
---
# Example
Do the task.
"""
        normalized = normalize_skill(text, "example-skill")
        findings = audit_skill_text(normalized, "example-skill")
        self.assertEqual(findings, [])
        self.assertIn("only when the user explicitly requests it", normalized)
        self.assertIn("file reading", normalized)
        self.assertIn("file writing", normalized)

    def test_anthropic_api_skill_has_spec_length_trigger_description(self):
        text = """---
name: claude-api
description: {description}
---
# Anthropic API reference
Use current provider documentation.
""".format(description="Use when working with Anthropic. " + "Trigger context. " * 100)
        normalized = normalize_skill(text, "claude-api")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "claude-api"
            path.mkdir()
            (path / "SKILL.md").write_text(normalized)
            self.assertEqual(audit_skill(path), [])
        self.assertLessEqual(len(normalized.split("description:", 1)[1].splitlines()[0]), 1024)

    def test_normalization_removes_runtime_path_and_argument_variables(self):
        text = """---
name: example-skill
description: Use when needed.
---
# Example
```bash
export CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
node "$CLAUDE_PLUGIN_ROOT/scripts/example.js" "$ARGUMENTS"
```
"""
        normalized = normalize_skill(text, "example-skill")
        self.assertNotIn("CODEX_HOME", normalized)
        self.assertNotIn("CLAUDE_PLUGIN_ROOT", normalized)
        self.assertNotIn("$ARGUMENTS", normalized)
        self.assertIn("$SKILL_ROOT", normalized)

    def test_hatch_pet_normalizes_codex_only_generation_requirements(self):
        source = """---
name: hatch-pet
description: Make a Codex-compatible pet.
---
# Hatch Pet
Use `$imagegen` and save output to `${CODEX_HOME:-$HOME/.codex}/pets`.
"""
        normalized = normalize_skill(source, "hatch-pet")
        self.assertNotIn("$imagegen", normalized)
        self.assertNotIn("CODEX_HOME", normalized)
        self.assertNotIn("Codex-compatible", normalized)
        self.assertIn("image-generation capability", normalized)

    def test_agent_workflows_do_not_assume_claude_as_the_running_host(self):
        source = """---
name: verification-loop
description: Verify a Claude Code session.
---
# Verification Loop
Claude Code should check all tests before it reports completion.
"""
        normalized = normalize_skill(source, "verification-loop")
        self.assertNotIn("Claude Code", normalized)
        self.assertNotIn("Claude", normalized)
        self.assertIn("agent runtime", normalized)


def audit_skill_text(text: str, name: str) -> list[str]:
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / name
        path.mkdir()
        (path / "SKILL.md").write_text(text)
        return audit_skill(path)


if __name__ == "__main__":
    unittest.main()
