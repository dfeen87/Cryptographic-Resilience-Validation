import unittest

from contract import HERE, validate


class Ledger(unittest.TestCase):
    def test_inventory(self):
        data = (HERE / "matrix.psv").read_bytes()
        self.assertEqual(len(validate(data)), 45)
        for bad in (data + data.splitlines(True)[1], data.split(b"CRV-LAW-011|")[0],
                    data.replace(b"unknown", b"satisfied"),
                    data.replace(b"|H1|", b"|H8|"),
                    data.replace(b"|H1|", b"|CRV-DEF-001|"),
                    data.replace(b"causal", b"arbitrary")):
            with self.assertRaises(ValueError):
                validate(bad)
