import unittest
from fractions import Fraction as F

import featuretransfer_lab as lab


class TestGaps(unittest.TestCase):
    def test_specialist_gain_glass(self):
        self.assertEqual(lab.specialist_gain_from_doubling("glass"), F(96, 100))

    def test_specialist_gain_highlight(self):
        self.assertEqual(lab.specialist_gain_from_doubling("highlight"), F(155, 100))

    def test_shrinkage_glass_overshoots(self):
        # 0.96/0.81 > 1: khoảng cách đổi dấu khi khớp total updates
        self.assertEqual(lab.gap_shrinkage("glass"), F(96, 81))
        self.assertGreater(lab.gap_shrinkage("glass"), 1)

    def test_shrinkage_highlight(self):
        self.assertEqual(lab.gap_shrinkage("highlight"), F(155, 162))

    def test_mse_ratios(self):
        self.assertAlmostEqual(lab.mse_ratio(F(81, 100)), 0.8299, places=3)
        self.assertAlmostEqual(lab.mse_ratio(F(162, 100)), 0.6887, places=3)
        self.assertAlmostEqual(lab.mse_ratio(F(-15, 100)), 1.0351, places=3)
        self.assertAlmostEqual(lab.mse_ratio(F(7, 100)), 0.9840, places=3)


class TestAccounting(unittest.TestCase):
    def test_pair_matched(self):
        a = lab.compute_accounting()
        self.assertEqual(a["joint_total_k"], a["specialist_pair_30k_each_k"])
        self.assertEqual(a["specialist_pair_60k_each_k"], 2 * a["joint_total_k"])


class TestTransfer(unittest.TestCase):
    def test_ci_if_sd(self):
        lo, hi = lab.transfer_ci_if_pm_is_sd()
        self.assertAlmostEqual(lo, 4.573, places=2)
        self.assertAlmostEqual(hi, 7.107, places=2)

    def test_ci_if_se_wider(self):
        lo_sd, hi_sd = lab.transfer_ci_if_pm_is_sd()
        lo_se, hi_se = lab.transfer_ci_if_pm_is_se()
        self.assertLess(lo_se, lo_sd)
        self.assertGreater(hi_se, hi_sd)
        self.assertAlmostEqual(lo_se, 3.645, places=2)
        self.assertAlmostEqual(hi_se, 8.035, places=2)

    def test_transfer_mse(self):
        self.assertAlmostEqual(lab.mse_ratio(lab.TRANSFER_MEAN), 0.2606, places=3)


class TestReverse(unittest.TestCase):
    def test_max_sd(self):
        self.assertAlmostEqual(lab.reverse_max_sd_for_significance(), 2.559, places=2)

    def test_sign_test(self):
        self.assertAlmostEqual(lab.sign_test_p(8), 0.0078125)
        self.assertGreater(lab.sign_test_p(7), 0.05)  # 7/8 chưa đủ p<0.05


class TestZeroing(unittest.TestCase):
    def test_zeroing_mse(self):
        self.assertAlmostEqual(lab.mse_ratio(lab.ZEROING["glass"]), 1.570, places=2)
        self.assertAlmostEqual(lab.mse_ratio(lab.ZEROING["highlight"]), 5.534, places=2)

    def test_reliance_vs_benefit(self):
        self.assertEqual(lab.zeroing_vs_matched_gap("highlight"), F(743, 7))
        self.assertEqual(lab.zeroing_vs_matched_gap("glass"), F(196, 15))


if __name__ == "__main__":
    unittest.main()
