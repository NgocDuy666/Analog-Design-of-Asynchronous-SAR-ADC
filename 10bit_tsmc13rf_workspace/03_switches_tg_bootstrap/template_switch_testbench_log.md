# [Mẫu] Nhật ký đo Testbench Công tắc (TG & Bootstrapped NMOS)

- **Ngày đo:** `YYYY-MM-DD`
- **Testbench Cadence:** `ADC / test_TG` hoặc `ADC / test_bootstrap`
- **PDK / Corner / $V_{DD}$:** `tsmc13rf` / `TT` / `1.0 V`

---

## 1. Nhật ký quét Transmission Gate (`test_TG`)

**Thiết bị sử dụng:** NMOS = `nmos1vlvt`, PMOS = `pmos1vlvt`, $L = 130\text{ nm}$, Bulk: NMOS $\to$ `gnd`, PMOS $\to$ `vdd`.

| Run ID | `W_unit` | NMOS (`nf`, `m`, `W_tot`) | PMOS (`nf`, `m`, `W_tot`) | `Beta_ratio` (OP @ `0.5V`) | `reg_N / reg_P` | `Ron_max` ($\Omega$) | `Ron_ripple` ($\Omega$) | `I_off` @ `27 °C` (nA) | `I_off` @ `85 °C` (nA) | Đạt / Ghi chú |
|---|---|---|---|---|---|---|---|---|---|---|
| `TG-01` | `1u` | `nf=_, m=_` | `nf=_, m=_` | | | | | | | |
| `TG-02` | | | | | | | | | | |

---

## 2. Nhật ký đo Bootstrapped NMOS cho công tắc `Vin` (`test_bootstrap`)

- **Kiến trúc:** Abo (1999, Fig. 5.5) / Gylling (2015, Fig. 4.5) / `3_3_BootstrappedSwitch_mono.png`
- **Tham số chính:** $W_S / L_S =$ `___ / 130n`, $C_B =$ `___ fF / pF`, tải thử nghiệm $C_{\text{load}} =$ `___ pF`.

| Chỉ tiêu kiểm tra | Mục tiêu (10-bit @ 40 MS/s) | Giá trị đo được | Pass / Fail |
|---|---|---|---|
| $V_G - V_{\text{in}}$ trong pha Sample | $\approx 1.0\text{ V}$ (phẳng theo $V_{\text{in}}$) | | |
| Độ tin cậy $\max(\|V_{gs}\|, \|V_{gd}\|, \|V_{ds}\|)$ mọi MOSFET | $\le 1.0\text{ V}$ (hoặc trong giới hạn PDK) | | |
| $R_{\text{on,max}}$ trên dải $V_{\text{in}} \in [0, 1\text{ V}]$ | $\le R_{\text{samp,budget}}$ | | |
| `I_off` pha Hold @ `27 °C` / `85 °C` | $< I_{\text{off,max}}$ | | |
| Coherent FFT THD / SFDR @ $f_{\text{in}} \approx 19\text{ MHz}$ | $> 70\text{ dB}$ (dư biên 10-bit) | | |

---

## 3. Ảnh chụp / File xuất đính kèm
- Đường dẫn CSV / ảnh waveform (nếu có): `...`
- Nhận xét & quyết định chốt sizing: `...`
