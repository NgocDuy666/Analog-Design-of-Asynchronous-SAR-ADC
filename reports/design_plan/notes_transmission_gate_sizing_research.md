# Nghiên cứu chuyên sâu: Cấu trúc & Thiết kế Kích thước ($W_N, W_P, L$) cho Transmission Gate (TG) trong SAR ADC

> **Nguồn nghiên cứu cốt lõi (đọc trực tiếp từ PDF + ảnh trang gốc):**
> 1. **B. Razavi**, *Design of Analog CMOS Integrated Circuits*, 2nd Ed. — Sec. 13.2 (*Sampling Switches*, tr. 547–556 / PDF tr. 566–575, Eq. 13.22–13.39, Fig. 13.14–13.32) & Sec. 14.1.5 (*Nonlinearity in Sampling Circuits*, tr. 584–585 / PDF tr. 603–604, Eq. 14.45–14.49, Fig. 14.10) — [Razavi 2e PDF](../../references/Additional/Design_of_Analog_CMOS_Integrated_Circuits_2e_by_Be_202601071649_53167.pdf).
> 2. **M. Yip**, M.S. Thesis, MIT, 2009 — Sec. 2.1–2.2 (*MOS Switch Resistance & Charge Injection*, tr. 29–32, Eq. 2.1–2.7, Fig. 2-1..2-3) & Sec. 4.2 (*Switch Design*, tr. 65–68, Eq. 4.5) — [SAR-MIT.pdf](../../references/Additional/SAR-MIT.pdf).
> 3. **O. Kardonik**, M.S. Report, UT Austin, 2013 — Sec. 2.2 & 5.1, Table 5.2 (tr. 12–13, 34–36 / PDF tr. 24–25, 46–48) — [KARDONIK-2013.pdf](../../references/Theses/MS_Thesis_Asynchronous_SAR_UTAustin_KARDONIK-MASTERSREPORT-2013.pdf).
> 4. **M. Bagheri**, Ph.D. Thesis, Univ. of Cambridge, 2019 — Sec. 3.2, tr. 64 (PDF tr. 88), Eq. 3.21–3.22 — [SAR.pdf](../../references/Additional/SAR.pdf).
> 5. **45 nm Reference SAR ADC** — [3_2_TGswitch_mono.png](../../cadence_45nm/Circuit_Schematics/3_2_TGswitch_mono.png) & [Report 45nm](../reference_45nm/%5BReport%5D%20Design%20of%20a%20Low-Power%20Asynchronous%20SAR%20ADC%20in%2045%20nm%20CMOS%20Technology.pdf) (tr. 11–15, 27–28).

---

## 1. Tóm tắt điều hành (Executive Summary)

1. **Quy tắc chọn chiều dài kênh ($L_N, L_P$):** Luôn chọn **$L_N = L_P = L_{\min}$** của PDK (`0.13 µm` trên `tsmc13rf`) để tối đa hóa chỉ số tốc độ – độ chính xác $F = (\tau \cdot \Delta V_{\text{CI}})^{-1} = \mu / L^2$ [Razavi 2e, tr. 552, Eq. 13.34] — **Confidence: High**.
2. **Quy tắc chọn tỉ số $W_P / W_N$ (Giải quyết xung đột kinh điển trong Razavi):**
   - Để **$R_{\text{on,eq}}(V_{\text{in}})$ phẳng bậc 1** (tối ưu tốc độ & giảm $HD_3$): chọn **$\dfrac{W_P}{W_N} = \dfrac{\mu_n}{\mu_p} \approx 2.0 \sim 3.6$** [Razavi 2e, tr. 549, Fig. 13.17].
   - Để **triệt tiêu charge injection** ở 1 điểm giữa dải: cần $W_P \approx W_N$ [Razavi 2e, tr. 554, Fig. 13.27] — **xung đột trực tiếp** với điều kiện phẳng $R_{\text{on}}$!
   - **Lời giải cho CDAC của bạn:** Vì mạch dùng **Bottom-Plate Sampling** (3 khóa `Vcm` bản trên mở trước khóa `VIN` bản dưới [Razavi 2e, Sec. 13.3.1, tr. 555–556]), *charge injection* phụ thuộc tín hiệu của khóa bản dưới không vào được nút bản trên thả nổi $\implies$ **ưu tiên chọn $W_P / W_N \approx \mu_n / \mu_p$ để làm phẳng $R_{\text{on,eq}}$!** — **Confidence: High**.
