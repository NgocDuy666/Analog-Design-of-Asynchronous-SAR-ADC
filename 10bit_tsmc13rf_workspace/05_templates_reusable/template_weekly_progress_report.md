# [Mẫu] Báo cáo tiến độ tuần — 10-bit SAR ADC (`tsmc13rf`)

- **Tuần:** `Tuần ___ (DD/MM/YYYY – DD/MM/YYYY)`
- **Thực hiện:** Nguyễn Ngọc Duy (`106220251 — 22KTMT2`)
- **Người nhận:** Sếp / Thầy hướng dẫn *(đồng bộ Notion Page ADC)*

---

## 1. Công việc đã hoàn thành trong tuần
1. **[Tụ / Switch / Hệ thống]:** Mô tả ngắn gọn việc đã làm + số liệu cụ thể (không ghi chung chung).
2. ...

## 2. Số liệu mô phỏng chính đạt được

| Khối / Testbench | Thông số đo | Mục tiêu | Kết quả đạt được | Trạng thái |
|---|---|---|---|---|
| `test_TG` (`1vlvt`) | `Ron_max` / `I_off (85°C)` | | | |
| `test_bootstrap` | `THD / SFDR @ ~19 MHz` | `> 70 dB` | | |
| `test_cap_mc` (`mimcap`) | $A_C$ / $C_0$ chốt | $\sigma_C/C < 0.737\%$ | | |
| Full 10-bit SAR ADC | `SNDR / ENOB / SFDR` | `~58–60 dB / ~9.5 bit` | | |

## 3. Khó khăn / Vấn đề đang xử lý (Blockers)
- **Vấn đề:** Mô tả triệu chứng + giả thuyết đã thử.
- **Cần xin ý kiến Sếp/Thầy (nếu có):** ...

## 4. Kế hoạch tuần tới
- [ ] Mục tiêu 1 (có tiêu chí hoàn thành đo được)
- [ ] Mục tiêu 2
- [ ] Mục tiêu 3
