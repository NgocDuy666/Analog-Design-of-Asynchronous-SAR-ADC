# Literature Review: Tính toán Tụ Đơn vị ($C_0$) cho CDAC SAR ADC theo Kiến trúc & Tiêu chí Thiết kế

> **Phạm vi khảo sát:** Tổng hợp hệ thống (Tier-4 Academic Literature Review) từ **9 bài báo IEEE JSSC / TCAS-I (Tier 2)** có DOI xác thực, **4 luận văn/luận án (MIT, UT Austin, Cambridge)** và **1 sổ tay kỹ thuật nội bộ** trong [references](../../references).
> **Độ tin cậy tổng thể:** **High** đối với khung 5 tiêu chí và định luật giới hạn ($kT/C$, Pelgrom/Shyu, Saberi); **Medium** đối với các giá trị $C_{0,\text{mismatch}}$ định lượng cụ thể trên `tsmc13rf` (vì cần thay đúng hệ số $K_C$, $C_{\text{dens}}$, $C_{\min}$ từ file model PDK thực tế).

---

## 1. Tóm tắt điều hành (Executive Summary)

Trong toàn bộ tài liệu IEEE JSSC/TCAS-I từ 1984 đến nay, tụ đơn vị $C_0$ (hay $C_u$) **không bao giờ được tính từ một phương trình đơn lẻ**, mà là nghiệm giao của **3 cận dưới (Lower Bounds)** và **3 cận trên (Upper Bounds)** [\[1\]](#s1)[\[3\]](#s3)[\[7\]](#s7)[\[8\]](#s8)[\[11\]](#s11):

$$C_{0,\min} = \max\!\Big(C_{0,\text{thermal}},\; C_{0,\text{mismatch}},\; C_{0,\text{DRC/parasitic}}\Big) \;\le\; C_0 \;\le\; \min\!\Big(C_{0,\text{settling}},\; C_{0,\text{power}},\; C_{0,\text{area}}\Big)$$

Ba kết luận có giá trị thiết kế lớn nhất rút ra từ khảo sát:

1. **Ở 10-bit ($V_{\text{FS,diff,pp}} = 2\text{ V}$), nhiễu nhiệt $kT/C$ KHÔNG phải nút thắt** (chỉ đòi $C_0 \ge 0.256\text{ fF}$ để giữ margin $10\text{ dB}$ trên SQNR 10-bit) — **Confidence: High** (Derived, khớp [\[11\]](#s11)[\[13\]](#s13)). Nút thắt thật sự nằm ở **Mismatch Pelgrom** ($\sim 1\text{–}7\text{ fF}$ cho MIM 0.13 µm) và **$C_{\min}$ theo DRC của PDK** [\[4\]](#s4)[\[7\]](#s7)[\[14\]](#s14).
2. **Nghịch lý Tụ cầu suy giảm (Saberi 2011):** Trong miền giới hạn bởi mismatch (chưa hiệu chuẩn số), mảng **Bridge/Attenuation-Cap** dù giảm $16\text{–}32\times$ số lượng tụ nhưng buộc phải phóng to $C_0$ lên tương ứng ($\sim 31\times$ ở chia 5M+5L) để giữ cùng $\sigma_{\text{DNL}}$, khiến tổng điện dung $C_{\text{tot}}$ và công suất gần như **không giảm** so với mảng nhị phân thuần [\[8\]](#s8)[\[13\]](#s13) — **Confidence: High**.
3. **Lộ trình hợp lý nhất cho bài toán 10-bit $\to$ 12-bit @ 40 MHz trên `tsmc13rf`:**
   - Giai đoạn 10-bit không hiệu chuẩn: cửa sổ tối ưu vật lý là **$C_0 \in [2\text{ fF},\; 5\text{ fF}]$** (hoặc $C_0 = C_{\min,\text{DRC}}$ nếu dùng `mimcap` chuẩn có $C_{\min}$ lớn hơn, kèm lưu ý giảm tạm $f_s$ hoặc chuyển sang **Monotonic** [\[4\]](#s4) / **$V_{\text{cm}}$-based** [\[6\]](#s6)).
   - Giai đoạn 12-bit (`64.368 dB SNDR w/ Digital Cal.`): đi theo trường phái JSSC hiện đại — chọn $C_0$ nhỏ sát vùng $kT/C$ + kháng ký sinh (custom MOM $2\text{–}5\text{ fF}$) rồi dùng **hiệu chuẩn số (Digital Calibration / Redundancy)** khử mismatch [\[5\]](#s5)[\[9\]](#s9)[\[13\]](#s13).

---

## 2. Phân tích 5 tiêu chí tính $C_0$ chuẩn IEEE (From Literature & Derived)

> **Quy ước tách lớp (`GEMINI.md`):** Các công thức có trích dẫn `[#]` là **From Literature**; các kết quả số áp dụng cho $N = 10$, $V_{\text{ref},p} = 1.0\text{ V}$, $V_{\text{ref},n} = 0\text{ V}$ ($V_{\text{FS,diff,pp}} = 2.0\text{ V}$), $T = 300\text{ K}$, $f_s = 40\text{ MHz}$ là **Derived** (đã kiểm chứng số bằng Python).

### Tiêu chí 1 — Cận dưới Nhiễu nhiệt ($kT/C$ Thermal Noise) — *Confidence: High*
- **Cơ sở nguồn:** Công suất nhiễu lấy mẫu trên mỗi nhánh $C_{\text{tot}}$ là $kT/C_{\text{tot}}$; với kiến trúc vi sai hoàn toàn 2 nhánh độc lập, tổng công suất nhiễu nhiệt vi sai quy đổi đầu vào là $P_{\text{th}} = 2kT/C_{\text{tot}}$ [\[11\]](#s11)[\[14\]](#s14).
  - Gandara (2012, Eq. 1.30, p. 15) đặt điều kiện $P_{\text{th}} < P_q$ với quy ước dải toàn thang $V_{\text{ref}}$: $C_T > \frac{24 kT \cdot 2^{2N}}{V_{\text{ref}}^2}$ [\[11\]](#s11).
  - Bagheri (2019, Table 6.4, p. 123) chỉ ra ở $N = 10$, để tổn hao do riêng $kT/C$ $\le 0.4\text{ bit}$ ENOB chỉ cần $C_0 \ge 0.06\text{ fF}$ [\[13\]](#s13).
- **Công thức tổng quát theo mục tiêu $\text{SNR}_{\text{th}}$ (Derived):** Với sóng sin toàn thang vi sai $P_{\text{sig}} = V_{\text{FS,diff,pp}}^2 / 8$:
  $$C_{\text{tot}} \ge \frac{16\,kT \cdot 10^{\text{SNR}_{\text{th,dB}}/10}}{V_{\text{FS,diff,pp}}^2}, \qquad C_{0,\text{thermal}} = \frac{C_{\text{tot}}}{K_{\text{eff}}}$$
  trong đó $K_{\text{eff}}$ là số tụ đơn vị hiệu dụng mỗi nhánh ($1024$ với nhị phân 10-bit; $512$ với Monotonic/$V_{\text{cm}}$-based; $\sim 32$ với Bridge-Cap 5M+5L).
- **Số kiểm chứng cho $V_{\text{FS,diff,pp}} = 2\text{ V}, T = 300\text{ K}$ (Derived):**
  - Muốn nền nhiệt đạt $\text{SNR}_{\text{th}} = 72\text{ dB}$ (dư $10\text{ dB}$ trên $\text{SQNR}_{10\text{b}} = 61.96\text{ dB}$): $C_{\text{tot}} \ge \mathbf{262.6\text{ fF}} \Rightarrow C_{0,\text{thermal}} \ge \mathbf{0.256\text{ fF}}$ (binary) hoặc $0.513\text{ fF}$ (monotonic).
  - Ngay cả mục tiêu cuối 12-bit (`64.368 dB SNDR` + $10\text{ dB}$ margin $= 74.4\text{ dB}$): $C_{\text{tot}} \ge \mathbf{456.3\text{ fF}}$.

### Tiêu chí 2 — Cận dưới Sai lệch tụ (Pelgrom / Shyu Mismatch: $3\sigma$ DNL & INL) — *Confidence: High*
- **Mô hình vật lý (From Literature):** Shyu, Temes & Krummenacher (*IEEE JSSC* 1984) [\[1\]](#s1) và Verma & Chandrakasan (*IEEE JSSC* 2007) [\[3\]](#s3) mô hình hóa độ lệch chuẩn matching giữa **hai tụ giống nhau** (pairwise matching) theo diện tích $A_u = W \cdot L$:
  $$\sigma_{\text{pair}} = \sigma\!\left(\frac{\Delta C}{C}\right)_{\text{pair}} = \frac{K_C}{\sqrt{A_u}} = \frac{K_C}{\sqrt{C_0 / C_{\text{dens}}}}$$
  Kardonik (2013, p. 11) mở rộng tổng quát hơn: $\sigma(C_0)/C_0 \propto C_0^{-\alpha}$ với $\alpha = 1/2$ khi sai lệch do bề dày oxit/diện tích và $\alpha = 3/4$ khi hiệu ứng cạnh viền (edge/LER) chi phối [\[12\]](#s12).
- **Quy đổi chuẩn giữa thông số Foundry ($\sigma_{\text{pair}}$) và tụ đơn ($\sigma_u/C_0$) (From Literature):** Harpe et al. (*IEEE JSSC* 2011, p. 1588, Eq. 8–10) chỉ rõ độ lệch chuẩn của **1 tụ đơn** so với trung bình nhỏ hơn matching từng cặp đúng hệ số $\sqrt{2}$ [\[7\]](#s7):
  $$\frac{\sigma_u}{C_0} = \frac{\sigma_{\text{pair}}}{\sqrt{2}} = \frac{K_C}{\sqrt{2\,A_u}}$$
- **Điều kiện yield $3\sigma$ (99.73%) cho CDAC vi sai nhị phân (Harpe 2011, Eq. 8–10 [\[7\]](#s7)):**
  $$3\sigma_{\text{DNL,mid}} < \frac{1}{2}\text{ LSB}, \qquad \sigma_{\text{DNL,mid}} = \sqrt{\frac{2^N - 1}{2}}\cdot\frac{\sigma_u}{C_0}, \qquad \sigma_{\text{INL,mid}} = \sqrt{2^{N-3}}\cdot\frac{\sigma_u}{C_0}$$
  *(Lưu ý: với bản đơn cực như Gandara 2012 Eq. 1.32–1.33 [\[11\]](#s11), cả $\sigma_{\text{DNL}}$ và $\sigma_{\text{INL}}$ lớn hơn $\sqrt{2}$ lần vì chỉ có 1 nhánh.)*
- **Giải trực tiếp ra $C_{0,\text{mismatch}}$ (Derived):**
  $$C_{0,\text{mismatch}} \ge C_{\text{dens}} \cdot \left(\frac{K_C}{\sigma_{\text{pair,max}}}\right)^2$$
  Với $N = 10$ vi sai nhị phân: $\sigma_u/C_0 < \mathbf{0.737\%} \iff \sigma_{\text{pair,max}} < \mathbf{1.042\%}$.

### Tiêu chí 3 — Cận dưới Ký sinh dây nối & Luật DRC PDK ($C_{\min}$) — *Confidence: High*
- Harpe (2011, p. 1587) chứng minh thực nghiệm trên 90 nm: dù $C_0 = 0.5\text{ fF}$ ($C_{\text{DAC}} = 126\text{ fF}$), riêng điện dung ký sinh dây nối layout đã đạt $251\text{ fF}$ ($2\times$ điện dung hữu ích) $\Rightarrow$ thu nhỏ $C_0$ dưới ngưỡng ký sinh làm mất lợi ích công suất và tăng nhạy cảm với sai lệch layout [\[7\]](#s7).
- LAT ADC Handbook (Slides 265, 268) ghi nhận bài học thực tế: buộc phải nâng $C_0$ từ `6 fF` lên `22 fF` để đảm bảo ổn định sản xuất hàng loạt trước mismatch và ký sinh [\[14\]](#s14).
- Liu et al. (2010, pp. 736–737, tiến trình 0.13 µm — cùng node `tsmc13rf`) phải bỏ MIM cap chuẩn ở bản mẫu 1 để chuyển sang custom multi-layer MOM sandwich ($3.3\times 3.3\;\mu\text{m}^2$, $C_0 = 4.8\text{ fF}$) vì kích thước MIM quá lớn [\[4\]](#s4).

### Tiêu chí 4 — Cận trên Thời gian xác lập (RC Settling) & Kích thước công tắc — *Confidence: High*
- Để sai số xác lập RC $< 0.5\text{ LSB}$ cho $N$-bit (Derived; phù hợp Gandara 2012, Eq. 1.34 [\[11\]](#s11)):
  $$t_{\text{settle}} \ge (N + 1)\ln(2)\cdot R_{\text{on}} C_{\text{eq}} \approx \mathbf{7.625\,\tau} \quad (N = 10)$$
- $C_0$ tăng tuyến tính làm $R_{\text{on,max}}$ giảm nghịch đảo $\Rightarrow$ công tắc TG / Bootstrapped phải tăng bề rộng $W$, kéo theo tăng *charge injection*, *clock feedthrough* và tải cho mạch tạo xung.

### Tiêu chí 5 — Cận trên Công suất chuyển mạch ($P_{\text{DAC}}$) & Tải bộ đệm — *Confidence: High*
- Công suất chuyển mạch trung bình $P_{\text{DAC}} = E_{\text{avg}} \cdot f_s \propto 2^N C_0 V_{\text{ref}}^2 f_s$ [\[2\]](#s2)[\[4\]](#s4)[\[6\]](#s6)[\[8\]](#s8):
  - Conventional 10-bit vi sai: $E_{\text{avg}} \approx 1365.3\,C_0 V_{\text{ref}}^2$ [\[4\]](#s4).
  - Split-Cap Array (Ginsburg 2007): giảm **37%** ($\approx 853.3\,C_0 V_{\text{ref}}^2$) [\[2\]](#s2)[\[4\]](#s4)[\[10\]](#s10).
  - Monotonic Switching (Liu 2010): giảm **81%** ($\approx 255.5\,C_0 V_{\text{ref}}^2$) [\[4\]](#s4).
  - $V_{\text{cm}}$-Based / MCS (Zhu 2010): giảm **~87.5%** ($\approx 170.2\,C_0 V_{\text{ref}}^2$) [\[6\]](#s6).
- Ngoài ra, $C_{\text{tot}}$ chính là tải điện dung trực tiếp mà **input driver** và **reference buffer** phải nạp đủ chính xác $N$-bit trong mỗi chu kỳ lấy mẫu/chuyển đổi [\[13\]](#s13)[\[14\]](#s14).

---

## 3. So sánh định lượng cách tính $C_0$ theo 6 kiến trúc CDAC (Derived — Python Verified)

Bảng dưới đây chạy cùng một bộ điều kiện tham chiếu: **$N = 10\text{ bit}$, vi sai hoàn toàn, $V_{\text{FS,diff,pp}} = 2\text{ V}$, $f_s = 40\text{ MHz}$, $\text{SNR}_{\text{th}} = 72\text{ dB}$ ($C_{\text{tot,th}} = 262.6\text{ fF}$)**, yêu cầu **$3\sigma_{\text{DNL}} < 0.5\text{ LSB}$ & $3\sigma_{\text{INL}} < 0.5\text{ LSB}$** (không hiệu chuẩn số), với thông số MIM 0.13 µm đại diện $K_C = 1.5\%\cdot\mu\text{m}$, $C_{\text{dens}} = 1.5\text{ fF}/\mu\text{m}^2$ *(cần thay bằng đúng $K_C, C_{\text{dens}}$ của `tsmc13rf`)*:

| Kiến trúc CDAC (Nguồn chuẩn) | Số tụ / nhánh ($K_{\text{eff}}$) | $C_{0,\text{th}}$ (fF) | $\sigma_u/C_0$ max (%) | $\sigma_{\text{pair}}$ max (%) | $C_{0,\text{match}}$ (fF) | $C_{\text{tot}}$ / nhánh (pF) | $P_{\text{DAC}}$ @ 40 MHz (µW) | Nhận xét cốt lõi |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Conventional Binary** [\[7\]](#s7)[\[11\]](#s11)[\[12\]](#s12) | 1024 | 0.256 | 0.737% *(DNL)* | 1.042% | **3.11** | **3.18** | 169.7 | Đơn giản nhất, giữ $V_{\text{cm}}$ cố định suốt bit cycling |
| **Split-Cap Array** (Ginsburg [\[2\]](#s2)) | 1024 | 0.256 | 0.737% *(DNL)* | 1.042% | **3.11** | **3.18** | 106.1 | Giữ nguyên $C_0$ & $C_{\text{tot}}$, giảm 37% năng lượng chuyển mạch |
| **Monotonic** (Liu [\[4\]](#s4)) | 512 | 0.513 | 0.521% *(DNL)* | 0.737% | **6.21** | **3.18** | **63.5** | Nếu *mismatch-limited*: $C_0$ tăng $2\times$ nên $C_{\text{tot}}$ không đổi nhưng $P_{\text{DAC}}$ vẫn giảm $2.7\times$; nếu *DRC-limited* ($C_{\min}$ lớn): giảm thật $2\times$ $C_{\text{tot}}$ & 81% $P_{\text{DAC}}$ |
| **$V_{\text{cm}}$-Based / MCS** (Zhu [\[6\]](#s6)) | 512 | 0.513 | 0.521% *(DNL)* | 0.737% | **6.21** | **3.18** | **42.3** | Giữ $V_{\text{cm}}$ ổn định tốt hơn Monotonic, công suất nhỏ nhất ($4\times$ thấp hơn conventional) |
| **Segmented 4T + 6B** [\[8\]](#s8)[\[13\]](#s13) | 1024 | 0.256 | **1.473%** *(INL)* | **2.083%** | **0.78** | **0.80** | **42.5** | Mã nhiệt kế triệt DNL nên INL làm chủ $\Rightarrow$ $C_0$ và $C_{\text{tot}}$ giảm **$4\times$**! Đổi lại thêm bộ giải mã 4-to-15 & routing |
| **Bridge-Cap 5M + 5L** [\[8\]](#s8)[\[13\]](#s13) | ~32 *(hiệu dụng)* | 8.206 | **0.132%** *(MSB)* | **0.187%** | **96.4** | **3.09** | 164.6 | **Minh chứng định lý Saberi (2011):** chưa tính sai lệch tụ cầu $C_B$ và ký sinh $C_{p,\text{LSB}}$ đã phải phóng to $C_0$ lên $31\times$ $\Rightarrow$ không tiết kiệm $C_{\text{tot}}$/công suất nếu không hiệu chuẩn số |

---

## 4. Điểm tranh luận, Bẫy thiết kế & Lỗi cần tránh trong tài liệu (Contested Claims & Pitfalls)

1. **Bẫy dùng công thức tất định (Deterministic) thay vì thống kê (Statistical):**
   - Yip (2009, MIT, Eq. 4.2, p. 56) dùng $\delta = \text{DNL}_{\max}/(2^N - 1)$ [\[10\]](#s10) — giả định mọi tụ MSB lệch cùng dấu $+\delta$ và mọi tụ LSB lệch $-\delta$, chặt hơn thống kê Harpe/Gandara đúng hệ số $\sim \sqrt{2^N}$ ($\sim 32\times$ ở 10-bit!), khiến $C_0$ phình tới $85.4\text{ fF}$. Chỉ dùng công thức thống kê $3\sigma$ cho random mismatch và dùng layout *common-centroid* để triệt gradient có hệ thống [\[7\]](#s7)[\[11\]](#s11).
2. **Lỗi in trong luận án Cambridge (Bagheri 2019, p. 37, Eq. 3.5):**
   - Eq. (3.4) viết đúng $\sigma_{\text{DNL,max}} \approx 2^{N/2}\frac{\sigma_C}{C}$, nhưng Eq. (3.5) in nhầm thành $\frac{\sigma_C}{C} < \frac{2^{N/2}}{3}\text{ LSB}$ [\[13\]](#s13). Biểu thức đúng giải từ $3\sigma_{\text{DNL,max}} < 0.5\text{ LSB}$ là **$\frac{\sigma_C}{C} < \frac{1}{6 \cdot 2^{N/2}}$**.
3. **Nhầm lẫn hệ số $\sqrt{2}$ giữa $\sigma_{\text{pair}}$ của Foundry và $\sigma_u/C_0$:**
   - Nhiều tài liệu lấy thẳng $\sigma_{\text{pair}}$ của foundry thay vào $\sigma_u/C_0$ (dẫn đến định cỡ $C_0$ lớn hơn mức cần thiết đúng $2\times$). Harpe (2011, p. 1588) [\[7\]](#s7) chuẩn hóa rõ $\sigma_u/C_0 = \sigma_{\text{pair}}/\sqrt{2}$.
4. **Nhầm lẫn giữa miền *Mismatch-Limited* và miền *DRC-Limited*:**
   - Định lý Saberi (2011) [\[8\]](#s8) đúng khi $C_0$ chọn tự do theo matching ($3\text{–}6\text{ fF}$). Tuy nhiên khi PDK ép $C_{\min}$ lớn (ví dụ MIM $20\text{–}30\text{ fF}$, vốn đã thừa matching), chuyển sang **Monotonic** hoặc **$V_{\text{cm}}$-based** vẫn giảm thực chất $2\times$ $C_{\text{tot}}$ và $81\text{–}87\%$ công suất ngay lập tức!

---

## 5. Bảng Nguồn Tham khảo (Verified Bibliography & Authority Tiers)

| ID | Trích dẫn đầy đủ | Tier | DOI / Đường dẫn xác thực | Vai trò trong khảo sát |
| :---: | :--- | :---: | :--- | :--- |
| <a id="s1"></a>**[1]** | J.-B. Shyu, G. C. Temes, F. Krummenacher, *"Random Error Effects in Matched MOS Capacitors and Current Sources,"* IEEE JSSC, vol. 19, no. 6, pp. 948–955, Dec. 1984. | **Tier 2** | [doi:10.1109/JSSC.1984.1052250](https://doi.org/10.1109/JSSC.1984.1052250) | Mô hình vật lý gốc về sai lệch ngẫu nhiên tụ tích hợp theo diện tích & cạnh viền. |
| <a id="s2"></a>**[2]** | B. P. Ginsburg & A. P. Chandrakasan, *"500-MS/s 5-bit ADC in 65-nm CMOS With Split Capacitor Array DAC,"* IEEE JSSC, vol. 42, no. 4, pp. 739–747, Apr. 2007. | **Tier 2** | [doi:10.1109/JSSC.2007.892169](https://doi.org/10.1109/JSSC.2007.892169) | Đề xuất Split-Capacitor Array giảm 37% năng lượng chuyển mạch. |
| <a id="s3"></a>**[3]** | N. Verma & A. P. Chandrakasan, *"An Ultra Low Energy 12-bit Rate-Resolution Scalable SAR ADC for Wireless Sensor Nodes,"* IEEE JSSC, vol. 42, no. 6, pp. 1196–1205, June 2007. | **Tier 2** | [doi:10.1109/JSSC.2007.897157](https://doi.org/10.1109/JSSC.2007.897157) | Định cỡ $C_0$ theo Pelgrom cho 12-bit không hiệu chuẩn nặng. |
| <a id="s4"></a>**[4]** | C.-C. Liu et al., *"A 10-bit 50-MS/s SAR ADC With a Monotonic Capacitor Switching Procedure,"* IEEE JSSC, vol. 45, no. 4, pp. 731–740, Apr. 2010. | **Tier 2** | [doi:10.1109/JSSC.2010.2042254](https://doi.org/10.1109/JSSC.2010.2042254) · [Local PDF](../../references/Papers/2010_JSSC_Liu__A%2010-bit%2050-MSs%20SAR%20ADC%20With%20a%20Monotonic%20Capacitor%20Switching.pdf) | 10-bit 50 MS/s trên **0.13 µm** ($C_0 = 4.8\text{ fF}$ MOM, giảm 50% tụ & 81% năng lượng). |
| <a id="s5"></a>**[5]** | M. van Elzakker et al., *"A 10-bit Charge-Redistribution ADC Consuming 1.9 µW at 1 MS/s,"* IEEE JSSC, vol. 45, no. 5, pp. 1007–1015, May 2010. | **Tier 2** | [doi:10.1109/JSSC.2010.2043893](https://doi.org/10.1109/JSSC.2010.2043893) | Trường phái ép $C_0$ sát giới hạn $kT/C$ & matching đạt 4.4 fJ/c.s. |
| <a id="s6"></a>**[6]** | Y. Zhu et al., *"A 10-bit 100-MS/s Reference-Free SAR ADC in 90 nm CMOS,"* IEEE JSSC, vol. 45, no. 6, pp. 1111–1121, June 2010. | **Tier 2** | [doi:10.1109/JSSC.2010.2048498](https://doi.org/10.1109/JSSC.2010.2048498) | Sơ đồ $V_{\text{cm}}$-based / Merged Capacitor Switching (giảm 50% tụ & ~87.5% năng lượng). |
| <a id="s7"></a>**[7]** | P. J. A. Harpe et al., *"A 26 µW 8 bit 10 MS/s Asynchronous SAR ADC for Low Energy Radios,"* IEEE JSSC, vol. 46, no. 7, pp. 1585–1595, July 2011. | **Tier 2** | [doi:10.1109/JSSC.2011.2143870](https://doi.org/10.1109/JSSC.2011.2143870) · [Local PDF](../../references/Papers/2011_JSSC_Harpe_A%2026%20++W%208%20bit%2010%20Msps%20asynchronous%20SAR%20ADC%20for%20low%20energy%20radios.pdf) | Công thức chuẩn $3\sigma_{\text{DNL,mid}}$ vi sai, quy đổi $\sqrt{2}$ từ $\sigma_{\text{pair}}$, và ảnh hưởng ký sinh dây nối layout (pp. 1587–1588). |
| <a id="s8"></a>**[8]** | M. Saberi, R. Lotfi, K. Mafinezhad, W. A. Serdijn, *"Analysis of Power Consumption and Linearity in Capacitive Digital-to-Analog Converters Used in Successive Approximation ADCs,"* IEEE TCAS-I, vol. 58, no. 8, pp. 1736–1748, Aug. 2011. | **Tier 2** | [doi:10.1109/TCSI.2011.2107214](https://doi.org/10.1109/TCSI.2011.2107214) | Phân tích toàn diện $\sigma_{\text{DNL}}, \sigma_{\text{INL}}$, công suất & nghịch lý Bridge-Cap. |
| <a id="s9"></a>**[9]** | C.-C. Liu et al., *"A 10-bit 320-MS/s Low-Cost SAR ADC for IEEE 802.11ac Applications in 20-nm CMOS,"* IEEE JSSC, 2015. | **Tier 2** | [doi:10.1109/JSSC.2015.2466475](https://doi.org/10.1109/JSSC.2015.2466475) · [Local PDF](../../references/Papers/2015_JSSC_Liu_10bit%20320MSps%20SAR%20for%2080211ac%20in%2020%20nm%20CMOS.pdf) | Redundancy giúp giảm áp lực settling nhưng không làm giảm yêu cầu mismatch $C_0$ (p. 4). |
| <a id="s10"></a>**[10]** | M. Yip, *"A Highly Digital, Reconfigurable and Voltage Scalable SAR ADC,"* M.S. Thesis, MIT, 2009. | **Tier 2–3** | [SAR-MIT.pdf](../../references/Additional/SAR-MIT.pdf) | Khảo sát $C_0$ qua các node công nghệ (p. 33) và cận tất định $\delta$ (p. 56, Eq. 4.1–4.2). |
| <a id="s11"></a>**[11]** | M. Gandara, *"SAR-Assisted Pipeline ADC,"* M.S. Report, UT Austin, 2012. | **Tier 2–3** | [gandara_report_20129.pdf](../../references/Theses/MS_Thesis_SAR_Pipeine_Texas_Austin_gandara_report_20129.pdf) | Công thức $kT/C$ Eq. (1.30), $\sigma_{\text{DNL}}$ / $\sigma_{\text{INL}}$ đơn cực Eq. (1.31)–(1.33) (pp. 15–16). |
| <a id="s12"></a>**[12]** | O. Kardonik, *"A Study of SAR ADC and Implementation of 10-bit Asynchronous Design,"* M.S. Report, UT Austin, 2013. | **Tier 2–3** | [KARDONIK-MASTERSREPORT-2013.pdf](../../references/Theses/MS_Thesis_Asynchronous_SAR_UTAustin_KARDONIK-MASTERSREPORT-2013.pdf) | Tỉ lệ sai số MSB $\propto C_0^{-\alpha}$ (p. 11) và thiết kế 10-bit $C_0 = 1\text{ fF}$ (p. 34). |
| <a id="s13"></a>**[13]** | M. Bagheri, *"Design Techniques for High-Performance SAR A/D Converters,"* Ph.D. Thesis, Univ. of Cambridge, 2019. | **Tier 2** | [SAR.pdf](../../references/Additional/SAR.pdf) | So sánh Thermometer/Binary/Bridge/C-2C (pp. 36–38) và bảng tối ưu $C_u$ có/không hiệu chuẩn (p. 123, Tables 6.3–6.4). |
| <a id="s14"></a>**[14]** | LAT Semiconductor, *ADC Handbook (English, Rev. 10)*. | **Tier 3** | [LAT-Confidential-ADC_Handbook_English_Rev10.pptx](../../references/Additional/LAT-Confidential-ADC_Handbook_English_Rev10.pptx) | Quy chuẩn thực chiến $kT/C$ (Slide 25) và bài học nâng $C_0$ `6 fF → 22 fF` (Slides 265, 268). |