3. **Giới hạn vật lý ở $V_{DD} = 1.0\text{ V}$ & $f_s = 40\text{ MHz}$:**
   - Do *body effect* tại $V_{\text{in}} = 0.5\text{ V}$, `nmos1v`/`pmos1v` chuẩn có nguy cơ rơi sát **vùng chết ($V_{DD} \approx V_{\text{thn}} + |V_{\text{thp}}|$)** [SAR-MIT, Sec. 2.1, tr. 30, Fig. 2-2] $\Rightarrow$ cân nhắc dùng **`nmos1vlvt` + `pmos1vlvt`** nếu đỉnh $R_{\text{on}}$ ở $0.5\text{ V}$ quá cao.
   - Theo công thức méo hài [Razavi 2e, Eq. 14.49, tr. 585], TG đáp ứng tốt cho **tín hiệu vào tần số thấp–trung bình ($f_{\text{in}} \le 1\text{–}5\text{ MHz}$)** và cho **khóa bản trên `Vcm` / khóa chọn chuẩn**; khi đẩy $f_{\text{in}}$ lên sát **Nyquist ($20\text{ MHz}$)**, biên độ đỉnh nhô $R_2$ bị ép xuống $< 2\;\Omega$ (ở $C_{\text{tot}} = 2\text{ pF}$), lý giải tại sao khóa lấy mẫu đầu vào cuối cùng cần nâng cấp lên **Bootstrapped Switch** [SAR-MIT, tr. 31; SAR.pdf, tr. 64].

---

## 2. Cơ sở toán học từ `SAR-MIT.pdf` (Sec. 2.1) & `Razavi 2e` (Sec. 13.2, 14.1.5)

### 2.1. Tại sao cần ghép song song 2 transistor (NMOS + PMOS)? — *From PDF*
- Từ mô hình MOS vùng tuyến tính (triode) [SAR-MIT, Sec. 2.1, tr. 29, Eq. 2.1; Razavi 2e, Sec. 13.2.1, tr. 547, Eq. 13.22]:
  $$R_{\text{on},N} = \frac{1}{\mu_n C_{\text{ox}}\left(\frac{W}{L}\right)_N (V_{DD} - V_{\text{in}} - V_{\text{thn}})}, \qquad R_{\text{on},P} = \frac{1}{\mu_p C_{\text{ox}}\left(\frac{W}{L}\right)_P (V_{\text{in}} - |V_{\text{thp}}|)}$$
- Đơn NMOS chỉ dẫn tốt từ $0 \to V_{DD} - V_{\text{thn}}$; đơn PMOS chỉ dẫn tốt từ $|V_{\text{thp}}| \to V_{DD}$ [SAR-MIT, tr. 29; Razavi 2e, Fig. 13.16, tr. 548].
- Ghép song song tạo **CMOS Transmission Gate / Complementary Switch** cho điện trở tương đương [Razavi 2e, tr. 549, Fig. 13.17; SAR-MIT, tr. 30, Fig. 2-1]:
  $$R_{\text{on,eq}} = R_{\text{on},N} \parallel R_{\text{on},P} = \frac{1}{\mu_n C_{\text{ox}}\left(\frac{W}{L}\right)_N(V_{DD} - V_{\text{thn}}) - \left[\mu_n C_{\text{ox}}\left(\frac{W}{L}\right)_N - \mu_p C_{\text{ox}}\left(\frac{W}{L}\right)_P\right]V_{\text{in}} - \mu_p C_{\text{ox}}\left(\frac{W}{L}\right)_P|V_{\text{thp}}|}$$

