from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from contract import ACTIVE_PINS, HERE, MATH, PINS, ROOT, validate, verify_pins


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

    def test_integrated_pins_reject_altered_bytes(self):
        self.assertNotEqual(PINS[MATH], ACTIVE_PINS[MATH])
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in ACTIVE_PINS:
                dest = root / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes((ROOT / path).read_bytes())
            verify_pins(root)
            for path in ACTIVE_PINS:
                dest = root / path
                original = dest.read_bytes()
                dest.write_bytes(original + b"\n")
                with self.assertRaisesRegex(ValueError, path.replace(".", r"\.")):
                    verify_pins(root)
                dest.write_bytes(original)
            verify_pins(root)
