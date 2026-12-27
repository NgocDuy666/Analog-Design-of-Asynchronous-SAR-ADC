# Tóm tắt 3 Luận văn cốt lõi về Switch (TG vs. Bootstrapped) & Thiết kế SAR/SC ADC

> **Mục đích:** Bản tóm tắt cô đọng để tra cứu nhanh khi thiết kế **SAR ADC 10-bit 40 MS/s trên `tsmc13rf` (`VDD = 1.0 V`)**, giúp tiết kiệm token các phiên sau mà vẫn giữ nguyên số liệu, công thức và trích dẫn chính xác theo trang/hình/bảng gốc.
>
> **Quy ước trích dẫn:** Ghi rõ cả trang in (`p.`) và trang PDF (`PDF p.`) khi có độ lệch; tách bạch **From PDF** (trích trực tiếp) và **Áp dụng cho mạch 10-bit `tsmc13rf`**.

---

## 0. Bảng so sánh nhanh 3 Luận văn

| Tiêu chí | **Abo (1999)** — UC Berkeley (Ph.D.) | **Kumar (2023)** — Lund Univ. (M.S.) | **Gylling & Olsson (2015)** — Lund / Ericsson (M.S.) |
| :--- | :--- | :--- | :--- |
| **Tên đề tài** | *Design for Reliability of Low-Voltage, Switched-Capacitor Circuits* (`UCB/ERL M99/25`) | *Design of a 13-Bit SAR ADC with kT/C noise cancellation technique* (`LU/LTH-EIT 2023-958`) | *Implementation of a 200 MSps 12-bit SAR ADC* |
| **Kiến trúc / Bit / Tốc độ** | Pipeline 1.5-bit/stage, 10-bit, `14.3 MS/s` | SAR (conv. switching + $kT/C$ NC), 13-bit, `40 MS/s` (`fclk = 640 MHz`) | SAR (MCS, fully diff.), 12-bit, `200 MS/s` (`fin` tới `800 MHz`) |
| **Công nghệ / $V_{DD}$** | HP `0.5 µm` CMOS14 *(p. 99)* / ghi `0.6 µm` *(Table 8.1, p. 117)*, `VDD = 1.5 V` (`Vtn = 0.7 V, Vtp = 0.9 V`) | `65 nm` CMOS, `VDD = 1.2 V`, `Vcm = 0.6 V` | `28 nm` FDSOI (STM), `VDD = 1.0 V`, `Vcm = 0.5 V` |
| **Tụ điện (CDAC / SC)** | Poly/n+ diff in n-well (`~2.3 fF/µm²`); `Cs = Cf = 585 fF` (stage 1) | Split-CDAC ($2^7 + 2^6$, cầu $C_b$); quét `Cu = 0.5–1 fF` (`Ctot = 96–192 fF`) và `12 fF` | MOM Metal 4–5, `Cu = 1.73 fF` (min PDK), `Ctot = 3.54 pF`/nhánh |
| **Switch lấy mẫu đầu vào (`Vin`)** | **Bootstrapped NMOS** (`M1–M13, C1–C3`, Fig. 5.5) | **Bootstrapped NMOS** (`M4 = 4 µm/60 nm`, `C0 = 19.47 fF`, Table 4.2) | **Bootstrapped NMOS** (`MS = 50 µm`, `CB = 2 pF`, Fig. 4.5) |
| **Switch CDAC / nút áp cố định** | Switch nối GND **không** bootstrap (Sec. 7.6, p. 108) | **TG** (`PMOS 3 µm / NMOS 1 µm, L = 60 nm`, Table 4.1) cho `Vrefp/Vrefn`, FB, NC | **TG** cho toàn bộ `Vref/Vcm/GND` + down-sizing `1024 → 128` (Fig. 4.7) |
| **Kết quả nổi bật** | Measured: `SNDR = 58.5 dB` (`100 kHz`), `53.7 dB` (`4 MHz`), `DNL = 0.5 LSB`, `INL = 0.7 LSB`, `36 mW` | Sim (`Cu = 0.9 fF`): `SNR = 67.64 → 74.173 dB` (có NC), `ENOB = 10.94 → 12.02`, `2.42 mW`, `13.7 fJ/step` | Pre-layout: `SNDR = 69.5 dB` (`100 MHz`), `64.8 dB` (`800 MHz`), `1.9 mW`, `FoMS = 176.6 dB`, `0.03 mm²` |
| **Đóng góp cốt lõi về switch** | Chứng minh **vùng chết TG**, nguyên lý **độ tin cậy áp tương đối**, và thiết kế Bootstrap bền vững | Minh họa thực tế **TG cho `Vref`** + **Bootstrap cho `Vin`** (kèm sizing + Verilog-A) | Bằng chứng định lượng **toàn bộ TG: `35.2 dB`** vs. **Bootstrap ở `Vin`: `65.05 dB`** (`+29.85 dB`) |

