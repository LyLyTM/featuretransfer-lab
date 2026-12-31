# featuretransfer-lab

Phân tích census các con số trong abstract arXiv:2612.47529 —
*Feature Transfer Between Glass Reflection Removal and Specular
Highlight Removal With and Without Polarization* (Naoto Nishida; nộp
30/12/2026). Lab này **không chạy hệ gốc**; nó kiểm chứng những gì
suy ra được — và không suy ra được — chỉ từ các con số abstract in
ra, bằng số hữu tỉ chính xác (`Fraction`), thư viện chuẩn thuần.
Mọi kịch bản có giả định đều ghi rõ là giả định.

## Phát hiện chính

- **Kết luận "joint thắng" hay "joint không thắng" phụ thuộc hoàn
  toàn vào cách đếm ngân sách, và cả hai cách đều bảo vệ được**:
  joint ở 30k updates/task tốn 60k total và phục vụ cả hai task;
  cặp specialist 30k/mô hình cũng tốn đúng 60k total để phục vụ cả
  hai task — nên tương phản "chưa khớp" (+0,81 dB glass, +1,62 dB
  highlight) thực ra **đã khớp ngân sách theo cặp-task**. Tương
  phản "đã khớp" 60k total/model (−0,15/+0,07 dB) bắt joint phục
  vụ hai task bằng ngân sách một specialist dùng cho một task;
  cặp specialist tương đương tốn 120k, gấp đôi. Abstract trình bày
  cách đếm thứ hai như phép kiểm soát đúng, nhưng với bài toán
  triển khai "phục vụ cả hai task với ngân sách B", cách đếm thứ
  nhất mới là tương phản liên quan — và ở đó joint thắng rõ
  (MSE ×0,830 glass, ×0,689 highlight).
- **Phần co của khoảng cách là specialist tự cải thiện khi gấp đôi
  updates**: giả định mô hình joint ở hai tương phản là một (30k/task
  = 60k total), specialist 30k→60k tự gain +0,96 dB glass và
  +1,55 dB highlight (MSE ×0,802 và ×0,700). Khoảng cách glass bị
  xóa 118,5% (đổi dấu), highlight 95,7%. Nghĩa là đường cong học
  của specialist ở vùng 30–60k dốc gần bằng toàn bộ lợi thế joint
  — mọi so sánh joint-vs-specialist ở một ngân sách duy nhất đều
  mong manh theo lựa chọn ngân sách.
- **Transfer +5,84 ± 0,51 dB không tái lập được CI**: abstract không
  nói ± là SD hay SE. Nếu SD qua 3 target seed, 95% CI t (df=2) là
  [4,57; 7,11]; nếu SE, [3,65; 8,04] — rộng hơn √3 lần. Và chỉ có
  1 source seed nên phương sai phía nguồn không ước lượng được:
  CI nào cũng chỉ có điều kiện trên đúng encoder nguồn đó. Hiệu
  ứng tự nó lớn (MSE ×0,261 so frozen untrained encoder) nên dấu
  không mong manh; độ lớn chính xác thì có.
- **Reverse transfer +2,14 dB trên 8 scene, 1 seed, 0 SD/CI**:
  để đạt p<0,05 (t ghép cặp df=7), SD theo scene phải dưới
  2,56 dB — abstract không cho biết. Ngay cả sign test cũng cần
  8/8 scene dương (p=0,0078); 7/8 cho p=0,070. Tuyên bố "cả hai
  gain đều vượt đối chứng RGB ở seed chung" không kèm con số nào,
  nên lợi thế polarization có thể nhỏ tùy ý mà vẫn đúng nguyên văn.
- **Reliance lớn hơn benefit hai bậc độ lớn ở highlight**: zeroing
  guidance maps làm validation PSNR sụt 1,96 dB glass (MSE ×1,570)
  và 7,43 dB highlight (MSE ×5,534), trong khi khoảng cách joint
  đã khớp chỉ −0,15/+0,07 dB — tỉ lệ 13,1× và 106,1×. Restorer dựa
  nặng vào encoder maps không suy ra joint training tốt hơn
  specialist; abstract nói đúng điều này, và số liệu ép nó rất chặt.

## Chạy

```bash
python3 benchmark.py        # 6 bảng census
python3 -m unittest -v      # 13 test
```

## English summary

Census analysis of the numbers in the arXiv:2612.47529 abstract
(glass-reflection vs specular-highlight feature transfer). The
"joint training wins / does not win" conclusion flips with compute
accounting: at 30k updates/task the joint model (60k total, both
tasks) beats a specialist pair costing the same 60k total by
+0.81/+1.62 dB, while the per-model-matched contrast (−0.15/+0.07 dB)
charges the joint model half the pair's budget. The +5.84 ± 0.51 dB
transfer gain (3 target seeds, 1 source seed) has no reproducible CI
because the abstract does not say whether ± is SD or SE; the 2.14 dB
reverse gain over 8 scenes prints no SD at all. Exact `Fraction`
arithmetic, standard library only; the original system is not run.
