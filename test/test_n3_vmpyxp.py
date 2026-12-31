"""First N3 conjugate trial for D6AD 001D 38E0, with the simulator at vps0=0.

https://github.com/MangoLambda/xc-dsp-toolbox/blob/168fdb5bdfa47b044ca59e036aa7164e3c58f459/findings/n3/receiver-trials.jsonl
"""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dsp"))
import ceva_asm as asm
from ceva_sim import CevaSim


class N3ConjugateTest(unittest.TestCase):
    def test_vo1_product(self):
        words = asm.enc_va_vmpyxp_conj("vi10", "vi0", "vo1")
        self.assertEqual(words, [0xD6AD, 0x001D, 0x38E0])
        self.assertIn("VA.vmpyxp{8op,conj} vi10[0], vi0[0], vo1[0]", asm.disasm_words(words)[0])
        x = [
            0x80008000, 0x7FFF8000, 0x00030004, 0xFFFDFFFC,
            0xFFFEFFFF, 0x7FFF0001, 0x80010002, 0x00008000,
            0xA0DAEECC, 0x04941030, 0x436B0A2D, 0x149060D4,
            0xA532FE78, 0x7DC0AC92, 0x638FCFDE, 0x2A40FE66,
        ]
        y = [
            0x80008000, 0x00027FFF, 0x7FFF0010, 0xFFFE0003,
            0x7FFEFFFF, 0x30004000, 0xFFFDFFFC, 0x7FFF8001,
            0x5FAB18E8, 0x53024EA1, 0x3CA05146, 0xA852226E,
            0x78E6050C, 0x867F2189, 0x06ACAC16, 0xF51EF863,
        ]
        observed = [
            0x00008000, 0x4000C001, 0xFFFE0001, 0xFFFFFFFF,
            0x0000FFFF, 0x1FFF1800, 0x00020001, 0x3FFF3FFF,
            0xFD2BDAC4, 0xFC280674, 0x12FE1332, 0x23ED05FA,
            0xFEEED516, 0xE8E0B963, 0xE09E125F, 0xFEACFE40,
        ]
        sim = CevaSim(words + asm.enc_nop() * 4 + asm.enc_halt())
        sim.vlbf["vps0"] = 0
        sim.vreg[10] = x.copy()
        sim.vreg[0] = y.copy()
        sim.vreg[12] = [0x12345678] * 16
        sim.vreg[14] = [0xABCDEF01] * 16
        sim.run()
        self.assertEqual(sim.vreg[13], observed)
        self.assertEqual(sim.vreg[10], x)
        self.assertEqual(sim.vreg[0], y)
        self.assertEqual(sim.vreg[12], [0x12345678] * 16)
        self.assertEqual(sim.vreg[14], [0xABCDEF01] * 16)

    def test_register_limits(self):
        self.assertEqual(asm.enc_va_vmpyxp_conj("vi10", "vi11", "vi9"), [0xD6AD, 0x0B19, 0x38E0])
        for args in [
            ("vi10", "vi0", "vo1", False),
            ("vi0", "vi10", "vo1", True),
            ("vi10", "vi0", "vo0", True),
            ("vi10", "vi0", "vo2", True),
        ]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                asm.enc_va_vmpyxp(*args)


if __name__ == "__main__":
    unittest.main()
