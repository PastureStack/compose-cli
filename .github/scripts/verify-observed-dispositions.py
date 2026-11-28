"""Require every observed CVE/PURL to have its exact reviewed disposition.

Scanner databases may stop reporting patched packages. An absent historical
finding does not authorize any new finding, package version or package URL.
"""
import json
import sys


def read_rows(text):
    rows = text.splitlines()
    if any(len(row.split('\t')) != 2 or not row.split('\t')[0]
           or not row.split('\t')[1].startswith('pkg:') for row in rows):
        raise ValueError('Malformed CVE/PURL disposition inventory')
    return set(rows)


def verify(reviewed, observed):
    unknown = read_rows(observed) - read_rows(reviewed)
    if unknown:
        raise ValueError('Unreviewed observed findings: ' + ', '.join(sorted(unknown)))


if __name__ == '__main__':
    if len(sys.argv) != 1:
        raise SystemExit('Expected disposition text through stdin')
    data = json.load(sys.stdin)
    if set(data) != {'reviewed', 'observed'}:
        raise SystemExit('Expected reviewed and observed disposition text')
    verify(data['reviewed'], data['observed'])