---

## 1. Thesis 1 — Andrew M. Abo (UC Berkeley, Ph.D., 1999)

- **Thông tin:** *Design for Reliability of Low-Voltage, Switched-Capacitor Circuits*, Memorandum No. UCB/ERL M99/25 (GVHD: Paul R. Gray). Offset: `PDF p. = printed p. + 14`.
- **File gốc:** `Abo_1999_UCB_ERL_M99_25.pdf` *(nếu lưu cục bộ; đọc từ bản upload trong hội thoại)*.

### 1.1. S/H Top-plate vs. Bottom-plate & Non-idealities (Ch. 2, pp. 5–10 / PDF pp. 19–24)
- **Top-plate S/H** (Fig. 2.1, pp. 5–7):
  - $g_{ds} = \mu C_{ox}\frac{W}{L}(V_g - V_i - V_t)$ *(Eq. 2.1, p. 6)* $\to$ độ dẫn phụ thuộc tín hiệu gây méo phi tuyến.
  - $q = WLC_{ox}(V_g - V_i - V_t)$ *(Eq. 2.2, p. 7)* $\to$ charge injection phụ thuộc tín hiệu.
  - $\overline{v_o^2} = \frac{kT}{C}$ *(Eq. 2.3, p. 7)*.
  - Jitter *(Eq. 2.4, p. 7)*: in trong luận văn là $\overline{v_o^2} \le (\hat{V}\omega)\sigma_t^2$ *(lưu ý typo thiếu mũ 2 ở $(\hat{V}\omega)$ trong bản gốc)*.
- **Bottom-plate S/H** (Sec. 2.1.2, Fig. 2.2–2.3, pp. 8–10): Xung sớm $\phi'_1$ ngắt switch nối điện thế cố định (GND/$V_{cm}$) **trước** switch đầu vào $\phi_1$ $\to$ charge injection độc lập với tín hiệu, khử được bằng cấu trúc vi sai.

### 1.2. Leakage, Độ tin cậy & Giới hạn Scaling (Ch. 4, pp. 36–47 / PDF pp. 50–61)
- **3 cơ chế dòng rò kênh ngắn** (Sec. 4.2, pp. 36–38):
  - **DIBL:** $\Delta V_t \approx V_{ds} e^{-L/l_1}$ *(Eq. 4.6)*.
  - **Punch-through:** $V_{ds} < V_p \propto \frac{N_{sub} L^3}{X_j + 3t_{ox}}$ *(Eq. 4.8)* $\to$ tăng $L$ giúp nâng áp punch-through.
  - **GIDL:** $V_{dg} < E_{gidl}\cdot t_{ox} + 1.2\text{ V} - V_{FB}$ *(Eq. 4.9)*.
