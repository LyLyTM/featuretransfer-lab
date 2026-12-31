"""In 6 bảng census từ abstract arXiv:2612.47529."""
from fractions import Fraction as F

import featuretransfer_lab as lab


def main():
    print("== 1. Khoảng cách joint-specialist (dB) và tỉ số MSE ==")
    for task in ("glass", "highlight"):
        u, m = lab.GAP_UNMATCHED[task], lab.GAP_MATCHED[task]
        print(f"{task}: 30k/task {float(u):+.2f} dB (MSE x{lab.mse_ratio(u):.3f})"
              f" -> matched 60k total {float(m):+.2f} dB (MSE x{lab.mse_ratio(m):.3f})")

    print("\n== 2. Specialist tự cải thiện khi gấp đôi updates ==")
    for task in ("glass", "highlight"):
        g = lab.specialist_gain_from_doubling(task)
        print(f"{task}: +{float(g):.2f} dB (MSE x{lab.mse_ratio(g):.3f}),"
              f" xóa {float(lab.gap_shrinkage(task)) * 100:.1f}% khoảng cách ban đầu")

    print("\n== 3. Hai cách đếm ngân sách ==")
    a = lab.compute_accounting()
    print(f"joint phục vụ 2 task: {a['joint_total_k']}k total; "
          f"cặp specialist 30k/mô hình: {a['specialist_pair_30k_each_k']}k; "
          f"cặp 60k/mô hình: {a['specialist_pair_60k_each_k']}k")

    print("\n== 4. Transfer 5.84 +/- 0.51 dB, 3 target seed, 1 source seed ==")
    print(f"nếu +/- là SD: 95% CI [{lab.transfer_ci_if_pm_is_sd()[0]:.2f}, "
          f"{lab.transfer_ci_if_pm_is_sd()[1]:.2f}]")
    print(f"nếu +/- là SE: 95% CI [{lab.transfer_ci_if_pm_is_se()[0]:.2f}, "
          f"{lab.transfer_ci_if_pm_is_se()[1]:.2f}]")
    print(f"MSE x{lab.mse_ratio(lab.TRANSFER_MEAN):.3f} so frozen untrained encoder")

    print("\n== 5. Reverse transfer 2.14 dB, 8 scene, 1 seed, 0 SD/CI ==")
    print(f"SD/scene phải < {lab.reverse_max_sd_for_significance():.2f} dB mới p<0.05 (t, df=7)")
    print(f"sign test: 8/8 dương p={lab.sign_test_p(8):.4f}; 7/8 p={lab.sign_test_p(7):.4f}")

    print("\n== 6. Zeroing guidance maps: reliance vs benefit ==")
    for task in ("glass", "highlight"):
        z = lab.ZEROING[task]
        print(f"{task}: {float(z):+.2f} dB (MSE x{lab.mse_ratio(z):.3f}), "
              f"gấp {float(lab.zeroing_vs_matched_gap(task)):.1f}x |khoảng cách đã khớp|")


if __name__ == "__main__":
    main()
