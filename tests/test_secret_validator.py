"""Parity tests for the strict secret validator's placeholder and repetition refusal."""
from __future__ import annotations

import unittest

from helpers import expect_code
from pydotenvcage import validate_schema


def secret_schema():
    return {"keys": {"A": {"type": "secret"}}}


def schema_violation(testcase, value):
    return expect_code(testcase, lambda: validate_schema({"A": value}, secret_schema()), "SCHEMA_VIOLATION")


class SecretPlaceholderTest(unittest.TestCase):
    def test_exact_placeholders_rejected(self):
        for value in ("yourapikeyhere", "yoursecrethere", "yourtokenhere", "yoursecretkeyhere"):
            schema_violation(self, value)

    def test_canonicalized_placeholders_rejected(self):
        # underscores, hyphens and letter case do not disguise a placeholder
        for value in (
            "your-api-key-here",
            "your_api_key_here",
            "YourApiKeyHere",
            "your-secret-here",
            "p-a-s-s-w-o-r-d",
        ):
            schema_violation(self, value)

    def test_repeated_single_character_rejected(self):
        schema_violation(self, "aaaaaaaaaaaaaaaa")
        schema_violation(self, "00000000000000000")

    def test_real_secret_passes(self):
        self.assertTrue(validate_schema({"A": "RealSecret123!@#xyz"}, secret_schema())["ok"])
        self.assertTrue(validate_schema({"A": "ghp_x9Km2vBqRtYwZ8sdfghjklmnbv"}, secret_schema())["ok"])

    def test_near_miss_passes(self):
        # canonicalization is exact-match only, like the twin: added entropy passes
        self.assertTrue(validate_schema({"A": "yourapikeyhere-zz9x"}, secret_schema())["ok"])


if __name__ == "__main__":
    unittest.main()
