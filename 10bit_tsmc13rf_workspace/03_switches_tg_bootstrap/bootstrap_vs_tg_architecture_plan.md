# Quy hoạch kiến trúc công tắc CDAC: Bootstrapped NMOS vs Transmission Gate

> **Nguồn trích dẫn đầy đủ:** [summary_3_theses_switches_and_sar_adc.md](../../references/Additional/summary_3_theses_switches_and_sar_adc.md)  
> **Schematic tham chiếu 45 nm:** [3_0_DAC_mono.png](../../cadence_45nm/Circuit_Schematics/3_0_DAC_mono.png), [3_1_SwitchNW_mono.png](../../cadence_45nm/Circuit_Schematics/3_1_SwitchNW_mono.png), [3_3_BootstrappedSwitch_mono.png](../../cadence_45nm/Circuit_Schematics/3_3_BootstrappedSwitch_mono.png)

---

## 1. Kết luận đồng thuận từ 3 luận văn chuẩn (From PDF)

| Vị trí công tắc trong CDAC | Loại công tắc đề xuất | Cơ sở trích dẫn từ 3 luận văn |
|---|---|---|
| **1. Công tắc lấy mẫu đầu vào `Vin`** (2 công tắc nhánh P/N) | **Bootstrapped NMOS** *(Bắt buộc cho 10-bit 40 MS/s)* | - **Abo (1999, Fig. 5.2, p. 53; Fig. 5.5, Eq. 5.8):** ở $V_{DD}$ thấp, TG có vùng chết dẫn điện và $R_{\text{on}}(V_{\text{in}})$ biến thiên mạnh gây méo hài; Bootstrapped giữ $V_{GS} \approx V_{DD}$ không đổi.<br>- **Gylling & Olsson (2015, p. 36 & p. 39):** Thí nghiệm quyết định trên 12-bit 200 MS/s SAR ADC: dùng toàn bộ TG chỉ đạt **`SNDR = 35.2 dB` (`5.6 bits`)**; **chỉ thay đúng 2 công tắc `Vin` bằng Bootstrapped** (`MS = 50 µm, CB = 2 pF`) trong khi giữ nguyên TG ở DAC thì nhảy vọt lên **`SNDR = 65.05 dB` (`10.51 bits`)**.<br>- **Kumar (2023, Table 4.2):** Dùng Bootstrapped (`M4 4u/60n, C0 = 19.47 fF`) riêng cho `Vin`. |
| **2. Công tắc nối `Vrefp` / `Vrefn` (`Switch NW`)** | **TG** *(hoặc 1 PMOS cho `Vrefp`, 1 NMOS cho `Vrefn`)* + **Binary Down-Sizing** | - **Abo (1999, Sec. 7.6, p. 108):** Các công tắc làm việc tại điện thế cố định (`Vrefp = VDD`, `Vrefn = GND`, `Vcm`) **không cần bootstrap**.<br>- **Kumar (2023, Table 4.1):** Dùng TG (`M0 3u/60n, M1 1u/60n`) cho `Vrefp/Vrefn`.<br>- **Gylling & Olsson (2015, Fig. 4.7):** Thu nhỏ dần công tắc theo trọng số bit (`1024 -> 128`) giảm công suất switch + buffer từ `~3 mW` xuống `~500 µW`. |
| **3. 3 công tắc top-plate (`Vcm` + nối tắt `to_comp_p/n`)** | **TG kích thước nhỏ** *(ngắt sớm `clk_sample_pre`)* | - Luôn dẫn quanh điểm cố định `Vcm = 0.5 V` $\to$ không cần bootstrap.<br>- Tuy nhiên nối trực tiếp vào nút nổi cực nhạy `to_comp_p/n`, nên phải **size nhỏ** để hạn chế tụ ký sinh $C_{jd}(V)$ (gây suy giảm biên độ tín hiệu), clock feedthrough, và dòng rò $I_{\text{off}}$ ở `85 °C`. Nếu `1vlvt` rò quá mức, cân nhắc tăng nhẹ `L` hoặc kiểm tra `1v` regular ở vị trí này. |

---

## 2. Tại sao Bootstrapped NMOS hiệu quả vượt trội cho đầu vào `Vin` dao động?

1. **Giữ $V_{GS} \approx V_{DD}$ không đổi theo $V_{\text{in}}$:**
   Khi đóng, tụ nâng áp $C_B$ được đặt giữa cực G và S của NMOS chính, kéo $V_G = V_{\text{in}} + V_{DD}$. Do đó:
   $$R_{\text{on}} \approx \frac{1}{\mu_n C_{ox} \frac{W}{L} (V_{DD} - V_{thn})}$$
   gần như **hằng số trên toàn dải $V_{\text{in}} \in [0, V_{DD}]$**, triệt tiêu méo hài bậc lẻ (HD3) do $R_{\text{on}}(V_{\text{in}})$ gây ra khi $V_{\text{in}}$ biến thiên nhanh gần Nyquist.
2. **Chỉ cần 1 NMOS (không cần PMOS lớn song song):**
   Loại bỏ hoàn toàn PMOS có độ linh động thấp (thường phải to gấp `3–4×` NMOS) $\to$ giảm mạnh tụ ký sinh $C_{jd}$ và charge injection phụ thuộc tín hiệu.
3. **Bằng chứng thực nghiệm trên chính mạch của Duy:**
   Khi thay riêng công tắc `Vin` từ TG sang switch lý tưởng, dạng sóng `Vout` lập tức cải thiện rõ rệt (hết hiện tượng cắt biên quanh `~650 mV`), hoàn toàn khớp với kết quả của Gylling & Olsson (2015).

---

## 3. Chiến lược phân tầng kích thước `Switch NW` (Binary Down-Sizing)

Thay vì đặt cùng `WN = 10 µm` cho mọi nhánh bit (tổng tải cổng khổng lồ trên 91 công tắc), phân tầng theo trọng số tụ để hằng số thời gian $\tau_i = R_{\text{on},i} C_i$ đồng đều giữa các bit:

- **MSB (`b9`, `b8`, `b7`):** Dùng số nhân `m` lớn nhất (ví dụ `m = 8, 4, 2` với `W_unit = 1 µm`).
- **Bit trung bình & LSB (`b6 .. b0`):** Chốt sàn tối thiểu `m = 1` (`W_unit = 1 µm` hoặc `0.5 µm`) để không lãng phí tụ cổng và dòng rò.
- **Lưu ý bổ sung (Gylling 2015 & Abo 1999):** Với nhánh chỉ nối `Vrefp = 1.0 V`, bản chất chỉ cần PMOS (hoặc TG nhỏ); với nhánh chỉ nối `Vrefn = 0 V`, bản chất chỉ cần NMOS. Kiểm tra xem `Switch NW` hiện tại nối các nhánh nào để tối giản diện tích và tụ ký sinh.