### 2.2. Điều kiện chọn tỉ số kích thước 2 transistor ($W_P / W_N$) — *From PDF*
Nhìn vào số hạng chứa $V_{\text{in}}$ ở mẫu số phương trình Razavi tr. 549:
$$\mu_n C_{\text{ox}}\left(\frac{W}{L}\right)_N = \mu_p C_{\text{ox}}\left(\frac{W}{L}\right)_P \iff \boxed{\frac{(W/L)_P}{(W/L)_N} = \frac{\mu_n}{\mu_p}}$$
Khi thỏa điều kiện này (với $L_N = L_P = L_{\min}$), số hạng $V_{\text{in}}$ bị triệt tiêu hoàn toàn ở bậc 1 và $R_{\text{on,eq}}$ rút gọn thành hằng số:
$$R_{\text{on,eq}} = \frac{1}{\mu_n C_{\text{ox}}(W/L)_N \cdot (V_{DD} - V_{\text{thn}} - |V_{\text{thp}}|)}$$

### 2.3. Ba nguyên nhân khiến $R_{\text{on,eq}}(V_{\text{in}})$ thực tế vẫn nhô đỉnh ở giữa dải — *From PDF*
1. **Vùng chết điện áp thấp ($V_{DD} < V_{\text{thn}} + |V_{\text{thp}}|$) [SAR-MIT, Sec. 2.1, tr. 30, Fig. 2-2]:** Đồ thị mô phỏng `Fig. 2-2` của Yip (65 nm, $V_{DD} = 0.4\text{–}1.0\text{ V}$) cho thấy ngay cả ở $V_{DD} = 1.0\text{ V}$, $R_{\text{on}}$ vẫn có đỉnh rõ quanh $V_{\text{in}}/V_{DD} \approx 0.55$; khi hạ xuống $0.8\text{ V}$ đỉnh tăng ~10×, xuống $0.6\text{ V}$ tăng ~100×.
2. **Hiệu ứng thân (*Body Effect*) [Razavi 2e, tr. 549 Footnote 4 & tr. 551–552, Eq. 13.29–13.30]:** Vì thân NMOS nối `VSS` ($V_{SB,N} = V_{\text{in}}$) và thân PMOS nối `VDD` ($|V_{SB,P}| = V_{DD} - V_{\text{in}}$) [Razavi tr. 551 Footnote 6], tại $V_{\text{in}} = V_{DD}/2$ cả $V_{\text{thn}}$ lẫn $|V_{\text{thp}}|$ đều tăng thêm $\gamma(\sqrt{2\phi_F + V_{DD}/2} - \sqrt{2\phi_F})$, thu hẹp trực tiếp $(V_{DD} - V_{\text{thn}} - |V_{\text{thp}}|)$!
   - *Kiểm chứng minh họa ở $V_{DD} = 1.0\text{ V}$ ($\gamma = 0.35, 2\phi_F = 0.7\text{ V}$, Derived):*
     - Standard-$V_t$ ($V_{\text{th0}} = 0.38\text{ V}$): tại $V_{\text{in}} = 0.5\text{ V}$, $V_{\text{th,eff}} = 0.471\text{ V} \implies V_{ov}$ chỉ còn **$29.4\text{ mV}$** (gần vùng chết!).
     - Low-$V_t$ ($V_{\text{th0}} = 0.25\text{ V}$): tại $V_{\text{in}} = 0.5\text{ V}$, $V_{\text{th,eff}} = 0.341\text{ V} \implies V_{ov} = \mathbf{159.4\text{ mV}}$ (gấp **$5.4\times$** Standard-$V_t$).
3. **Suy giảm độ linh động theo điện trường đứng [Razavi 2e, Sec. 14.1.5, tr. 584, Fig. 14.10]:** Tạo đỉnh $R_{\text{on}}$ đối xứng ở giữa dải, làm $R_{\text{on}}(t)$ biến thiên với chu kỳ gấp đôi tần số vào ($2\omega_{\text{in}}$).

