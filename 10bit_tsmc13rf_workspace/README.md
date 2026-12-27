# 10-bit Asynchronous SAR ADC (`tsmc13rf`) — Workspace Archive

> **Sinh viên / Kỹ sư:** Nguyễn Ngọc Duy (`106220251 — 22KTMT2`, LAT Semiconductor)  
> **Mục tiêu:** Nâng cấp mạch SAR ADC bất đồng bộ từ **8-bit behavioral** (ideal cap + ideal switch) lên **10-bit transistor/PDK-level** trên công nghệ **TSMC 0.13 µm RF CMOS (`tsmc13rf`)** (`VDD = 1.0 V`, `Vcm = 0.5 V`, `fs = 40 MS/s`, `Ts = 25 ns`).  
> **Notion đồng bộ:** [Page ADC (Notion)](https://app.notion.com/p/3cd3515c2906803a8e65f8a7a1bb0c66?pvs=204) (Section 0 Roadmap & Section 7 `7.1–7.4`).

---

## 1. Cấu trúc thư mục

```text
10bit_tsmc13rf_workspace/
├── README.md                                  # Trang chủ (file này): tổng quan, tiến độ & mục lục
├── 01_specs_and_roadmap/
│   └── 10bit_specs_and_checklist.md           # Ngân sách thông số 10-bit (Noise, Mismatch, Settling, Leakage) & Checklist
├── 02_capacitor_c0/
│   ├── pdk_cap_and_c0_summary.md              # Phân loại tụ tsmc13rf (mimcap vs moscap), quy trình chọn C0 & công thức LaTeX
│   └── template_c0_mc_measurement_log.md      # [Mẫu] Ghi kết quả đo 1-cap PDK & Monte Carlo trích A_C
├── 03_switches_tg_bootstrap/
│   ├── tg_sizing_summary_and_adexl_guide.md   # Tổng hợp test_TG (1v vs 1vlvt), quy đổi W_unit/nf/m, công thức ADE XL & Bulk
│   ├── bootstrap_vs_tg_architecture_plan.md   # Quy hoạch Switch CDAC (Bootstrap cho Vin, TG cho Vref/Vcm) trích 3 thesis
│   └── template_switch_testbench_log.md       # [Mẫu] Ghi log đo Ron, Beta_ratio, I_off (27°C/85°C) & THD Bootstrap
├── 04_debug_and_mentoring/
│   ├── active_bugs_and_debug_plan.md          # Bug đang mở (WP tăng -> Vout xấu) & kế hoạch đo iprobe Ideal vs TG
│   ├── advisor_feedback_log.md                # Tổng hợp góp ý của Sếp (iprobe dòng rò) & Thầy (dùng m/nf thay W lớn)
│   └── template_debug_session_log.md          # [Mẫu] Nhật ký từng phiên debug mạch
└── 05_templates_reusable/
    └── template_weekly_progress_report.md     # [Mẫu] Báo cáo tiến độ tuần gửi Sếp / Thầy / sync Notion
```

---

## 2. Trạng thái hiện tại (Snapshot)

| Hạng mục | Trạng thái | Kết quả chính đã đạt được | Bước tiếp theo |
|---|---|---|---|
| **Nghiên cứu $C_0$ & tụ PDK** | Xong lý thuyết / Chờ đo PDK | Đã phân loại tụ `tsmc13rf` (`mimcap`/`mimcap_um` vs `moscap`), chốt công thức Thermal noise + Harpe DNL mismatch + chứng minh từng bước; đã sync Notion Sec. 7.1–7.3 | Chạy test 1 tụ `mimcap` & Monte Carlo để lấy $C_{\min}$ và $A_C$ thực tế của `tsmc13rf` |
| **Testbench `ADC/test_TG` (ADE XL)** | Đã đo xong 2 họ thiết bị | `nmos1v/pmos1v`: vùng subthreshold (`region=3`), $R_{\text{on,max}} = 4.63\text{ k}\Omega$ (`WN=1u, WP=4u`). Chuyển sang **`nmos1vlvt/pmos1vlvt`**: $R_{\text{on,max}} = 446\;\Omega$ (`WP=10u, Beta_ratio ≈ 1`) | Chuyển sang tham số hóa bằng `W_unit`, `nf`, `m`; đo `I_off` ở `27 °C` & `85 °C` |
| **Tích hợp TG vào CDAC** | Đang debug | Thay switch `Vin` bằng switch lý tưởng thì mạch chạy ổn hơn hẳn (xác nhận `Vin` cần **Bootstrapped NMOS**). Tuy nhiên **tăng `WP` của các TG trong CDAC làm `Vout` xấu dần** | Chạy test `iprobe` so sánh Ideal vs TG (4 vị trí vàng) để khoanh vùng lỗi (3 TG top-plate vs Switch NW vs Bulk/clock) |
| **Bootstrapped NMOS cho `Vin`** | Đã tổng hợp tài liệu | Đã đọc & tóm tắt 3 luận văn (Abo 1999, Kumar 2023, Gylling & Olsson 2015) + đối chiếu schematic `cadence_45nm/3_3_BootstrappedSwitch_mono.png` | Dựng testbench Bootstrapped NMOS trên `tsmc13rf` (`VDD = 1.0 V`) & kiểm tra độ tin cậy $V_{gs}/V_{gd}/V_{ds} \le 1.0\text{ V}$ |
| **Nâng cấp 8-bit $\to$ 10-bit** | Chờ xong tụ + switch | Đã chốt ngân sách `1024 C0`, settling & leakage cho 10-bit 40 MS/s | Cập nhật CDAC/SAR Logic/Register/IdealDAC lên 10-bit và đo FFT (SNDR/ENOB/SFDR) |

---

## 3. Liên kết tài liệu nghiên cứu sâu đã có trong repo

Các tài liệu phân tích chi tiết (giữ nguyên vị trí gốc để tránh phá vỡ liên kết cũ):

1. **Thiết kế tụ $C_0$ & nhiễu / mismatch:**
   - [c0_sizing_literature_review.md](../reports/design_plan/c0_sizing_literature_review.md) — Tổng quan tài liệu chọn $C_0$ theo 6 kiến trúc CDAC và 5 tiêu chí.
   - [notes_sar_mit_capacitor_and_noise.md](../reports/design_plan/notes_sar_mit_capacitor_and_noise.md) — Phân tích `SAR-MIT.pdf` (Sec. 2.7 Device Noise, layout tụ).
   - [notes_dnl_mismatch_proof_binary_cdac.md](../reports/design_plan/notes_dnl_mismatch_proof_binary_cdac.md) — Chứng minh từ đầu công thức $\sigma_{\text{DNL,max}}$ cho binary-weighted DAC (đơn cực & vi sai) + Pelgrom.
   - [notes_cdac_bit_cycling_8bit.md](../reports/design_plan/notes_cdac_bit_cycling_8bit.md) — Phân tích bảo toàn điện tích & bit-cycling của CDAC 8-bit nền tảng.
2. **Thiết kế công tắc (TG & Bootstrapped):**
   - [notes_transmission_gate_sizing_research.md](../reports/design_plan/notes_transmission_gate_sizing_research.md) — Nghiên cứu size 2 transistor cho TG (`Razavi 2e`, `SAR-MIT`, `Kardonik 2013`, `SAR.pdf`).
   - [summary_3_theses_switches_and_sar_adc.md](../references/Additional/summary_3_theses_switches_and_sar_adc.md) — Tóm tắt đầy đủ 3 luận văn (Abo 1999, Kumar 2023, Gylling & Olsson 2015) có trích dẫn trang/hình/bảng.
3. **Schematic tham chiếu 45 nm (repo gốc):**
   - CDAC: [3_0_DAC_mono.png](../cadence_45nm/Circuit_Schematics/3_0_DAC_mono.png)
   - Switch Network: [3_1_SwitchNW_mono.png](../cadence_45nm/Circuit_Schematics/3_1_SwitchNW_mono.png)
   - TG Switch: [3_2_TGswitch_mono.png](../cadence_45nm/Circuit_Schematics/3_2_TGswitch_mono.png)
   - Bootstrapped Switch: [3_3_BootstrappedSwitch_mono.png](../cadence_45nm/Circuit_Schematics/3_3_BootstrappedSwitch_mono.png)
