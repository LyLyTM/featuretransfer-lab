"""Census các con số trong abstract arXiv:2612.47529.

Paper: Feature Transfer Between Glass Reflection Removal and Specular
Highlight Removal With and Without Polarization (Naoto Nishida, nộp
30/12/2026). Lab không chạy hệ gốc; chỉ suy ra những gì các con số
abstract in ra ép buộc được, bằng Fraction chính xác. Mọi giả định
(t-distribution, cách đếm updates) ghi rõ.
"""
from fractions import Fraction as F
import math

# --- Số liệu abstract (dB PSNR, joint trừ specialist) ---
GAP_UNMATCHED = {"glass": F(81, 100), "highlight": F(162, 100)}   # 30k updates/task
GAP_MATCHED = {"glass": F(-15, 100), "highlight": F(7, 100)}      # 60k total/model
TRANSFER_MEAN = F(584, 100)      # glass->highlight, polarization, frozen encoder
TRANSFER_PM = F(51, 100)         # "+/- 0.51", abstract không nói SD hay SE
TRANSFER_TARGET_SEEDS = 3
TRANSFER_SOURCE_SEEDS = 1
REVERSE_DB = F(214, 100)         # highlight->glass, full-image
REVERSE_SCENES = 8
REVERSE_SEEDS = 1
ZEROING = {"glass": F(-196, 100), "highlight": F(-743, 100)}  # validation PSNR

T95_DF2 = 4.303   # t_{0.975, 2}
T95_DF7 = 2.365   # t_{0.975, 7}


def mse_ratio(db):
    """Tỉ số MSE ứng với chênh lệch PSNR db (dương = MSE nhỏ hơn)."""
    return 10 ** (-float(db) / 10)


def specialist_gain_from_doubling(task):
    """Specialist cải thiện bao nhiêu khi 30k -> 60k updates.

    Giả định: mô hình joint ở hai tương phản là cùng một mô hình
    (30k/task = 60k total), nên phần co của khoảng cách là phần
    specialist tự cải thiện khi gấp đôi updates.
    """
    return GAP_UNMATCHED[task] - GAP_MATCHED[task]


def gap_shrinkage(task):
    """Phần khoảng cách ban đầu bị xóa khi khớp total updates."""
    return specialist_gain_from_doubling(task) / GAP_UNMATCHED[task]


def compute_accounting():
    """Hai cách đếm ngân sách cho hai kết luận ngược nhau.

    Joint 30k/task = 60k total phục vụ cả hai task. Specialist 30k
    mỗi mô hình: cặp specialist cũng tốn 60k total để phục vụ cả
    hai task -> tương phản 'unmatched' thực ra khớp ngân sách
    theo cặp-task. Tương phản 'matched' 60k/model bắt joint phục
    vụ hai task bằng ngân sách một specialist dùng cho một task;
    cặp specialist tương đương tốn 120k.
    """
    return {
        "joint_total_k": 60,
        "specialist_pair_30k_each_k": 60,
        "specialist_pair_60k_each_k": 120,
        "gap_pair_matched": dict(GAP_UNMATCHED),
        "gap_per_model_matched": dict(GAP_MATCHED),
    }


def transfer_ci_if_pm_is_sd():
    """95% CI cho transfer nếu +/-0.51 là SD qua 3 target seed."""
    se = float(TRANSFER_PM) / math.sqrt(TRANSFER_TARGET_SEEDS)
    half = T95_DF2 * se
    return (float(TRANSFER_MEAN) - half, float(TRANSFER_MEAN) + half)


def transfer_ci_if_pm_is_se():
    """95% CI nếu +/-0.51 đã là SE (SD hàm ý 0.51*sqrt(3))."""
    half = T95_DF2 * float(TRANSFER_PM)
    return (float(TRANSFER_MEAN) - half, float(TRANSFER_MEAN) + half)


def reverse_max_sd_for_significance():
    """SD theo scene lớn nhất để mean 2.14 dB / 8 scene đạt p<0.05.

    t = mean / (sd/sqrt(8)) > t_{0.975,7}. Abstract không in SD
    hay CI, nên ý nghĩa thống kê của reverse transfer không suy
    ra được; đây là ngưỡng SD phải nằm dưới.
    """
    return float(REVERSE_DB) * math.sqrt(REVERSE_SCENES) / T95_DF7


def sign_test_p(k_positive, n=REVERSE_SCENES):
    """p hai phía exact cho k/n scene dương (nếu biết dấu từng scene)."""
    from math import comb
    tail = sum(comb(n, i) for i in range(k_positive, n + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def zeroing_vs_matched_gap(task):
    """Độ sụt khi zeroing guidance maps so khoảng cách joint đã khớp.

    Reliance (restorer dựa vào encoder maps) lớn hơn benefit
    (joint hơn specialist) bao nhiêu lần, theo dB.
    """
    return abs(ZEROING[task]) / abs(GAP_MATCHED[task])
