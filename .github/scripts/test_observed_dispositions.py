import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('observed', Path(__file__).with_name('verify-observed-dispositions.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ObservedDispositions(unittest.TestCase):
    known = 'GO-2026-5932\tpkg:golang/golang.org/x/crypto@v0.59.0\n'

    def test_observed_exact_record_passes(self):
        module.verify(self.known, self.known)

    def test_patched_record_absent_from_new_database_passes(self):
        module.verify(self.known, '')

    def test_new_cve_is_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(self.known, self.known.replace('5932', '9999'))

    def test_same_cve_other_version_is_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(self.known, self.known.replace('0.59.0', '0.58.0'))

    def test_empty_review_cannot_accept_a_finding(self):
        with self.assertRaises(ValueError):
            module.verify('', self.known)

    def test_malformed_or_missing_package_identity_is_rejected(self):
        for value in ('GO-2026-5932', 'GO-2026-5932\t', '\tpkg:golang/x@v1'):
            with self.assertRaises(ValueError):
                module.verify(self.known, value)


if __name__ == '__main__':
    unittest.main()
