# Khảo sát chuyên sâu Tụ điện ($C_0, C_{\text{DAC}}, C_C$) & Nhiễu trong `SAR-MIT.pdf` (Marcus Yip, MIT 2009)

> **Tài liệu nguồn:** M. Yip, *"A Highly Digital, Reconfigurable and Voltage Scalable SAR ADC,"* M.S. Thesis, MIT, June 2009 — [SAR-MIT.pdf](../../references/Additional/SAR-MIT.pdf) (112 trang, tiến trình 65 nm CMOS, 5–10 bit tái cấu hình).
> **Phương pháp kiểm chứng:** Toàn bộ phương trình và con số đã được đọc trực tiếp từ ảnh trang PDF gốc (tránh lỗi OCR) và kiểm chứng lại bằng Python.

---

## 1. Phân tích chi tiết Mục 2.7 (Device Noise) & Các nguồn nhiễu khác

### 1.1. Mục 2.7 — Device Noise (`tr. 37–38`, Eq. 2.15–2.16) — *Confidence: High*
**From PDF:**
- Nguồn nhiễu thiết bị trọng yếu trong SAR ADC là **nhiễu nhiệt tích phân của công tắc MOS** trong pha lấy mẫu (*sampled thermal noise*):
  $$v_{n,\text{samp}}^2 = \frac{kT}{C_{\text{DAC}}} \qquad \text{(Eq. 2.15, tr. 37)}$$
- Để đánh giá nhiễu này có đáng kể hay không, tác giả so sánh trực tiếp với **công suất nhiễu lượng tử** $v_q^2$ của ADC $N$-bit có dải toàn thang $V_{\text{FS}}$ ($V_{\text{LSB}} = V_{\text{FS}}/2^N$):
  $$v_q^2 = \frac{V_{\text{LSB}}^2}{12} = \frac{(V_{\text{FS}}/2^N)^2}{12} \qquad \text{(Eq. 2.16, tr. 37)}$$
- **Ví dụ kiểm chứng số của tác giả (tr. 37–38):**
  - Với ADC **10-bit**, $V_{\text{FS}} = 1\text{ V}$ $\Rightarrow v_q = \mathbf{282\;\mu\text{V}_{\text{rms}}}$ *(Python kiểm chứng: $976.56 / \sqrt{12} = 281.91\;\mu\text{V}_{\text{rms}}$)*.
  - Lấy giá trị bảo thủ $C_{\text{DAC}} = 1\text{ pF}$ (tác giả nhận xét thực tế ADC 10-bit thường có $C_{\text{DAC}} \approx 5\text{–}10\text{ pF}$) $\Rightarrow v_{n,\text{samp}} = \mathbf{64.3\;\mu\text{V}_{\text{rms}}}$ *(Python kiểm chứng tại $T = 300\text{ K}$: $64.36\;\mu\text{V}_{\text{rms}}$)*.
  - **Kết luận của Mục 2.7 (`tr. 38`):** Vì $64.3\;\mu\text{V}_{\text{rms}} \ll 282\;\mu\text{V}_{\text{rms}}$, **dải động của SAR ADC 10-bit bị giới hạn bởi nhiễu lượng tử chứ không phải bởi nhiễu nhiệt $kT/C$**.
- **Hệ quả khi hạ điện áp nguồn (Sec. 3.2.4, `tr. 48–49`):** Khi giảm $V_{DD}$, dù nhiễu $kT/C$ giữ nguyên không đổi, nó vẫn chưa làm tụt SNDR đáng kể vì mạch chưa ở miền *thermal-noise limited*; yếu tố làm tụt SNDR trước là **méo hài của công tắc lấy mẫu** do $V_{ov}$ giảm.

**Derived (Lưu ý quy ước khi áp sang mạch vi sai 2 nhánh của bạn):**
- Eq. (2.15)–(2.16) viết theo quy ước **đơn cực** ($V_{\text{FS}} = 1\text{ V}$, $kT/C_{\text{DAC}}$). Với mạch **vi sai 2 nhánh** $V_{\text{FS,diff,pp}} = 2\text{ V}$ của bạn, $v_{q,\text{diff}} = 563.8\;\mu\text{V}_{\text{rms}}$ còn $v_{n,\text{diff}} = \sqrt{2kT/1\text{ pF}} = 91.0\;\mu\text{V}_{\text{rms}}$ (nhỏ hơn $6.2\times$, tương đương margin công suất $> 15.8\text{ dB}$!).