- **Độ tin cậy oxide & hạt nóng** (Sec. 4.3, pp. 38–43):
  - TDDB: tuổi thọ 30 năm thường ứng với $E_{bd} \approx 5\text{ MV/cm}$ *(intrinsic: 7–8 MV/cm)*, $t_{BD} = \tau_0(T)e^{G(T)t_{ox}/V_{ox}}$ *(Eq. 4.12)*.
  - Hot-electron (CHE): nặng nhất khi $V_{DS}$ lớn, $L$ ngắn, $(V_{GS}-V_t)$ thấp *(Eq. 4.14–4.18, Fig. 4.2)*.
- **Giới hạn $V_t$ do rò subthreshold** (Sec. 4.4, pp. 44–45):
  - $S_t$ lý tưởng $\ge 2.3kT/q \approx 60\text{ mV/dec}$, thực tế `80–100 mV/dec`.
  - Mô hình xấp xỉ: $I_{\text{leak}} = 10\,\frac{\mu\text{A}}{\mu\text{m}}\cdot W \cdot 10^{-V_t / 95\text{ mV}}$ *(p. 45, đánh số trùng 4.4)* $\to$ $V_t < 0.3\text{ V}$ gây rò lớn *(Ch. 9 p. 120 nêu $V_t < 0.4\text{ V}$ khó thực tế, $V_{dd} < 0.6\text{ V}$ khó đạt)*.
- **Nguyên lý vàng cho Bootstrap** (Sec. 4.5, pp. 46–47, Fig. 4.3): Ở xác lập, độ tin cậy oxide & hạt nóng chỉ phụ thuộc **điện áp tương đối giữa các cực** ($V_{gs}, V_{gd}, V_{ds} \le V_{dd}$), **không** phụ thuộc điện áp tuyệt đối của gate so với GND (chỉ cần giữ junction $S/D\text{–sub}$ dưới ngưỡng đánh thủng ngược).

### 1.3. Vùng chết TG & Thiết kế Bootstrapped NMOS bền vững (Ch. 5, pp. 49–62 / PDF pp. 63–76)
- **Tối đa hóa swing $\alpha$ ở $V_{dd}$ thấp** (Sec. 5.1, pp. 51–52): $P \propto kT\cdot\text{DR}\cdot\left(\frac{V_{gt}(\text{opt})}{\alpha^2 V_{dd}}\right)f_s$ *(Eq. 5.5, linear settling)* và $P \propto \frac{kT\cdot\text{DR}\cdot f_s}{\alpha}$ *(Eq. 5.7, slew-limited)*.
- **Fig. 5.2 (p. 53) — 3 vùng $g_{ds}(V_i)$ của TG:**
  1. $V_{dd} \gg V_{tn}+|V_{tp}|$: dẫn tốt toàn dải rail-to-rail.
  2. $V_{dd} \approx V_{tn}+|V_{tp}|$: $g_{ds}$ **sụt sâu** quanh $V_i \approx V_{dd}/2$.
  3. $V_{dd} < V_{tn}+|V_{tp}|$: xuất hiện **vùng chết (dead zone)** không dẫn giữa dải.