### 2.4. Tại sao bắt buộc chọn $L_N = L_P = L_{\min}$? — *From PDF*
Razavi định nghĩa chỉ số phẩm chất tốc độ – độ chính xác cho công tắc lấy mẫu $F = (\tau \cdot \Delta V_{\text{CI}})^{-1}$ [Razavi 2e, Sec. 13.2.3, tr. 552, Eq. 13.31–13.34]:
$$\tau = R_{\text{on}}C_H = \frac{C_H}{\mu C_{\text{ox}}(W/L)(V_{DD}-V_{\text{in}}-V_{\text{th}})}, \qquad \Delta V_{\text{CI}} = \frac{W L C_{\text{ox}}(V_{DD}-V_{\text{in}}-V_{\text{th}})}{C_H} \implies \boxed{F = \frac{\mu}{L^2}}$$
- Ở bậc 1, tích $\tau \cdot \Delta V_{\text{CI}}$ **độc lập với $W$ và $C_H$**, chỉ cải thiện mạnh khi thu nhỏ **$L$** ($1/L^2$). Do đó luôn chọn **$L = L_{\min}$**.

### 2.5. Xung đột giữa $R_{\text{on}}$ phẳng và Triệt Charge Injection / Clock Skew — *From PDF*
1. **Triệt Charge Injection trong TG [Razavi 2e, tr. 554, Fig. 13.27]:** Để điện tích electron của NMOS ($\Delta q_1$) triệt lỗ trống của PMOS ($\Delta q_2$) cần:
   $$W_N L_N C_{\text{ox}}(V_{CK} - V_{\text{in}} - V_{\text{thn}}) = W_P L_P C_{\text{ox}}(V_{\text{in}} - |V_{\text{thp}}|)$$
   $\Rightarrow$ chỉ triệt tại **một điểm $V_{\text{in}}$ duy nhất** và yêu cầu $W_P \approx W_N$ (ngược với $W_P = (\mu_n/\mu_p)W_N$). Tương tự, **Clock Feedthrough** cũng không triệt 100% vì $W_P C_{\text{ov},P} \ne W_N C_{\text{ov},N}$ [Razavi, tr. 554].
2. **Méo do lệch pha xung `CK` / `CKb` [Razavi 2e, tr. 549–550, Fig. 13.18–13.19]:** Nếu NMOS và PMOS tắt lệch nhau $\Delta t$, mạch vẫn bám tín hiệu qua 1 transistor đơn trong khoảng $\Delta t$ với hằng số thời gian phi tuyến lớn $\rightarrow$ sinh méo. Giải pháp kinh điển của Razavi (`Fig. 13.19`, tr. 550): đặt 1 pass-gate bù trễ `G2` song song với cổng đảo `I1` để cân bằng trễ giữa `CK` và `CKb`.
3. **Cách Bottom-Plate Sampling giải phóng bài toán sizing [Razavi 2e, Sec. 13.3.1, tr. 555–556, Fig. 13.31–13.32]:** Khi khóa nối nút chung (`Vcm` bản trên) mở **trước** khóa nối `Vin` (bản dưới), điện tích phun ra của khóa bản trên là hằng số (do điện áp cố định tại $V_{\text{cm}}$, không phụ thuộc $V_{\text{in}}$) và bị khử bởi cấu trúc vi sai; còn điện tích phun của khóa bản dưới không chảy vào bản trên thả nổi được.

### 2.6. Phương trình định lượng Méo hài $HD_3$ của TG — *From PDF & Derived*
Từ phân tích Fourier $R_{\text{on}}(t) = R_0 + R_1\cos\omega_0 t + R_2\cos(2\omega_0 t) + \dots$ [Razavi 2e, Sec. 14.1.5, tr. 585, Eq. 14.47–14.49]:
- Trong mạch vi sai, hài chẵn ($R_1 \to HD_2$) bị triệt tiêu; hài lẻ bậc 3 sinh bởi biên độ đỉnh nhô đối xứng $R_2$ còn tồn tại:
  $$HD_3 \approx \frac{1}{2}\,R_2\,C_{\text{tot}}\,\omega_{\text{in}} \qquad \text{(tỉ số biên độ; dạng công suất trong Eq. 14.49: } \text{THD} = \frac{R_1^2 + R_2^2}{4}C_{\text{tot}}^2\omega_{\text{in}}^2\text{)}$$