### 1.2. Các nguồn nhiễu khác đề cập trong `SAR-MIT.pdf`
- **Mục 2.8 — Substrate Noise (`tr. 38`):** Nền silicon pha tạp nặng (để chống latch-up) dẫn nhiễu chuyển mạch số (clock, I/O) sang khối analog làm biến thiên $V_T$ qua *body effect*. Giải pháp của Yip: (1) kiến trúc vi sai khử nhiễu chế độ chung, (2) cô lập khối analog trong *p-well* bao quanh bởi *n-well guard ring* (cần triple-well), (3) ngắt xung digital trong pha lấy mẫu, (4) tắt chọn lọc khối I/O.
- **Mục 4.3.1 — Comparator Kickback Noise (`tr. 68`):** Nhiễu hồi tiếp qua tụ ký sinh từ ngõ ra latch về bản trên CDAC chủ yếu mang tính chế độ chung lúc mới bắt đầu khuếch đại; khi hai nhánh tách hẳn sang 2 mức rail thì quyết định so sánh đã hoàn tất.

---

## 2. Toàn bộ các phần Tính & Thiết kế Tụ trong `SAR-MIT.pdf`

| Vị trí trong `SAR-MIT.pdf` | Nội dung & Công thức chính (From PDF) | Kiểm chứng & Ghi chú kỹ thuật (Derived) |
| :--- | :--- | :--- |
| **Sec. 2.2** (`tr. 31–32`, Eq. 2.2–2.7) | **Charge Injection & Clock Feedthrough** trên $C_{\text{SAMP}}$: $\Delta V_{\text{CI}} = \frac{k W L C_{\text{ox}}(V_{DD}-V_{\text{IN}}-V_T)}{C_{\text{SAMP}}} = V_{\text{os,CI}} + A_{\text{CI}}V_{\text{IN}}$; $\Delta V_{\text{CF}} \approx -(V_{DD}-V_{SS})\frac{C_{\text{ov}}}{C_{\text{SAMP}}}$. | $C_{\text{SAMP}}$ lớn giúp giảm sai số phun điện tích và xuyên xung; thành phần offset & CF khử được nhờ mạch vi sai, còn hệ số khuếch đại $A_{\text{CI}}$ phụ thuộc $V_{\text{IN}}$. |
| **Sec. 2.3** (`tr. 33`) | **Chọn loại tụ & Quy tắc scale kinh nghiệm:** Loại bỏ MOS varactor vì cực phi tuyến, chọn *metal-metal flux cap*. Khi thiếu dữ liệu matching, áp hệ số $\frac{1}{\sqrt{2}}$ cho mỗi thế hệ công nghệ (ví dụ $100\text{ fF}$ ở 0.13 µm $\to 100 \times (\frac{1}{\sqrt{2}})^2 = 50\text{ fF}$ ở 65 nm). | Khẳng định quy tắc **không dùng MOScap cho CDAC**; ước lượng $100\text{ fF}$ ở 0.13 µm là mức rất bảo thủ cho thiết kế cũ không hiệu chuẩn. |
| **Sec. 3.3.1** (`tr. 52`) & **Sec. 4.1** (`tr. 55–56`, Eq. 4.1–4.2) | **Tính $C_0$ từ DNL xấu nhất tất định (MSB transition):** $\text{DNL}_{\max} = (1\pm\delta)2^{N-1} - (1\mp\delta)(2^{N-1}-1) - 1 \implies \delta = \frac{\text{DNL}_{\max}}{2^N - 1}$. Tác giả sizing cho $3\sigma$ ở 8-bit ($\approx 2\sigma$ ở 9-bit, $1\sigma$ ở 10-bit) và chốt **$C_0 = 85.4\text{ fF}$**. | **Cảnh báo quan trọng:** Eq. (4.2) là cận **tất định (deterministic worst-case)** $O(1/2^N)$ — bảo thủ gấp $\sim\sqrt{2^N}$ lần so với mô hình thống kê ngẫu nhiên độc lập $O(1/\sqrt{2^N})$ (Harpe 2011, Gandara 2012, Saberi 2011), khiến $C_0$ rất lớn ($85.4\text{ fF}$). |
| **Sec. 4.1.1** (`tr. 56–58`, Eq. 4.3) | **Split-Capacitor Array:** $E_{\text{tot,UP}} = \frac{2^N}{3}[1 - (\frac{1}{4})^N] C_0 V_{\text{REF}}^2 \approx \frac{2^N}{3} C_0 V_{\text{REF}}^2$. Tách tụ MSB thành mảng con giúp giảm trung bình **37%** năng lượng chuyển mạch. | Giúp công suất chuyển mạch gần như độc lập với mã đầu ra. |
| **Sec. 4.1.2** (`tr. 58–60`, Table 4.1, Eq. 4.4) & **Sec. 5.4.1** (`tr. 88–90`, Fig. 5-9..5-11) | **4-bit Sub-DAC Interpolation & Bù ký sinh $C_P$:** Tụ ghép cầu $C_C = \frac{2^4}{2^4-1}C_0 = \frac{16}{15}C_0$, giảm tổng tụ 10-bit từ $1024C_0$ xuống $80\frac{1}{15}C_0$ (**giảm 12.8×**). Để bù suy hao do ký sinh bản trên Sub-DAC $C_P$, nhân $C_C$ với $R_{\text{TP}} = 1 + \frac{C_P}{C_{\text{subDAC}}}$ (Eq. 4.4). | Kiểm chứng Python: $1024 \times 85.4 = 87.45\text{ pF} \to 80.067 \times 85.4 = 6.84\text{ pF}$ (12.79×); $C_{\text{subDAC}} = 16 \times 85.4 = 1366.4\text{ fF}$, $C_P = 396\text{ fF} \Rightarrow R_{\text{TP}} = 1.29$. Ở Sec. 5.4.1 (`tr. 90`), Yip cố tình chọn $C_C$ hơi nhỏ hơn mức tối ưu $98.5\text{ fF}$ để tránh gai DNL âm $< -1\text{ LSB}$ (mất mã). |
| **Sec. 4.1.4** (`tr. 63–65`, Table 4.3) | **DAC Layout:** Common-centroid khử gradient bậc 1, vòng dummy nối đất, kỹ thuật *equal-edge ratio common centroid* cho các tụ MSB, và lớp *electrostatic shield* giữa dây bản trên & bản dưới. | Rất hữu ích khi sau này bạn sang Phase 4 (Layout mảng `mimcap`). |
| **Sec. 4.2.1** (`tr. 65–67`, Eq. 4.5) | **RC Settling trên $C_{\text{DAC}}$:** $t_{\text{settle}} = \tau\ln\!\left(\frac{1}{1-x}\right)$. Với 10-bit ($1/1024 \Rightarrow x \approx 99.9\%$): $t_{\text{settle}} = \mathbf{6.9\,\tau}$. | Kiểm chứng Python: $\ln(1024) = 6.931\,\tau$ (cho sai số $<1\text{ LSB}$); nếu chặt hơn $<0.5\text{ LSB}$ thì cần $\ln(2048) = 7.625\,\tau$. |
| **Sec. 4.3.3** (`tr. 72`, Fig. 4-18) | **Tụ bù Offset Comparator 4-bit:** Thay vì dùng tụ $2\text{ fF}$ quá gần ký sinh, mắc nối tiếp tụ $C_c = 50.3\text{ fF}$ để nâng tụ đơn vị lên $C_u = 5.4\text{ fF}$. | Mẹo hay dùng tụ nối tiếp khi cần tụ tương đương nhỏ hơn $C_{\min}$ của PDK. |