- **Mạch Bootstrap kinh điển (`M1–M13, C1–C3`, Fig. 5.5, pp. 55–58):**
  - *Pha OFF ($\phi = 0$):* `M7, M10` kéo gate `M11` xuống GND; `M3, M12` nạp `C3` lên `Vdd` (`M1, M2, C1, C2` là mạch nhân áp clock giúp nạp một chiều qua `M3`).
  - *Pha ON ($\phi = 1$):* `M5` kéo gate `M8` xuống, nối `C3` giữa `G` và `S` của `M11`; `M9` ép `G` bám `S` dịch lên $+V_{dd}$.
  - *Bảo vệ:* `M8` nối n-well về source chống latch-up; `M7` chia áp bảo vệ `M10` (nên tăng $L_{M7} \approx 1.5 L_{\min}$ chống punch-through, p. 62); `M13` giới hạn $V_{gs8} \le V_{dd}$.
  - *Công thức tụ bootstrap (Eq. 5.8, p. 58):*
    $$V_g = V_i + \frac{C_3}{C_3 + C_p}\,V_{dd}$$
    Prototype chọn `C3 = 0.5–1.8 pF` ($\approx 6\,C_p$).
  - *Lưu ý thực chiến:*
    - Nút `S` có tụ ký sinh lớn (tụ đáy `C3`) $\to$ nên nối về phía nguồn nội trở thấp (`Vin`).
    - **Body effect** trên `M11` **không** bị triệt tiêu (p. 56).
    - Nếu xung gate lên quá nhanh khi `S = Vdd` và tụ `D` đang ở `0 V` (chưa kịp tạo kênh), có thể xuất hiện quá áp tức thời $V_{gd} > V_{dd}$ $\to$ giảm `W/L` của `M8/M9` để hãm sườn lên nếu cần (p. 62).
    - Layout chống đánh thủng `BVdss` (`M1, M2, M3, M7`): circular drain ("race track") + extended LDD giúp nâng `BVdss` thêm `2–4 V` (Sec. 5.2.3, pp. 59–62, Fig. 5.7–5.9).

### 1.4. Quy tắc đặt Switch & Kết quả Prototype (Ch. 7–8, pp. 99–117)
- **Sec. 7.6 (p. 108, Fig. 7.8):** Chỉ dùng Bootstrapped ở switch truyền tín hiệu biến thiên / swing lớn (`Vi+, Vi-`, feedback, `VCMO`); **switch bottom-plate nối GND không cần bootstrap**.
- **Table 8.1 (p. 117, 25 °C):** `1.5 V, 10-bit, 14.3 MS/s`, `±800 mV` diff., `36 mW`, `DNL = 0.5 LSB`, `INL = 0.7 LSB`, `SNDR = 58.5 dB` (`100 kHz`), `53.7 dB` (`4 MHz`, p. 113). *(Lưu ý chênh lệch nhỏ trong bản gốc: Sec. 7.1 ghi `0.5 µm CMOS14`, Table 8.1 ghi `0.6 µm CMOS`.)*

---

## 2. Thesis 2 — Shashank Keerthy Kumar (Lund University, M.S., 2023)

- **Thông tin:** *Design of a 13-Bit SAR ADC with kT/C noise cancellation technique*, `LU/LTH-EIT 2023-958` (Examiner: Pietro Andreani). Offset: `PDF p. = printed p. + 2`.
- **Thông số chính (p. 2, Table 5.1 p. 53):** `65 nm` CMOS, `13-bit`, `VDD = 1.2 V`, `Vcm = 0.6 V`, `fs = 40 MS/s`, `fclk = 640 MHz` (`16× fs`).

### 2.1. Phân chia vai trò & Kích thước Switch (Sec. 4.1–4.3, pp. 44–49 / PDF pp. 46–51)
- **Split-CDAC:** chia thành 2 sub-DAC $2^7$ và $2^6$ nối qua tụ cầu $C_b$ *(Fig. 4.4, p. 46)*.
- **Transmission Gate (Table 4.1, p. 48, Fig. 4.7):**
  - `M0` (PMOS): `W = 3 µm, L = 60 nm`; `M1` (NMOS): `W = 1 µm, L = 60 nm` $\implies W_P / W_N = 3$.
  - **Dùng cho:** `vrefp`, `vrefn`, hồi tiếp preamp, và lấy mẫu trong khối noise cancellation (p. 44, p. 47).
- **Bootstrapped Switch (Table 4.2, p. 49, Fig. 4.8):**
  - Transistor khóa chính `M4`: `W = 4 µm, L = 60 nm`; `M10`: `W = 0.8 µm, L = 60 nm`; các transistor phụ (`M0–M3, M5–M9, M11`): `W = 0.4 µm, L = 60 nm`; tụ bootstrap `C0 = 19.47 fF`.
  - **Dùng cho:** `Vin` — trích nguyên văn p. 47: *"the bootstrapped is used for input sampling because the input is varying and the bootstrapped switch provides better stability when compared to the transmission gate."*

