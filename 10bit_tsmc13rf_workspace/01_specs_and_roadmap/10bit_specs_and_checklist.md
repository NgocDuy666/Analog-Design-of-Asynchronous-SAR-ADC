# Spec mục tiêu & Checklist 10-bit SAR ADC (`tsmc13rf`)

## 1. Giả thiết hệ thống & Ngân sách tính toán (Derived — đã kiểm chứng Python)

**Giả thiết mạch:**
- Công nghệ: `tsmc13rf` (TSMC 0.13 µm RF CMOS), $V_{DD} = 1.0\text{ V}$, $V_{cm} = 0.5\text{ V}$, $T = 300\text{ K}$ ($k_B = 1.380649 \times 10^{-23}\text{ J/K}$).
- Độ phân giải: $N = 10\text{ bit}$, kiến trúc **fully differential binary-weighted bottom-plate sampling CDAC** ($C_{\text{tot}} = 2^{10} C_0 = 1024 C_0$ mỗi nhánh).
- Toàn thang: $V_{\text{FS,diff}} = 2 V_{DD} = 2.0\text{ V}_{\text{pp,diff}}$ (đơn cực mỗi nhánh $V_{\text{FS,SE}} = 1.0\text{ V}$).
- Tốc độ lấy mẫu: $f_s = 40\text{ MS/s} \implies T_s = 25\text{ ns}$; giả sử thời gian lấy mẫu $t_{\text{samp}} = 5\text{ ns}$ (20% $T_s$), thời gian giữ/chuyển đổi tối đa $T_{\text{hold}} \approx 25\text{ ns}$.

| Thông số | Công thức | Giá trị mục tiêu (10-bit) | Ghi chú |
|---|---|---|---|
| $\text{LSB}_{\text{diff}}$ | $V_{\text{FS,diff}} / 2^{10}$ | **$1.9531\text{ mV}$** | $2.0\text{ V} / 1024$ |
| $\text{LSB}_{\text{SE}}$ | $V_{DD} / 2^{10}$ | **$976.56\;\mu\text{V}$** | $1.0\text{ V} / 1024$ |
| $P_q$ (vi sai) | $\text{LSB}_{\text{diff}}^2 / 12$ | **$3.1789 \times 10^{-7}\text{ V}^2$** | $\text{SQNR}_{\text{ideal}} = 61.96\text{ dB}$ |
| $C_{\text{tot,min}}$ (Thermal noise) | $P_{\text{th,diff}} = \frac{2k_B T}{C_{\text{tot}}} \le 0.1 P_q$ | **$\ge 260.59\text{ fF}$** | $\implies C_0 \ge 0.2545\text{ fF}$ (chưa tính nhiễu comparator) |
| $\sigma_C / C$ tối đa (Mismatch) | $3\sigma_{\text{DNL,diff}} < 0.5\text{ LSB} \implies \frac{\sigma_C}{C} < \frac{\sqrt{2}}{6 \cdot 2^{N/2}}$ | **$< 0.7366\%$** | Binary-weighted vi sai (Harpe 2011) |
| $C_0$ theo Pelgrom | $C_0 > 18 \cdot 2^N \cdot A_C^2$ | Phụ thuộc $A_C$ của `tsmc13rf` | Cần đo Monte Carlo `mimcap` để lấy $A_C$ |
| Hệ số settling ($< 0.5\text{ LSB}$) | $k = (N+1)\ln 2 = 11\ln 2$ | **$7.6246$** | $e^{-t_{\text{samp}}/\tau} < 2^{-(N+1)}$ |

### Ngân sách $R_{\text{on}}$ và dòng rò $I_{\text{off}}$ theo $C_{\text{tot}}$ giả định

| $C_{\text{tot}}$ (mỗi nhánh) | $C_0 = C_{\text{tot}}/1024$ | $R_{\text{samp,tot,max}}$ ($t_{\text{samp}} = 5\text{ ns}$) | $I_{\text{off,max}}$ (droop $< 0.1\text{ LSB}_{\text{SE}} = 97.66\;\mu\text{V}$ trong $25\text{ ns}$) |
|---|---|---|---|
| **$1\text{ pF}$** | $\approx 0.98\text{ fF}$ | **$\le 655.77\;\Omega$** | **$< 3.91\text{ nA}$** |
| **$2\text{ pF}$** | $\approx 1.95\text{ fF}$ | **$\le 327.89\;\Omega$** | **$< 7.81\text{ nA}$** |
| **$4\text{ pF}$** | $\approx 3.91\text{ fF}$ | **$\le 163.94\;\Omega$** | **$< 15.63\text{ nA}$** |