---

## 3. Nhận xét tổng hợp cho thiết kế 10-bit trên `tsmc13rf` của bạn

1. **Điều nên học từ `SAR-MIT.pdf`:**
   - Lập luận **Mục 2.7 (`tr. 37–38`)** cực kỳ gọn và thuyết phục để đưa vào báo cáo: ở 10-bit ($V_{\text{FS}} \ge 1\text{ V}$), chỉ cần $C_{\text{DAC}} \ge 1\text{ pF}$ thì $v_{n,\text{samp}} = 64.3\;\mu\text{V}_{\text{rms}} \ll v_q = 282\;\mu\text{V}_{\text{rms}}$, nên **nhiễu nhiệt $kT/C$ không phải giới hạn chính** — matching & độ tuyến tính công tắc mới là yếu tố quyết định.
   - Kỹ thuật **bù ký sinh $R_{\text{TP}}$** (Eq. 4.4) và cảnh báo **chọn $C_C$ hơi nhỏ hơn tối ưu để tránh DNL âm gây mất mã** (`tr. 90`) rất đáng giá nếu sau này bạn làm mảng *bridge/sub-DAC* cho 12-bit.
2. **Điều KHÔNG nên chép máy móc từ `SAR-MIT.pdf`:**
   - **Không dùng Eq. (4.2) ($\delta = \frac{\text{DNL}_{\max}}{2^N - 1}$) để định cỡ $C_0$**, vì đó là cận tất định quá bi quan dẫn đến $C_0 = 85.4\text{ fF}$ (buộc Yip phải xây thêm Sub-DAC rất nhạy ký sinh). Thay vào đó hãy dùng mô hình thống kê $3\sigma$ vi sai của **Harpe (2011) / Saberi (2011)**: $\frac{\sigma_C}{C} < \frac{\sqrt{2}}{6\cdot 2^{N/2}} = 0.737\%$ (10-bit).