- Theo nguyên tắc `SAR-MIT` Sec. 4.2.1 (`tr. 65`): *THD của mạng lấy mẫu phải tốt hơn SNDR mục tiêu ít nhất $10\text{ dB}$* (10-bit SQNR $= 61.96\text{ dB} \implies$ cần $HD_3 \le -72\text{ dB}$, hoặc nới lỏng $-65\text{ dB}$).

**Bảng ngân sách $R_{\text{on,settle}}$ ($t_{\text{samp}} = 5\text{ ns}, 7.625\,\tau$) & Biên độ đỉnh nhô $R_{2,\max}$ theo Eq. (14.49) (Derived — Python Verified):**

| $C_{\text{tot}}$ / nhánh | $R_{\text{on,settle}}$ max ($5\text{ ns}$) | $R_{2,\max}$ @ $f_{\text{in}} = 1\text{ MHz}$ ($HD_3 < -65 / -72\text{ dB}$) | $R_{2,\max}$ @ $f_{\text{in}} = 5\text{ MHz}$ ($HD_3 < -65 / -72\text{ dB}$) | $R_{2,\max}$ @ $f_{\text{in}} = 20\text{ MHz}$ Nyquist ($HD_3 < -65 / -72\text{ dB}$) |
| :---: | :---: | :---: | :---: | :---: |
| **1 pF** | $< 656\;\Omega$ | $< 179 / 80\;\Omega$ | $< 35.8 / 16.0\;\Omega$ | $< 8.9 / 4.0\;\Omega$ |
| **2 pF** | $< 328\;\Omega$ | $< 89.5 / 40.0\;\Omega$ | $< 17.9 / 8.0\;\Omega$ | $< 4.5 / 2.0\;\Omega$ |
| **5 pF** | $< 131\;\Omega$ | $< 35.8 / 16.0\;\Omega$ | $< 7.2 / 3.2\;\Omega$ | $< 1.8 / 0.8\;\Omega$ |
| **10 pF** | $< 65.6\;\Omega$ | $< 17.9 / 8.0\;\Omega$ | $< 3.6 / 1.6\;\Omega$ | $< 0.9 / 0.4\;\Omega$ |
| **20 pF** | $< 32.8\;\Omega$ | $< 8.9 / 4.0\;\Omega$ | $< 1.8 / 0.8\;\Omega$ | $< 0.4 / 0.2\;\Omega$ |

> **Nhận xét quan trọng từ bảng:** Ở $f_{\text{in}} = 1\text{–}5\text{ MHz}$, một TG thiết kế tốt (`lvt` hoặc `svt` $W$ vừa phải) hoàn toàn đạt 10-bit. Nhưng tại **Nyquist $20\text{ MHz}$**, yêu cầu $R_2 < 1\text{–}2\;\Omega$ là quá khắt khe cho TG $1\text{ V}$ $\Rightarrow$ chứng minh rõ ràng vì sao khóa tổng đầu vào cần nâng cấp sang **Bootstrapped Switch** ở giai đoạn tiếp theo!

---

## 3. Đối chiếu thông số TG thực tế trong các thiết kế SAR ADC tham khảo

| Thiết kế tham khảo | Công nghệ / $V_{DD}$ | $L$ | $W_N$ | $W_P$ | Tỉ số $W_P / W_N$ | Vai trò |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| [3_2_TGswitch_mono.png](../../cadence_45nm/Circuit_Schematics/3_2_TGswitch_mono.png) | `gpdk045` (45 nm) / $1.0\text{ V}$ | $45\text{ nm}$ | $2.0\;\mu\text{m}$ | $7.2\;\mu\text{m}$ | **3.60** | Khóa `Switch NW` & khóa `Vcm` bản trên (khóa đầu vào dùng Bootstrapped) |
| [Kardonik 2013](../../references/Theses/MS_Thesis_Asynchronous_SAR_UTAustin_KARDONIK-MASTERSREPORT-2013.pdf) (Table 5.2, tr. 36) | 180 nm | $180\text{ nm}$ | $0.35\text{–}0.40\;\mu\text{m}$ | $0.75\text{–}0.85\;\mu\text{m}$ | **2.13** | Khóa `Vcm` ($S_3, S_6$) và khóa `Vin` ($S_5, S_7$) |

