# Tổng hợp thiết kế Transmission Gate (`tsmc13rf`) & Hướng dẫn ADE XL

> **Tài liệu lý thuyết nền:** [notes_transmission_gate_sizing_research.md](../../reports/design_plan/notes_transmission_gate_sizing_research.md)

---

## 1. Kết quả đo thực tế trên `ADC / test_TG` (Measured in Cadence)

**Cấu hình testbench `test_TG`:**
- Cell `I0 (TG)`: `M0` = NMOS (`WN / 130n`), `M1` = PMOS (`WP / 130n`).
- Nguồn DC: `V0 = vin` (quét `0` $\to$ `1 V`), `V4 = vin + 5m` ($\Delta V_{DS} = 5\text{ mV}$ để giữ vùng triode tuyến tính), `V1 = 1 V` (chân `C`), `V3 = 0 V` (chân `CB`).
- **Quy tắc nối Bulk (Bắt buộc cho TG hai chiều):**
  - **NMOS `B` $\to$ `gnd` (`0 V`)**
  - **PMOS `B` $\to$ `vdd` (`1.0 V`)**
  - *Không bao giờ nối `B` vào `S` trong TG*, vì dòng tín hiệu đi hai chiều làm diode B–D phân cực thuận khi đổi chiều điện áp, gây kẹp áp / latch-up và tăng mạnh tụ ký sinh N-well.

### So sánh 2 họ thiết bị `tsmc13rf` tại $V_{DD} = 1.0\text{ V}$

| Chỉ tiêu | `nmos1v + pmos1v` (Regular $V_{th}$) | `nmos1vlvt + pmos1vlvt` (Low $V_{th}$) | Ghi chú / Nguồn |
|---|---|---|---|
| Vùng hoạt động tại `vin = 0.5 V` | **`region = 3` (Subthreshold!)** | Triode / mạnh hơn hẳn | `cadence_op_sweep_data.csv` (1v) |
| $V_{thn} + \|V_{thp}\|$ tại `vin = 0.5 V` | $527.19 + 506.56 = \mathbf{1033.75\text{ mV}} > V_{DD}$ | $< V_{DD}$ (không còn vùng chết) | $V_{th}$ quá cao với $V_{DD} = 1\text{ V}$ |
| $R_{\text{on,max}}$ đo được | **$4.6285\text{ k}\Omega$** (`WN=1u, WP=4u`) | **$446\;\Omega$** (`WP=10u, Beta_ratio ≈ 1`) | Giảm **>10×** (xem ảnh plot `test_TG`) |
| $R_{\text{on}}$ tại biên (xấp xỉ từ đồ thị) | $\sim 600\;\Omega$ (`0 V` & `1 V`) | $\sim 230\;\Omega$ (`0 V`), $\sim 185\;\Omega$ (`1 V`), đỉnh `446 Ω` quanh `0.45 V` | Đọc trực quan (visual approx.) |
| Tỷ số cân bằng `betaeff` (`WP/WN`) | $\approx 4.18$ (tại `vin = 0.5 V`) | Phụ thuộc `WN` (đang quét) | $R_{\text{on}}$ đối xứng hơn |
| Cảnh báo nhầm lẫn đã gặp | — | **Tránh nhầm `pmos1vhvt`** (`Beta_ratio = 208`, `Ron = 2.1 kΩ`) | `hvt` có $\|V_{thp}\|$ lớn hơn, phải dùng cặp cùng `1vlvt` |

---

## 2. Công thức lý thuyết & Bảng biểu thức ADE XL (`ADC:test_TG:1`)

### Ý nghĩa `Beta_ratio` và $C_{ox,n}$ vs $C_{ox,p}$
Trong mô hình BSIM 0.13 µm, $C_{ox,n}$ và $C_{ox,p}$ **không hoàn toàn bằng nhau** (do poly-depletion, hiệu ứng lượng tử và tham số fit `toxe`). Tuy nhiên tham số operating point `betaeff` của Spectre đã gộp sẵn $\mu_{\text{eff}} C_{ox,\text{eff}} (W/L)$:

$$\text{Beta\_ratio} = \frac{\beta_{\text{eff},N}}{\beta_{\text{eff},P}} = \frac{\mu_{n,\text{eff}} C_{ox,n} (W/L)_N}{\mu_{p,\text{eff}} C_{ox,p} (W/L)_P} \approx 1$$

Khi điều chỉnh `WP/WN` để `Beta_ratio ≈ 1`, ta tự động cân bằng được độ dẫn $k'_n (W/L)_N = k'_p (W/L)_P$ mà không cần giả sử $C_{ox,n} = C_{ox,p}$.

