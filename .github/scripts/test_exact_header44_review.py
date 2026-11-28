"""The new kernel finding cohort cannot authorize any other package or scope."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
import test_builder_vulnerability_policy as policy


class ExactHeader44Review(unittest.TestCase):
    def setUp(self):
        self.fixture = policy.BuilderPolicy()
        self.fixture.setUp()
        self.fixture.headers = json.loads((Path(__file__).resolve().parents[1] / "dapper-headers.json").read_text())
        review = self.fixture.headers["kernelImplementationReview44"]
        identifier, severity = next(iter(review["ids"].items()))
        finding = self.fixture.header()
        finding.update(VulnerabilityID=identifier, Severity=severity,
                       Description="In the Linux kernel, a kernel implementation vulnerability was resolved.")
        self.finding = finding

    def test_exact_kernel_header_review_requires_current_raw_description(self):
        self.assertEqual(self.fixture.check(), [])
        self.finding.pop("Description")
        self.assertTrue(self.fixture.check())

    def test_another_package_or_new_advisory_is_rejected(self):
        original = deepcopy(self.finding)
        for field, value in (("VulnerabilityID", "UNREVIEWED-NEW-KERNEL"),
                             ("PkgName", "linux-image-generic"),
                             ("InstalledVersion", "7.0.0-99.99"),
                             ("FixedVersion", "7.0.0-99.99")):
            self.fixture.report["Results"][0]["Vulnerabilities"] = [dict(original, **{field: value})]
            with self.subTest(field=field):
                self.assertTrue(self.fixture.check())

    def test_digest_and_native_payload_proofs_are_mandatory(self):
        self.fixture.headers["kernelImplementationReview44"]["packageSha256"] = "0" * 64
        with self.assertRaises(ValueError):
            self.fixture.check()

    def test_real_kernel_payload_cannot_use_header_review(self):
        self.fixture.boundary["kernel_modules"] = True
        with self.assertRaises(ValueError):
            self.fixture.check()