---

## 4. Quy trình Sizing 2 transistor ($W_N, W_P$) của TG trên `tsmc13rf` (Thực chiến Cadence)

1. **Bước 1 — Cố định $L$ và nối thân:**
   - Chọn $L_N = L_P = L_{\min}$ (`130 nm` trên `tsmc13rf`).
   - Nối bulk: **NMOS bulk $\to$ `vss`**, **PMOS bulk $\to$ `vdd`**.
   - Bắt đầu thử với **`nmos1v` + `pmos1v`**; nếu ở $V_{DD} = 1.0\text{ V}$ đỉnh $R_{\text{on}}$ tại $V_{\text{in}} = 0.5\text{ V}$ vọt quá cao so với bảng trên, chuyển sang **`nmos1vlvt` + `pmos1vlvt`** (kèm kiểm tra rò $I_{\text{off}}$ trên nút bản trên thả nổi).
2. **Bước 2 — Tìm tỉ số $W_P / W_N$ tối ưu cho `tsmc13rf` (DC Sweep $V_{\text{in}}: 0 \to 1\text{ V}$):**
   - Đặt nguồn thử nhỏ $V_{\text{ds}} = 5\text{ mV}$ qua TG đang bật (`clk = 1 V, clkb = 0 V`), quét `Vin` từ `0 V` đến `1 V`, vẽ $R_{\text{on,eq}}(V_{\text{in}}) = 5\text{ mV} / I_D$.
   - Giữ $W_N = 1\;\mu\text{m}$, quét tham số tỉ số $k = W_P / W_N \in \{2.0, 2.5, 3.0, 3.5, 4.0\}$ cho đến khi giá trị $R_{\text{on}}$ ở hai đầu $V_{\text{in}} = 0.1\text{ V}$ và $V_{\text{in}} = 0.9\text{ V}$ **bằng nhau** và đỉnh ở giữa **thấp nhất, đối xứng nhất** $\rightarrow$ chốt $k_{\text{opt}}$ của `tsmc13rf`!
3. **Bước 3 — Scale đồng thời cả $W_N$ và $W_P = k_{\text{opt}} W_N$ theo tải $C_{\text{tải}}$:**
   - **Với 3 khóa `Vcm` bản trên:** nối tiếp toàn bộ $C_{\text{tot}}$ khi lấy mẫu ở điểm cố định $V_{\text{cm}} = 0.5\text{ V}$ $\Rightarrow$ scale $W_N$ (và $W_P = k_{\text{opt}} W_N$) sao cho $R_{\text{on}}(0.5\text{ V}) < \frac{1}{2} R_{\text{on,settle}}$ (vì nối tiếp với khóa bản dưới), nhưng không to quá mức để tránh tăng điện dung ký sinh nối vào nút `to_comp_p/n`.
   - **Với khóa `VIN` & `Sb` trong `Switch NW`:** scale sao cho tổng $R_{\text{on,bot}} + R_{\text{on,top}} < R_{\text{on,settle}}$ (và cho khóa MSB `512C`: $R_{\text{on,MSB}} < \frac{t_{\text{bit,settle}}}{7.625 \times 256 C_0}$). Có thể dùng size lớn cho các bit MSB (`d9..d6`) và nhỏ hơn cho LSB (`d5..d0`) để giảm tải cho xung `S`/`Sb` và `d`/`db`.
4. **Bước 4 — Kiểm tra đồng bộ `CK`/`CKb` và thời điểm ngắt `S_top`:**
   - Đảm bảo `clk_sample_pre` (3 khóa bản trên `Vcm`) ngắt **trước** `S` (bản dưới) ít nhất vài trăm ps.
   - Đảm bảo `S` và `Sb` (cũng như `dk` và `dkb`) có độ lệch cạnh $\Delta t$ tối thiểu (tham khảo mạch bù pass-gate `Fig. 13.19` của Razavi tr. 550 khi lên mức transistor hoàn chỉnh).