### Cheat Sheet biểu thức ADE XL (Copy trực tiếp)

| Tên Output | Loại | Biểu thức ADE XL / Calculator | Mục đích |
|---|---|---|---|
| `Ron` | Wave (DC sweep) | `abs(VS("/vout") - VS("/vin")) / abs(IS("/V4/PLUS"))` | Vẽ đường cong $R_{\text{on}}(V_{\text{in}})$ từ `0` $\to$ `1 V` |
| `Ron_max` | Scalar | `ymax(abs(VS("/vout") - VS("/vin")) / abs(IS("/V4/PLUS")))` | Tìm đỉnh $R_{\text{on}}$ xấu nhất |
| `Ron_ripple` | Scalar | `ymax(Ron) - ymin(Ron)` | Đánh giá độ phẳng $R_{\text{on}}$ |
| `Beta_ratio` | Scalar (OP) | `OP("/I0/M0" "betaeff") / OP("/I0/M1" "betaeff")` | Kiểm tra độ cân bằng N/P ($\approx 1$) |
| `kn_kp_ratio` | Scalar (OP) | `(OP("/I0/M0" "betaeff") / OP("/I0/M1" "betaeff")) * (VAR("WP") / VAR("WN"))` | Tỷ số $k'_n / k'_p$ thực tế tại điểm OP |
| `reg_N` / `reg_P` | Scalar (OP) | `OP("/I0/M0" "region")` / `OP("/I0/M1" "region")` | Kiểm tra vùng: `1` = Triode, `2` = Sat, `3` = Subthreshold |
| `Vth_sum` | Scalar (OP) | `abs(OP("/I0/M0" "vth")) + abs(OP("/I0/M1" "vth"))` | Kiểm tra vùng chết ($< V_{DD}$ mới không bị subthreshold) |
| `I_off` | Wave / Scalar | `abs(IS("/V4/PLUS"))` (khi `C=0 V`, `CB=1 V`, `V0=0 V`, `V4=1 V`) | Đo dòng rò tắt ở **`27 °C` và `85 °C`** |
| `V_droop_est` | Scalar (Tran) | `integ(clip(IT("/IPRB0/PLUS") t_start t_end)) / C_tot` | Tính sụt áp tích phân $\Delta V = \frac{1}{C_{\text{tot}}}\int I_{\text{leak}} dt$ |

> **Lưu ý Cadence:** Phải bật `Outputs -> Save All -> Select device currents = all` (và lưu `OP` parameters) để `IS(...)` và `OP(...)` không bị `eval err`.

---

## 3. Quy tắc chia `W_unit`, `nf` (fingers) và `m` (multiplier) (Theo góp ý của Thầy)

**Vì sao không đặt `W` đơn quá lớn (ví dụ `W = 10u`, `nf = 1`, `m = 1`)?**
1. Mô hình BSIM phân vùng theo `binning` ($W_{\min} \dots W_{\max}$): vượt quá bin chuẩn dễ giảm độ chính xác trích xuất ký sinh.
2. Điện trở cổng $R_g \propto W/L$ tăng tuyến tính làm chậm cạnh xung điều khiển.
3. Dùng **multi-finger (`nf`)** chia chung vùng khuếch tán S/D giúp **giảm gần một nửa tụ tiếp giáp $C_{jd}$** so với đặt `m` rời.

### Đề xuất quy đổi cho `WN_tot = 10 µm`, `WP_tot = 5 µm` ($L = 130\text{ nm}$)

| Phương án | `W_unit` | NMOS (`10 µm`) | PMOS (`5 µm`) | Ưu / Nhược điểm |
|---|---|---|---|---|
| **Phương án 1 (Đề xuất cho Sweep `m`)** | `1 µm` | `W = 1u`, `m = 10` (hoặc `nf = 2, m = 5`) | `W = 1u`, `m = 5` (hoặc `nf = 5, m = 1`) | Rất dễ quét tỷ lệ nguyên `m` và áp dụng **binary down-sizing** trong mảng CDAC |
| **Phương án 2 (Gọn layout)** | `2.5 µm` | `W = 2.5u`, `m = 4` (hoặc `nf = 4, m = 1`) | `W = 2.5u`, `m = 2` (hoặc `nf = 2, m = 1`) | Ít finger, gọn hơn; cần kiểm tra `W = 2.5u` nằm trong bin hợp lệ của `tsmc13rf` |

> **Thực tế trong CDAC:** Không nên dùng một cỡ TG lớn (`WN = 10u`) cho toàn bộ 91 công tắc trong CDAC! Xem file [bootstrap_vs_tg_architecture_plan.md](./bootstrap_vs_tg_architecture_plan.md) về chiến lược phân tầng kích thước công tắc.
