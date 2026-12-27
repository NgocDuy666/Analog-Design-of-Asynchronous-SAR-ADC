# [Mẫu] Nhật ký đo tụ PDK `tsmc13rf` & Monte Carlo trích $A_C$

- **Ngày đo:** `YYYY-MM-DD`
- **Thư viện / Cell tụ:** `tsmc13rf` / `mimcap` *(hoặc `mimcap_um`)*
- **Testbench Cadence:** `ADC / test_cap_mc`
- **Nhiệt độ / Corner:** `27 °C` / `TT`

---

## 1. Thông số vật lý từ cửa sổ thuộc tính `Q` của PDK

| Tham số | `mimcap` | `mimcap_um` | Ghi chú |
|---|---|---|---|
| $W_{\min}$ (µm) | | | |
| $L_{\min}$ (µm) | | | |
| $C_{\min}$ (fF) | | | |
| Mật độ điện dung ($\text{fF}/\mu\text{m}^2$) | | | |
| Số chân (2 pin / 3 pin) | | | Chân nào nối `top-plate`? |
| Tụ ký sinh đáy ($C_{\text{bot,par}} / C$) | | | % so với tụ chính |

---

## 2. Kết quả chạy Monte Carlo (`Mismatch only`, $N_{\text{run}} = \dots$)

- **Điều kiện đo:** Nguồn AC `1 V` tại $f = 1\text{ MHz}$, công thức $C = \text{imag}(I) / (2\pi f)$.

| Kích thước test ($W \times L$) | $\mu_C$ (fF) | $\sigma_C$ (aF / fF) | $\sigma_C / \mu_C$ (%) | $A_C = \frac{\sigma_C}{\mu_C}\sqrt{\mu_C}$ ($\%\cdot\sqrt{\text{fF}}$) |
|---|---|---|---|---|
| Case 1: | | | | |
| Case 2: | | | | |

---

## 3. Chốt giá trị $C_0$ & $C_{\text{tot}}$ cho SAR ADC 10-bit

- $C_{0,\text{th}}$ (Thermal noise, $P_{\text{th}} \le 0.1 P_q$, $T = 300\text{ K}$): **`0.2545 fF`** ($C_{\text{tot}} \ge 260.59\text{ fF}$)
- $C_{0,\text{mis}} = 18 \cdot 2^{10} \cdot (A_C / 100)^2$: `_____ fF`
- $C_{\min,\text{PDK}}$: `_____ fF`
- **Giá trị chốt:**
  - $C_0 =$ `_____ fF` (`W = ___ µm, L = ___ µm`)
  - $C_{\text{tot}} = 1024 C_0 =$ `_____ pF`
  - Ngân sách $R_{\text{samp,tot,max}}$ tương ứng ($t_{\text{samp}} = 5\text{ ns}$): `_____ Ω`
  - Ngân sách $I_{\text{off,max}}$ ($< 0.1\text{ LSB}_{\text{SE}}$ trong $25\text{ ns}$): `_____ nA`