### 2.2. Kỹ thuật khử nhiễu $kT/C$ & Kết quả mô phỏng (Sec. 3.9 pp. 41–43; Ch. 5 pp. 53–62)
- **Nguyên lý (Eq. 3.13–3.16):** Pha $\phi_1$ lấy mẫu trên $C_1$ (mang theo $v_{ns1}$ và offset preamp $V_{os}$); pha $\phi_2$ khuếch đại phần chênh bởi preamp gain $A$ và giữ trên $C_2$ $\implies$ khi vào chuyển đổi SAR, cả $v_{ns1}$ và $V_{os}$ bị triệt tiêu, chỉ còn $v_{ns2}/A$.
- **Kết quả (`fs = 40 MS/s, fin = 117.1875 kHz`, Fig. 5.6 p. 57):**
  - `Cu = 0.9 fF` (`Ctot = 172.8 fF`): không NC đạt `SNR = 67.64 dB, SNDR = 67.70 dB, ENOB = 10.94`; có NC đạt **`SNR = 74.173 dB, SNDR = 74.28 dB, ENOB = 12.02`**.
  - `Cu = 12 fF` (Sec. 5.1, pp. 54–55): không NC `SNDR = 70.55 dB (ENOB 11.42)` $\to$ có NC `SNDR = 75.366 dB (ENOB 12.22)`.
  - **Hiệu năng & công suất (Table 5.6, p. 62):** không NC `≈ 1.5 mW` (`18.4 fJ/step`); có NC `≈ 2.42 mW` (`13.7 fJ/step`).
- **Điểm yếu tại tần số Nyquist (`fin = 18.67 MHz`, Sec. 5.5, pp. 59–61, Table 5.4):** Không NC giữ được `SNDR = 67.62 dB` (`ENOB = 10.93`), còn có NC tụt xuống `52.45 dB` (`ENOB = 8.42`) do suy hao/méo ở khâu $C_2$; tăng $C_2$ từ `100 fF → 350–400 fF` hồi lại `SNDR = 63.89 dB` (Fig. 5.10).
- **Lưu ý lỗi đánh máy nhỏ trong luận văn:** p. 46 ghi `Cu = 5 fF` làm ví dụ minh họa còn Ch. 5 quét `0.5–1 fF` và `12 fF`; Appendix 7.4 p. 69 chia `8096` thay vì `8192`; p. 47 gọi tên bản cực `VTop/VBottom` hơi đảo so với quy ước thông thường.

---

## 3. Thesis 3 — Victor Gylling & Robert Olsson (Lund University / Ericsson, M.S., 2015)

- **Thông tin:** *Implementation of a 200 MSps 12-bit SAR ADC* (Principal supervisor: Pietro Andreani). Offset: `PDF p. = printed p. + 12`.
- **Thông số chính (Sec. 2.1–2.3, pp. 19–23):** `28 nm FDSOI`, `VDD = 1.0 V`, `Vcm = 0.5 V`, `12-bit`, `fs = 200 MS/s`, `fin` tới `800 MHz` (mục tiêu TI-ADC), `ENOB > 10` (`SNDR ≥ 62 dB`).

### 3.1. CDAC, MCS & Yêu cầu Mismatch (Ch. 1–3, pp. 11–29; Sec. 4.1.1, pp. 33–35)
- **Merged Capacitor Switching (MCS):** Giảm nửa số tụ (`2^11 = 2048 Cu`), tiết kiệm **`87.5%`** năng lượng chuyển mạch so với conventional (`235 µW` vs. `1955 µW` mô phỏng ở `Cu = 1.73 fF`, Table 3.1 p. 27).
- **Mismatch cho kiến trúc vi sai** *(Eq. 1.22, p. 17)*:
  $$\frac{\sigma_0}{C_0} < \frac{\sqrt{2^{n+1}}}{3\cdot 2^m}$$
  Với `n = 11` (MCS 12-bit), mục tiêu `m = 10` ENOB $\implies \sigma_0/C_0 < 2\%$ (kiểm chứng MC 1000 mẫu ở Fig. 3.4 p. 29: 0/1000 mẫu rơi dưới `62 dB`).
