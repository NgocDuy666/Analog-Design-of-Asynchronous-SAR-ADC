# Chứng minh chi tiết từng bước Công thức Sai lệch Tụ ($\sigma_{\text{DNL,max}}$) cho Binary-Weighted Capacitive DAC

> **Phạm vi tài liệu:** Giải thích bản chất vật lý (*Mismatch*, *DNL*, chuẩn $3\sigma$) và chứng minh đầy đủ từng dòng đại số cho **Binary-Weighted CDAC** ở cả hai cấu trúc **Đơn cực (Single-Ended)** và **Vi sai hoàn toàn (Fully Differential)**, từ ví dụ cụ thể 3-bit đến tổng quát $N$-bit và quy đổi sang tụ đơn vị $C_0$.  
> **Nguồn đối chiếu chính:**  
> - P. J. A. Harpe et al., *IEEE JSSC*, vol. 46, no. 7, pp. 1585–1595, July 2011 — Sec. III-C, p. 1588, Eq. (8)–(10) ([Local PDF](../../references/Papers/2011_JSSC_Harpe_A%2026%20++W%208%20bit%2010%20Msps%20asynchronous%20SAR%20ADC%20for%20low%20energy%20radios.pdf)).  
> - M. Gandara, M.S. Report, UT Austin, 2012 — Sec. 1.3.2, pp. 15–16, Eq. (1.31)–(1.33) ([Local PDF](../../references/Theses/MS_Thesis_SAR_Pipeine_Texas_Austin_gandara_report_20129.pdf)).  
> - M. Bagheri, Ph.D. Thesis, Univ. of Cambridge, 2019 — Sec. 3.1, p. 37, Eq. (3.4) ([Local PDF](../../references/Additional/SAR.pdf)).  
> - M. Saberi et al., *IEEE TCAS-I*, vol. 58, no. 8, pp. 1736–1748, Aug. 2011 ([doi:10.1109/TCSI.2011.2107214](https://doi.org/10.1109/TCSI.2011.2107214)).

---

## 1. Ba khái niệm nền tảng cần nắm trước khi chứng minh

### 1.1. Capacitor Mismatch là gì?
Trên bản vẽ schematic, ta đặt $2^N$ tụ đơn vị $C$ giống hệt nhau. Nhưng khi chế tạo chip thật, độ dày lớp điện môi (oxit/nitride) và mép ăn mòn kim loại (*etching / line-edge roughness*) biến thiên ngẫu nhiên trên từng vị trí vi mô. Do đó mỗi tụ đơn vị thứ $i$ có giá trị thực tế:
$$C_i = C + \Delta C_i$$
trong đó:
- $C$ (hay $C_0$): giá trị danh định (lý tưởng) của 1 tụ đơn vị.
- $\Delta C_i$: sai lệch ngẫu nhiên của tụ thứ $i$, tuân theo phân bố chuẩn **Gaussian** với trung bình bằng $0$ và độ lệch chuẩn $\sigma_C$:
  $$\Delta C_i \sim \mathcal{N}(0,\; \sigma_C^2) \iff \mathbb{E}[\Delta C_i] = 0, \quad \text{Var}(\Delta C_i) = \sigma_C^2$$
- **Khác biệt cốt lõi với nhiễu nhiệt ($kT/C$):** Nhiễu nhiệt thay đổi ngẫu nhiên sau *mỗi lần lấy mẫu*; còn Mismatch **cố định chết cứng** sau khi đúc chip (nhưng khác nhau ngẫu nhiên giữa các con chip sản xuất ra).

### 1.2. DNL (*Differential Nonlinearity*) là gì?
Hãy hình dung đặc tuyến chuyển đổi của ADC/DAC như một **chiếc cầu thang**:
- **Lý tưởng:** Mọi bậc thang (khoảng cách điện áp giữa 2 mã nhị phân liên tiếp $D-1$ và $D$) đều rộng bằng nhau và bằng đúng **$1\text{ LSB}$**.
- **Thực tế:** Mismatch làm một số bậc phình rộng hơn hoặc hẹp đi so với $1\text{ LSB}$. **DNL** đo độ lệch tương đối đó theo đơn vị **LSB**:
  $$\text{DNL}[D] = \frac{\Delta V_{\text{thực}}[D] - 1\text{ LSB}}{1\text{ LSB}} = \frac{\Delta V_{\text{thực}}[D]}{1\text{ LSB}} - 1$$
  - $\text{DNL} = 0$: bậc rộng đúng $1.0\text{ LSB}$ (lý tưởng).
  - $\text{DNL} = +0.3\text{ LSB}$: bậc rộng $1.3\text{ LSB}$.
  - $\text{DNL} = -0.4\text{ LSB}$: bậc hẹp còn $0.6\text{ LSB}$.
  - **$\text{DNL} \le -1.0\text{ LSB}$:** độ rộng bậc $\le 0 \implies$ **mất mã (*missing code*)** hoặc đảo thứ tự bậc thang (*non-monotonic*).
- **Tại sao thiết kế luôn ép $3\sigma_{\text{DNL,max}} < 0.5\text{ LSB}$?**
  1. Giữ $|\text{DNL}_{\text{cap}}| < 0.5\text{ LSB}$ để nhỏ hơn sai số lượng tử tối đa ($\pm 0.5\text{ LSB}$) và chừa $0.5\text{ LSB}$ dự phòng cho các nguồn lỗi khác (settling, comparator, ký sinh) nhằm tuyệt đối không bị mất mã.
  2. Theo phân bố chuẩn Gaussian, xác suất một biến nằm trong vùng $\pm 3\sigma$ là **$99.73\%$** — đảm bảo gần như toàn bộ chip đúc ra (*yield*) đều đạt chỉ tiêu.

### 1.3. Ba quy tắc xác suất duy nhất dùng trong bài chứng minh
Với các biến ngẫu nhiên **độc lập** $X_1, X_2, \dots, X_K$ và hằng số $a$:
1. **Cộng/trừ biến độc lập thì phương sai luôn cộng thẳng** *(dấu `+` hay `-` đều bình phương thành $+1$)*:
   $$\text{Var}(X_1 \pm X_2 \pm \dots \pm X_K) = \text{Var}(X_1) + \text{Var}(X_2) + \dots + \text{Var}(X_K)$$
2. **Nếu $K$ tụ đơn vị độc lập ghép song song** (cùng phương sai $\sigma_C^2$):
   $$\text{Var}\!\left(\sum_{i=1}^{K} \Delta C_i\right) = K\,\sigma_C^2 \implies \sigma_{\text{nhóm}} = \sqrt{K}\,\sigma_C$$
3. **Đưa hằng số $a$ ra ngoài phương sai phải bình phương lên:**
   $$\text{Var}(a \cdot X) = a^2 \cdot \text{Var}(X)$$

---

## 2. Tại sao bước chuyển mã MSB (`011...1` $\to$ `100...0`) luôn có DNL xấu nhất?

Trong mảng **Binary-Weighted DAC** ($2^{N-1}C,\; 2^{N-2}C,\; \dots,\; 2C,\; 1C$ + $C_{\text{dummy}} = 1C$):
- Ở chuyển mã bình thường như `000` $\to$ `001`: chỉ có **1 tụ đơn vị** ($1C$) đổi trạng thái $\Rightarrow$ sai lệch chỉ đến từ 1 tụ ($\sigma = 1\cdot\sigma_C$).
- Ở chuyển mã giữa dải **MSB transition** (`011...1` $\to$ `100...0`): ta phải **tắt toàn bộ** nhóm tụ LSB ($2^{N-1}-1$ tụ) và **bật lên** con tụ MSB khổng lồ ($2^{N-1}$ tụ).
- Tổng số tụ đơn vị đổi trạng thái đạt cực đại:
  $$K_{\max,\text{SE}} = 2^{N-1} + (2^{N-1} - 1) = 2^N - 1 \quad \text{(mỗi nhánh)}$$
- Vì có nhiều tụ đổi trạng thái cùng lúc nhất, tổng phương sai sai lệch đạt cực đại tại đúng chuyển mã này $\implies$ **$\sigma_{\text{DNL,max}} = \sigma_{\text{DNL,mid}}$**.

---

## 3. Chứng minh trực quan trên mạch 3-bit ($N = 3$)

Xét mảng tụ nhị phân 3-bit với mỗi nhánh gồm `4C, 2C, 1C` cộng thêm tụ giả $C_{\text{dummy}} = 1C$:
$$C_{\text{tot}} = (4 + 2 + 1 + 1)C = 8C = 2^3 C$$
Ta xét bước chuyển mã xấu nhất từ mã **`011` ($D = 3$)** sang mã **`100` ($D = 4$)**.

### 3.1. Trường hợp A — Mạch Đơn cực (Single-Ended, 1 nhánh)
Gom các tụ trên nhánh thành 2 nhóm hoàn toàn tách biệt (không dùng chung bất kỳ tụ đơn vị nào):
- **Tụ MSB ($4$ tụ đơn vị):**
  $$C_{\text{MSB}} = 4C + \Delta C_{\text{MSB}}, \qquad \text{Var}(\Delta C_{\text{MSB}}) = 4\sigma_C^2$$
- **Nhóm tụ LSB ($2 + 1 = 3$ tụ đơn vị):**
  $$C_{\text{LSB}} = 3C + \Delta C_{\text{LSB}}, \qquad \text{Var}(\Delta C_{\text{LSB}}) = 3\sigma_C^2$$

**Bước 1 — Viết điện áp DAC ở 2 mã liền kề:**
- Tại mã `011` ($D = 3$, nối nhóm $C_{\text{LSB}}$ lên $V_{\text{ref}}$):
  $$V_{\text{DAC}}(3) = \frac{C_{\text{LSB}}}{8C}\,V_{\text{ref}}$$
- Tại mã `100` ($D = 4$, tắt nhóm $C_{\text{LSB}}$, nối $C_{\text{MSB}}$ lên $V_{\text{ref}}$):
  $$V_{\text{DAC}}(4) = \frac{C_{\text{MSB}}}{8C}\,V_{\text{ref}}$$

**Bước 2 — Tính bước nhảy điện áp thực tế $\Delta V_{\text{mid}}$:**
$$\Delta V_{\text{mid}} = V_{\text{DAC}}(4) - V_{\text{DAC}}(3) = \frac{C_{\text{MSB}} - C_{\text{LSB}}}{8C}\,V_{\text{ref}}$$
Thay $C_{\text{MSB}} = 4C + \Delta C_{\text{MSB}}$ và $C_{\text{LSB}} = 3C + \Delta C_{\text{LSB}}$ vào tử số:
$$C_{\text{MSB}} - C_{\text{LSB}} = (4C - 3C) + (\Delta C_{\text{MSB}} - \Delta C_{\text{LSB}}) = \mathbf{1\cdot C} + (\Delta C_{\text{MSB}} - \Delta C_{\text{LSB}})$$
Do đó:
$$\Delta V_{\text{mid}} = \underbrace{\frac{C}{8C}\,V_{\text{ref}}}_{1\text{ LSB}_{\text{SE}}} + \frac{\Delta C_{\text{MSB}} - \Delta C_{\text{LSB}}}{8C}\,V_{\text{ref}}$$

**Bước 3 — Tính DNL** *(chia phần sai số cho $1\text{ LSB}_{\text{SE}} = \frac{C}{8C}V_{\text{ref}}$)*:
$$\text{DNL}_{\text{SE,mid}} = \frac{\Delta V_{\text{mid}} - 1\text{ LSB}_{\text{SE}}}{1\text{ LSB}_{\text{SE}}} = \frac{\Delta C_{\text{MSB}} - \Delta C_{\text{LSB}}}{C}$$

**Bước 4 — Lấy phương sai và khai căn:**
Vì $\Delta C_{\text{MSB}}$ (4 tụ) và $\Delta C_{\text{LSB}}$ (3 tụ) là 2 nhóm tụ độc lập:
$$\text{Var}(\text{DNL}_{\text{SE,mid}}) = \frac{\text{Var}(\Delta C_{\text{MSB}}) + \text{Var}(\Delta C_{\text{LSB}})}{C^2} = \frac{(4 + 3)\,\sigma_C^2}{C^2} = 7\left(\frac{\sigma_C}{C}\right)^2$$
$$\implies \sigma_{\text{DNL,SE,max}} = \sqrt{7}\,\frac{\sigma_C}{C} = \sqrt{2^3 - 1}\,\frac{\sigma_C}{C}$$

---

### 3.2. Trường hợp B — Mạch Vi sai hoàn toàn (Fully Differential, 2 nhánh $P$ và $N$)
Bây giờ mạch có **2 nhánh đối xứng độc lập** $P$ và $N$, mỗi nhánh đều có tổng $8C$:
- **Nhánh $P$:** $C_{\text{MSB},p} = 4C + \Delta C_{\text{MSB},p}$ ($\text{Var} = 4\sigma_C^2$) và $C_{\text{LSB},p} = 3C + \Delta C_{\text{LSB},p}$ ($\text{Var} = 3\sigma_C^2$).
- **Nhánh $N$:** $C_{\text{MSB},n} = 4C + \Delta C_{\text{MSB},n}$ ($\text{Var} = 4\sigma_C^2$) và $C_{\text{LSB},n} = 3C + \Delta C_{\text{LSB},n}$ ($\text{Var} = 3\sigma_C^2$).

**Bước 1 — Bước nhảy ở từng nhánh khi chuyển từ `011` $\to$ `100`:**
Vì 2 nhánh của CDAC vi sai chuyển mạch **ngược chiều nhau** (khi bit $d_k = 1$, một nhánh nối $V_{\text{ref},p}$ còn nhánh kia nối $V_{\text{ref},n}$):
- **Nhánh $P$ nhảy theo chiều dương:**
  $$\Delta V_p = +\frac{C_{\text{MSB},p} - C_{\text{LSB},p}}{8C}\,V_{\text{ref}} = +\frac{C + \Delta C_{\text{MSB},p} - \Delta C_{\text{LSB},p}}{8C}\,V_{\text{ref}}$$
- **Nhánh $N$ nhảy theo chiều âm (ngược dấu):**
  $$\Delta V_n = -\frac{C_{\text{MSB},n} - C_{\text{LSB},n}}{8C}\,V_{\text{ref}} = -\frac{C + \Delta C_{\text{MSB},n} - \Delta C_{\text{LSB},n}}{8C}\,V_{\text{ref}}$$

**Bước 2 — Tính bước nhảy điện áp vi sai ($\Delta V_{\text{diff}} = \Delta V_p - \Delta V_n$):**
Vì $\Delta V_n$ mang dấu trừ, phép trừ $\Delta V_p - \Delta V_n$ biến thành **phép cộng**:
$$\Delta V_{\text{diff}} = \frac{(C + \Delta C_{\text{MSB},p} - \Delta C_{\text{LSB},p}) + (C + \Delta C_{\text{MSB},n} - \Delta C_{\text{LSB},n})}{8C}\,V_{\text{ref}}$$
Gom phần lý tưởng ($C + C = \mathbf{2C}$) tách riêng khỏi phần sai số:
$$\Delta V_{\text{diff}} = \underbrace{\frac{\mathbf{2C}}{8C}\,V_{\text{ref}}}_{\mathbf{1\text{ LSB}_{\text{diff}}}} + \frac{\Delta C_{\text{MSB},p} - \Delta C_{\text{LSB},p} + \Delta C_{\text{MSB},n} - \Delta C_{\text{LSB},n}}{8C}\,V_{\text{ref}}$$
> **Điểm mấu chốt thứ 1:** Độ lớn $1\text{ LSB}$ của mạch vi sai là $\dfrac{\mathbf{2C}}{8C}V_{\text{ref}}$ — **gấp 2 lần** mạch đơn cực!

**Bước 3 — Tính DNL vi sai** *(chia phần sai số cho $1\text{ LSB}_{\text{diff}} = \frac{2C}{8C}V_{\text{ref}}$)*:
$$\text{DNL}_{\text{diff,mid}} = \frac{\Delta V_{\text{diff}} - 1\text{ LSB}_{\text{diff}}}{1\text{ LSB}_{\text{diff}}} = \frac{\Delta C_{\text{MSB},p} - \Delta C_{\text{LSB},p} + \Delta C_{\text{MSB},n} - \Delta C_{\text{LSB},n}}{\mathbf{2C}}$$

**Bước 4 — Tính phương sai (áp dụng Quy tắc 1 & 3 ở Mục 1.3):**
- **Tử số** là tổng/hiệu của **4 nhóm tụ độc lập** gồm $4 + 3 + 4 + 3 = \mathbf{14}$ tụ đơn vị $\implies \text{Var}(\text{Tử số}) = 14\,\sigma_C^2$.
- **Mẫu số** là hằng số $2C$, khi lấy phương sai phải bình phương lên thành **$(2C)^2 = \mathbf{4C^2}$**:
  $$\text{Var}(\text{DNL}_{\text{diff,mid}}) = \frac{\mathbf{14}\,\sigma_C^2}{\mathbf{4}C^2} = \frac{7}{2}\left(\frac{\sigma_C}{C}\right)^2$$

**Bước 5 — Khai căn bậc hai:**
$$\sigma_{\text{DNL,diff,max}} = \sqrt{\frac{7}{2}}\,\frac{\sigma_C}{C} = \sqrt{\frac{2^3 - 1}{2}}\,\frac{\sigma_C}{C} \approx \frac{2^{3/2}}{\sqrt{2}}\,\frac{\sigma_C}{C}$$

---

## 4. Bản chứng minh chuẩn tổng quát cho $N$-bit (dùng cho báo cáo)

### Các giả định mô hình
1. Mỗi tụ đơn vị $C_i = C + \Delta C_i$ có sai lệch chế tạo ngẫu nhiên độc lập, phân bố giống nhau $\Delta C_i \sim \mathcal{N}(0, \sigma_C^2)$ (*i.i.d.*); sai số gradient có hệ thống đã được triệt tiêu bằng layout *common-centroid*.
2. Bỏ qua dao động bậc hai của tổng điện dung ở mẫu số $C_{\text{tot}} = 2^N C + \Delta C_{\text{tot}} \approx 2^N C$ (vì $\frac{\Delta C_{\text{tot}}}{2^N C}$ chỉ gây sai số tỉ lệ nhỏ hơn bậc một của bước nhảy $1\text{ LSB}$).
3. Với độ phân giải thực tế ($N \ge 8$), xấp xỉ $2^N - 1 \approx 2^N$ (ở $N = 10$: $\frac{\sqrt{1023}}{\sqrt{1024}} = 0.9995$, sai số $< 0.05\%$).

### Chứng minh cho Binary-Weighted CDAC Vi sai $N$-bit

**Bước 1 — Phân tách tụ tại bước chuyển mã MSB (`011...1` $\to$ `100...0`):**  
Trên mỗi nhánh ($P$ và $N$) có tổng $C_{\text{tot}} = 2^N C$:
- Tụ MSB gồm $2^{N-1}$ tụ đơn vị:
  $$C_{\text{MSB}} = 2^{N-1}C + \Delta C_{\text{MSB}}, \qquad \text{Var}(\Delta C_{\text{MSB}}) = 2^{N-1}\sigma_C^2$$
- Nhóm tụ LSB gồm $(2^{N-1} - 1)$ tụ đơn vị:
  $$C_{\text{LSB}} = (2^{N-1} - 1)C + \Delta C_{\text{LSB}}, \qquad \text{Var}(\Delta C_{\text{LSB}}) = (2^{N-1} - 1)\sigma_C^2$$

**Bước 2 — Bước nhảy điện áp vi sai giữa 2 mã $D = 2^{N-1}-1$ và $D = 2^{N-1}$:**
$$\Delta V_{\text{diff}} = \Delta V_p - \Delta V_n = \frac{(C_{\text{MSB},p} - C_{\text{LSB},p}) + (C_{\text{MSB},n} - C_{\text{LSB},n})}{2^N C}\,V_{\text{ref}}$$
Do $2^{N-1}C - (2^{N-1}-1)C = C$ trên mỗi nhánh, tách phần lý tưởng và phần sai số:
$$\Delta V_{\text{diff}} = \underbrace{\frac{2C}{2^N C}\,V_{\text{ref}}}_{1\text{ LSB}_{\text{diff}}} + \frac{\Delta C_{\text{MSB},p} - \Delta C_{\text{LSB},p} + \Delta C_{\text{MSB},n} - \Delta C_{\text{LSB},n}}{2^N C}\,V_{\text{ref}}$$

**Bước 3 — Biểu thức DNL tại điểm chuyển mã MSB:**
$$\text{DNL}_{\text{mid}} = \frac{\Delta V_{\text{diff}} - 1\text{ LSB}_{\text{diff}}}{1\text{ LSB}_{\text{diff}}} = \frac{\Delta C_{\text{MSB},p} - \Delta C_{\text{LSB},p} + \Delta C_{\text{MSB},n} - \Delta C_{\text{LSB},n}}{2C}$$

**Bước 4 — Tính phương sai (4 nhóm tụ hoàn toàn độc lập nhau):**
$$\text{Var}(\text{DNL}_{\text{mid}}) = \frac{\Big[2^{N-1} + (2^{N-1}-1) + 2^{N-1} + (2^{N-1}-1)\Big]\sigma_C^2}{(2C)^2} = \frac{2(2^N - 1)\,\sigma_C^2}{4C^2} = \frac{2^N - 1}{2}\left(\frac{\sigma_C}{C}\right)^2$$

**Bước 5 — Lấy căn bậc hai hai vế:**
$$\boxed{\sigma_{\text{DNL,diff,max}} = \frac{\sqrt{2(2^N - 1)}\,\sigma_C}{2C} = \sqrt{\frac{2^N - 1}{2}}\,\frac{\sigma_C}{C} \approx \frac{2^{N/2}}{\sqrt{2}}\,\frac{\sigma_C}{C}} \qquad \blacksquare$$

> **Trực giác cốt lõi tại sao mạch vi sai chia cho $\sqrt{2}$:**  
> Khi ghép 2 nhánh vi sai: **tín hiệu ($1\text{ LSB}$)** tăng gấp **$2\times$** (do hai nhánh nhảy ngược chiều nhau), trong khi **độ lệch chuẩn sai số ngẫu nhiên** chỉ tăng **$\sqrt{2}\times$** (vì 2 nhánh độc lập nhau bù trừ một phần). Do đó tỉ số sai số trên $1\text{ LSB}$ giảm theo hệ số $\dfrac{\sqrt{2}}{2} = \dfrac{1}{\sqrt{2}}$.

### Đối chiếu với các công thức gốc trong tài liệu
- **Harpe et al. (*IEEE JSSC* 2011, p. 1588, Eq. 9):** thay $N = 8 \implies 2(2^8 - 1) = 510 \implies \sigma_{\text{DNL,mid}} = \dfrac{\sqrt{510}\,\sigma_u}{2C_u}$ — **khớp từng ký tự**.
- **Gandara (UT Austin 2012, p. 15, Eq. 1.32) & Bagheri (Cambridge 2019, p. 37, Eq. 3.4):** viết cho bản **đơn cực (1 nhánh)** nên không có hệ số $\frac{1}{\sqrt{2}}$: $\sigma_{\text{DNL,SE,max}} = \sqrt{2^N - 1}\,\frac{\sigma_C}{C} \approx 2^{N/2}\,\frac{\sigma_C}{C}$.

---

## 5. Từ $\sigma_{\text{DNL,max}}$ suy ra ngưỡng Matching và Tụ đơn vị $C_0$

Áp dụng điều kiện yield **$3\sigma$ ($99.73\%$)** để độ lệch DNL nhỏ hơn $0.5\text{ LSB}$:

- **Mạch đơn cực (1 nhánh):**
  $$3 \cdot 2^{N/2}\,\frac{\sigma_C}{C} < \frac{1}{2} \implies \left(\frac{\sigma_C}{C}\right)_{\max,\text{SE}} = \frac{1}{6 \cdot 2^{N/2}}$$
- **Mạch vi sai (2 nhánh):**
  $$3 \cdot \frac{2^{N/2}}{\sqrt{2}}\,\frac{\sigma_C}{C} < \frac{1}{2} \implies \left(\frac{\sigma_C}{C}\right)_{\max,\text{diff}} = \frac{\sqrt{2}}{6 \cdot 2^{N/2}}$$

*(Lưu ý: Trong `SAR.pdf` tr. 37, Eq. (3.5) bị lỗi đánh máy mẫu số `3` thay vì `6` và giữ ký hiệu `LSB` $= 1/2^N$; công thức đúng luôn có mẫu số là `6` như trên.)*

Kết hợp với **định luật Pelgrom** $\dfrac{\sigma_C}{C} = \dfrac{A_C}{\sqrt{C_0}}$ (với $A_C$ đổi từ `%` sang số thập phân, ví dụ $0.85\%\cdot\sqrt{\text{fF}} \to 0.0085\sqrt{\text{fF}}$):
$$C_{0,\text{diff}} > \left(\frac{A_C}{\frac{\sqrt{2}}{6\cdot 2^{N/2}}}\right)^2 = \frac{36 \cdot 2^N}{2}\,A_C^2 = \mathbf{18 \cdot 2^N \cdot A_C^2}$$
*(Với mạch đơn cực không có yếu tố $1/2$ ở mẫu nên $C_{0,\text{SE}} > 36 \cdot 2^N \cdot A_C^2$.)*

### Bảng tra nhanh ngưỡng Matching (kiểm chứng bằng Python)

| Độ phân giải $N$ | Đơn cực $(\sigma_C/C)_{\max}$ *(chính xác / xấp xỉ)* | Vi sai $(\sigma_C/C)_{\max}$ *(chính xác / xấp xỉ)* | Ví dụ $C_{0,\text{diff}}$ nếu $A_C = 0.85\%\cdot\sqrt{\text{fF}}$ |
| :---: | :---: | :---: | :---: |
| **8-bit** | $1.044\%$ / $1.042\%$ | $1.476\%$ / $1.473\%$ *(Harpe: `1.5%`)* | $0.33\text{ fF}$ |
| **10-bit** | **$0.521\%$** / $0.521\%$ | **$0.737\%$** / $0.737\%$ | **$1.33\text{ fF}$** |
| **12-bit** | $0.260\%$ / $0.260\%$ | $0.368\%$ / $0.368\%$ | $5.33\text{ fF}$ |

> **Quy luật nhớ nhanh:** Cứ tăng thêm **2 bit** độ phân giải, yêu cầu $\left(\frac{\sigma_C}{C}\right)_{\max}$ chặt đi **$2\times$** $\implies$ tụ đơn vị $C_0$ theo mismatch phải tăng gấp **$4\times$** (và tổng điện dung $2^N C_0$ tăng gấp **$16\times$**!).
