import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "release_gate"))

from release_gate import ApiError, NotFound, evaluate  # noqa: E402


def fake_api(latest: dict[str, str], repos: set[str] = frozenset(), failing: set[str] = frozenset()):
    def api(path: str) -> dict:
        repo = path.removeprefix("repos/").removesuffix("/releases/latest")
        if repo in failing:
            raise ApiError("HTTP 502")
        if path.endswith("/releases/latest"):
            if repo in latest:
                return {"tag_name": latest[repo]}
            raise NotFound("HTTP 404")
        if repo in repos or repo in latest:
            return {"full_name": repo}
        raise NotFound("HTTP 404")
    return api


class ReleaseGateTests(unittest.TestCase):
    def test_no_release_line_passes(self):
        result = evaluate(fake_api({}), "Fix a broken link.\n")
        self.assertFalse(result.blocked)
        self.assertEqual([], result.warnings)

    def test_latest_reached_or_passed(self):
        api = fake_api({"Azure/agent-landing-zone": "v7.7.1"})
        for wanted in ("v7.7.0", "v7.7.1"):
            result = evaluate(api, f"Release: Azure/agent-landing-zone@{wanted}")
            self.assertFalse(result.blocked, wanted)
            self.assertEqual(1, len(result.passed))

    def test_waits_while_release_is_not_latest(self):
        api = fake_api({"Azure/agent-landing-zone": "v7.6.1"})
        result = evaluate(api, "Release: Azure/agent-landing-zone@v7.7.0")
        self.assertTrue(result.blocked)
        self.assertIn("Latest is v7.6.1", result.waiting[0])

    def test_every_repository_must_be_latest(self):
        api = fake_api({"Azure/agent-landing-zone": "v7.7.0", "Azure/other": "v1.2.0"})
        body = "Release: Azure/agent-landing-zone@v7.7.0\nRelease: Azure/other@v1.3.0\n"
        result = evaluate(api, body)
        self.assertTrue(result.blocked)
        self.assertEqual(1, len(result.passed))
        self.assertEqual(1, len(result.waiting))

    def test_malformed_line_is_ignored_with_warning(self):
        for line in ("Release: v7.7.0", "Release: Azure/agent-landing-zone v7.7.0",
                     "Release: Azure/agent-landing-zone@7.7.0", "Release: Azure/agent-landing-zone@v7.7"):
            result = evaluate(fake_api({}), line)
            self.assertFalse(result.blocked, line)
            self.assertEqual(1, len(result.warnings), line)

    def test_unknown_repository_is_ignored_with_warning(self):
        result = evaluate(fake_api({}), "Release: Azure/agent-landng-zone@v7.7.0")
        self.assertFalse(result.blocked)
        self.assertIn("was not found", result.warnings[0])

    def test_repository_without_latest_waits(self):
        api = fake_api({}, repos={"Azure/new-component"})
        result = evaluate(api, "Release: Azure/new-component@v1.0.0")
        self.assertTrue(result.blocked)
        self.assertIn("no Latest release", result.waiting[0])

    def test_api_failure_blocks(self):
        api = fake_api({}, failing={"Azure/agent-landing-zone"})
        result = evaluate(api, "Release: Azure/agent-landing-zone@v7.7.0")
        self.assertTrue(result.blocked)
        self.assertIn("Re-run", result.errors[0])

    def test_line_must_start_with_release(self):
        body = "See the note below.\nThe Release: Azure/agent-landing-zone@v9.0.0 is planned.\n"
        result = evaluate(fake_api({}), body)
        self.assertFalse(result.blocked)
        self.assertEqual([], result.warnings)


if __name__ == "__main__":
    unittest.main()