- **Tụ MOM:** PDK `Cu,min = 1.73 fF`, chọn cặp **Metal 4–5** để giảm tụ ký sinh xuống nền (Table 4.1 p. 34, Fig. 4.2 p. 35), `Ctot = 3.54 pF`/nhánh (`PkT/C = 2.3×10⁻⁹ V²` vs `PQ = 2.0×10⁻⁸ V²` ở 300 K).

### 3.2. So sánh thực nghiệm ĐẮT GIÁ NHẤT: TG vs. Bootstrapped (Sec. 4.1.2, pp. 35–39 / PDF pp. 47–51)
- **Kịch bản 1 — Dùng TOÀN BỘ TG (mọi khối khác lý tưởng, `Ain = 0.95 V` tránh clip):**
  - Độ dẫn `G(Vin)` của TG dao động mạnh theo điện áp vào *(Fig. 4.3b, p. 36 — đọc ước lượng: ~`155 µS` quanh `0.45 V` đến ~`245 µS` gần `0/1 V`)*.
  - Kết quả: **`SNDR = 35.2 dB` (`ENOB = 5.6 bits`)** — **không thể đạt 10–12 bit!**
- **Kịch bản 2 — Chỉ thay 2 switch lấy mẫu `Vin` (top-plate) bằng Bootstrapped, GIỮ NGUYÊN TG cho toàn bộ DAC (`Vref/Vcm/GND`):**
  - Cấu trúc Bootstrap (`Fig. 4.5, p. 38`): `MS = 50 µm`, `CB = 2 pF`, `Vg ≈ Vin + 1 V` (đỉnh `~2.0 V`, Fig. 4.6 p. 38).
  - Kết quả: **`SNDR = 65.05 dB` (`ENOB = 10.51 bits`)** — **nhảy vọt `+29.85 dB`!**
  - Méo còn lại đến từ **bulk/body effect** phi tuyến trên switch (p. 39, p. 56).

### 3.3. Switch Scaling, Down-Sizing & Buffer Power (Sec. 3.1.3 p. 30; Sec. 4.1.3–4.1.4 pp. 39–40)
- **Nguyên tắc scaling:** Đặt $R_i C_i = \tau_{\text{eq}}$ đồng đều qua các bit (MSB switch lớn, LSB nhỏ) giúp **đồng bộ settling và giảm tải driver**.
- **Bài học thực tế cực hay (Fig. 4.7, p. 40):** Khi gắn buffer 2 inverter cho từng bit, scaling nhị phân đầy đủ (`1024..1` cho MSB..LSB) ngốn tới **`~3 mW`**! Down-size switch MSB từ **`1024 → 128`** giảm công suất switch + buffer xuống còn **`~500 µW`** mà **không suy giảm SNDR**.