> **Lưu ý mạch bottom-plate sampling:** Khi lấy mẫu, dòng nạp đi qua **2 công tắc nối tiếp** (công tắc đầu vào `Vin` + công tắc top-plate nối `Vcm`), nên $R_{\text{samp,tot}} = R_{\text{on,in}} + R_{\text{on,vcm}}$ phải nhỏ hơn cột 3. Ngoài ra phải kiểm tra $I_{\text{off}}$ ở cả **`27 °C` và `85 °C`** vì `1vlvt` tăng dòng rò theo hàm mũ khi nhiệt độ tăng.

---

## 2. Lộ trình thực hiện & Checklist (Phase 1.5 $\to$ Full 10-bit)

### Giai đoạn A — Chuẩn bị lý thuyết & khảo sát PDK
- [x] Phân loại các tụ trong `tsmc13rf` (`mimcap`, `mimcap_um` vs `moscap`) và đồng bộ lên Notion Section 7.
- [x] Tổng hợp tài liệu chọn $C_0$ & chứng minh công thức DNL mismatch + $kT/C$ noise.
- [x] Đọc và tóm tắt 3 luận văn tham chiếu về công tắc (Abo 1999, Kumar 2023, Gylling & Olsson 2015).
- [x] Khảo sát các loại MOSFET trong `tsmc13rf` (`1v`, `1vlvt`, `1vhvt`, `3v`, `rf`).

### Giai đoạn B — Chốt công tắc TG & debug tích hợp CDAC *(Đang làm)*
- [x] Dựng testbench `ADC/test_TG` (ADE XL) đo `Ron(vin)`, `Beta_ratio`, `region`, `Vth_sum`.
- [x] Chuyển từ `nmos1v/pmos1v` ($R_{\text{on,max}} = 4.63\text{ k}\Omega$) sang `nmos1vlvt/pmos1vlvt` ($R_{\text{on,max}} = 446\;\Omega$).
- [x] Khoanh vùng được lỗi switch `Vin` (thay bằng ideal switch thì mạch chạy khá ổn).
- [ ] **Chạy test `iprobe` Ideal vs TG** tìm nguyên nhân `WP` tăng $\to$ `Vout` xấu dần (xem `04_debug_and_mentoring/active_bugs_and_debug_plan.md`).
- [ ] Chuyển cách đặt kích thước TG sang **`W_unit` + `nf` + `m`** (theo góp ý của Thầy).
- [ ] Phân tách sizing: 3 TG top-plate (`Vcm`/short) sizing nhỏ & giảm rò; `Switch NW` (`Vrefp/Vrefn`) áp dụng **binary down-sizing** (MSB lớn, LSB nhỏ).
- [ ] Đo `I_off` của TG ở `27 °C` và `85 °C`, xác nhận đạt ngân sách droop $< 0.1\text{ LSB}_{\text{SE}}$.

### Giai đoạn C — Thiết kế Bootstrapped NMOS cho công tắc `Vin`
- [ ] Dựng schematic Bootstrapped NMOS trên `tsmc13rf` (`VDD = 1.0 V`) theo Abo (1999, Fig. 5.5) / Gylling (2015, Fig. 4.5) / `3_3_BootstrappedSwitch_mono.png`.
- [ ] Kiểm tra điều kiện tin cậy (Reliability): $V_{gs}, V_{gd}, V_{ds} \le 1.0\text{ V}$ trên mọi transistor trong toàn chu kỳ.
- [ ] Kiểm tra `Vg - Vin ≈ VDD` phẳng và chạy transient FFT trên tải $C_{\text{tot}}$ tại $f_{\text{in}}$ gần Nyquist ($\approx 19\text{ MHz}$) đạt $\text{THD/SFDR} > 70\text{ dB}$.

### Giai đoạn D — Chốt tụ `mimcap` PDK & Nâng cấp toàn mạch lên 10-bit
- [ ] Kiểm tra thuộc tính `Q` của `mimcap` / `mimcap_um` ($C_{\min}$, $W_{\min}$, $L_{\min}$, số chân, ký sinh bản cực đáy).
- [ ] Chạy testbench 1 tụ + Monte Carlo để đo $A_C$ thực tế của `tsmc13rf` $\to$ chốt $C_0$ và $C_{\text{tot}} = 1024 C_0$.
- [ ] Nâng cấp các khối behavioral từ 8-bit lên 10-bit (`CDAC`, `SAR Logic`, `Output Register`, `IdealDAC`) với switch lý tưởng trước để làm mốc vàng (`golden reference`).
- [ ] Thay tụ lý tưởng $\to$ `mimcap` PDK $\to$ kiểm tra FFT.
- [ ] Thay công tắc lý tưởng $\to$ Bootstrapped (`Vin`) + TG (`Vref`/`Vcm`) $\to$ kiểm tra FFT (SNDR, ENOB, SFDR) ở DC/low-freq và near-Nyquist.
- [ ] Cập nhật kết quả đo cuối cùng vào Notion Section 7.