### 3.4. Comparator, Kết quả cuối & Độ bền vững (Sec. 4.2, Ch. 5–6, pp. 40–56)
- **Comparator 2 tầng (two-stage latch, Fig. 4.11 p. 43)** giảm kickback so với 1 tầng: có nhiễu đạt `68.5 dB` (`377 µW`) vs `64.0 dB` (`230 µW`).
- **Nút thắt hiệu năng (Ch. 6, p. 55):** Switch thực + comp lý tưởng $\approx 65\text{ dB}$; comp thực + switch lý tưởng $> 68\text{ dB}$ $\implies$ **độ tuyến tính của switch là giới hạn số 1**.
- **Kết quả Pre-layout (Table 5.6 p. 54, Fig. 5.3 p. 47, Fig. 5.9 p. 53):**
  - Nyquist `100 MHz`: **`SNDR = 69.5 dB`, `SFDR = 77.3 dB`, `P = 1.9 mW`, `FoMS = 176.6 dB`**.
  - `800 MHz`: `SNDR = 64.8 dB` (`ENOB = 10.5`), `P = 1.77 mW` (Switches `503 µW` / 28%, Logic est. `400 µW` / 23%, Comp `386 µW` / 22%, Ref `299 µW` / 17%, Input `178 µW` / 10%).
  - Diện tích ước tính `0.03 mm²` (CDAC `72%`, Logic `12%`, DAC switches `9%`, Buffers `4%`, Bootstrapped `2%`, Comp `1%`).
- **Độ nhạy đáng chú ý (Sec. 5.4, pp. 47–51):**
  - Nhiệt độ `-20 / 27 / 100 °C` $\to$ `66 / 64.8 / 62.9 dB` (Table 5.1).
  - $V_{dd} = 0.9 / 1.0 / 1.1\text{ V}$ $\to$ `60.9 / 64.8 / 66.5 dB` (Table 5.2).
  - $V_{cm} = 0.40 / 0.50 / 0.55 / 0.60\text{ V}$ $\to$ `65.1 / 64.8 / 66.3 / 38.8 dB` (Table 5.3 — rất nhạy khi lệch lên `0.6 V`!).
  - $R_{\text{ref}} = 1 / 5 / 10\;\Omega$ $\to$ `65.1 / 62.1 / 58.1 dB` (Fig. 5.5 — cần mạch reference/decap tốt).
  - $R_{\text{in}} = 0 / 10 / 100\;\Omega$ $\to$ `64.8 / 64.7 / 62.5 dB` (Table 5.4).

---

## 4. Áp dụng trực tiếp cho SAR ADC 10-bit 40 MS/s trên `tsmc13rf` (`VDD = 1.0 V`)

| Vị trí Switch trong CDAC | Điện áp truyền qua | Cấu trúc khuyên dùng (theo 3 thesis) | Lý do & Lưu ý |
| :--- | :--- | :--- | :--- |
| **Switch chọn `Vrefp` / `Vrefn`** (đáy tụ CDAC) | Mức DC cố định (`1.0 V` hoặc `0 V`) | **TG** *(hoặc PMOS đơn cho `Vrefp`, NMOS đơn cho `Vrefn`)* | Điện áp cố định nên không bị méo do $R_{\text{on}}(V_{\text{in}})$ (Abo Sec. 7.6; Kumar Table 4.1; Gylling Sec. 4.1.2). Kết hợp **binary down-sizing** (Gylling Fig. 4.7) để giảm công suất driver & diện tích. |
| **Switch nối `Vcm` (top-plate)** | Mức DC cố định (`0.5 V`) | **TG** (`1vlvt` nếu cần $R_{\text{on}}$ thấp, **kiểm tra kỹ leakage $I_{\text{off}}$ ở 85 °C**) | Phải ngắt **trước** switch `Vin` (bottom-plate sampling, Abo Sec. 2.1.2) để khử charge injection phụ thuộc tín hiệu. |
| **Switch lấy mẫu đầu vào (`Vin`)** | Biến thiên rail-to-rail (`0 ↔ 1.0 V`) | **Tạm dùng TG (`1vlvt`)** để bring-up tần số thấp; **phải lên Bootstrapped NMOS** cho bản cuối gần Nyquist (`20 MHz`) | Gylling chứng minh TG ở đường `Vin` làm sập `SNDR` nghiêm trọng ở tần số cao; Bootstrapped giữ $V_{gs} \approx V_{DD}$ không đổi nên phẳng $R_{\text{on}}$ toàn dải (Abo Fig. 5.5 + Eq. 5.8). |
