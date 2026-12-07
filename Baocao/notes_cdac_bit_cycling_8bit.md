# Ghi chú báo cáo: Phân tích Nguyên lý Bảo toàn Điện tích & Chu trình Bit Cycling của CDAC Vi sai 8-bit

> **Nguồn sơ đồ thiết kế:** [3_0_DAC_mono.png](file:///c:/Users/ADMIN/Downloads/ADC/Analog-Design-of-Asynchronous-SAR-ADC/Circuit_Schematics/3_0_DAC_mono.png), [3_1_SwitchNW_mono.png](file:///c:/Users/ADMIN/Downloads/ADC/Analog-Design-of-Asynchronous-SAR-ADC/Circuit_Schematics/3_1_SwitchNW_mono.png), [0_WholeSystem_mono.png](file:///c:/Users/ADMIN/Downloads/ADC/Analog-Design-of-Asynchronous-SAR-ADC/Circuit_Schematics/0_WholeSystem_mono.png)  
> **Tài liệu tham chiếu chính:** Kardonik (2013, UT Austin) Sec. 1.5, Fig. 1.5–1.7 (tr. 8–10; PDF tr. 20–22) & Gandara (2012, UT Austin) Sec. 1.3.1, Fig. 1.4, Eq. 1.20–1.28 (tr. 11–14; PDF tr. 24–27).

---

## 1. Cấu trúc mảng tụ và quy ước cực tính

Bộ DAC tụ điện vi sai hoàn toàn (*fully differential capacitive DAC — CDAC*) 8-bit sử dụng kỹ thuật **lấy mẫu bản cực dưới** (*bottom-plate sampling*) gồm hai nhánh đối xứng hoàn toàn:

- **Trọng số tụ mỗi nhánh:** $128C,\; 64C,\; 32C,\; 16C,\; 8C,\; 4C,\; 2C,\; 1C$ cộng thêm tụ giả $C_{\text{dummy}} = 1C$.
- **Tổng điện dung mỗi nhánh:**
  $$C_{\text{tot}} = (128 + 64 + 32 + 16 + 8 + 4 + 2 + 1)C + 1C = 255C + 1C = 256C$$
- **Các mức điện áp chuẩn trong mô phỏng:**
  $$V_{\text{ref},p} = V_{dd} = 1000\text{ mV}, \qquad V_{\text{ref},n} = 0\text{ mV}, \qquad V_{cm} = 500\text{ mV}$$
- **Độ phân giải 1 LSB:**
  $$1\text{ LSB} = \frac{V_{\text{ref},p} - V_{\text{ref},n}}{2^8} = \frac{1000\text{ mV}}{256} = 3.90625\text{ mV}$$

### Bảng quy ước nối dây hai nhánh

| Thông số | Nhánh dương (`Vx_p` / `outp` $\rightarrow$ ngõ `+` Comparator) | Nhánh âm (`Vx_n` / `outn` $\rightarrow$ ngõ `−` Comparator) |
| :--- | :--- | :--- |
| Tín hiệu lấy mẫu ở *bottom plate* (`S = 1`) | $V_{in\_n}$ *(đấu chéo)* | $V_{in\_p}$ *(đấu chéo)* |
| Điện áp *top plate* lúc lấy mẫu (`S = 1`) | $V_{cm} = 500\text{ mV}$ | $V_{cm} = 500\text{ mV}$ |
| Khi `S = 0` và bit $d_k = 1$ | Nối *bottom plate* xuống $V_{\text{ref},n} = 0\text{ mV}$ | Nối *bottom plate* lên $V_{\text{ref},p} = 1000\text{ mV}$ |
| Khi `S = 0` và bit $d_k = 0$ | Nối *bottom plate* lên $V_{\text{ref},p} = 1000\text{ mV}$ | Nối *bottom plate* xuống $V_{\text{ref},n} = 0\text{ mV}$ |
| Tụ $C_{\text{dummy}} = 1C$ khi `S = 0` | Cố định ở $V_{\text{ref},p} = 1000\text{ mV}$ | Cố định ở $V_{\text{ref},n} = 0\text{ mV}$ |

> **Ý nghĩa của việc đấu chéo (`Vinn → outp`, `Vinp → outn`):**  
> Phép bảo toàn điện tích của *bottom-plate sampling* tự sinh ra một dấu trừ ($-V_{in}$) trên điện áp *top plate*. Việc đấu chéo ngõ vào vi sai tạo thêm một lần đảo dấu thứ hai, khiến hai dấu trừ triệt tiêu nhau để $V_{x\_p}$ tăng cùng pha với $V_{in\_p}$ và mã nhị phân đầu ra $D$ phản ánh đúng pha tín hiệu vào (xem Kardonik 2013, Fig. 1.5–1.6, tr. 8–9).

---

## 2. Chứng minh công thức điện áp *top plate* từ định luật bảo toàn điện tích

Gọi mã nhị phân 8-bit đang áp vào DAC ở một nhịp bất kỳ là $d_7 d_6 d_5 d_4 d_3 d_2 d_1 d_0$, có giá trị thập phân tương ứng:
$$D = \sum_{k=0}^{7} d_k \cdot 2^k = d_7 \cdot 128 + d_6 \cdot 64 + \dots + d_0 \cdot 1 \qquad (D \in [0, 255])$$

Đặt điện áp tương đương của mã $D$:
$$V_{\text{DAC}} = \frac{D}{256}\cdot V_{dd}$$

Khi đó trong mỗi nhánh có tổng $256C$:
- **Tổng điện dung các tụ đang có bit = `1`** là: $D \cdot C$.
- **Tổng điện dung các tụ còn lại** (các tụ bit = `0` cộng $C_{\text{dummy}} = 1C$) là: $(256 - D) \cdot C$.  
  *(Kiểm tra: $D \cdot C + (256 - D)\cdot C = 256C$.)*

---

### 2.1. Nhánh dương `Vx_p` (`outp`)

**Bước 1 — Pha lấy mẫu (`S = 1`):**  
Toàn bộ $256C$ có *top plate* nối $V_{cm}$ và *bottom plate* nối $V_{in\_n}$. Tổng điện tích có dấu trên *top plate*:
$$Q_{\text{cũ},p} = 256C \cdot (V_{cm} - V_{in\_n})$$

**Bước 2 — Pha chuyển đổi (`S = 0`, *top plate* thả nổi):**  
Công tắc `Vcm` mở ra nên điện tích trên *top plate* được bảo toàn. Nhóm $D \cdot C$ nối xuống `0 V` và nhóm $(256 - D) \cdot C$ nối lên $V_{dd}$:
$$Q_{\text{mới},p} = D \cdot C \cdot (V_{x\_p} - 0) + (256 - D) \cdot C \cdot (V_{x\_p} - V_{dd})$$

Nhân phá từng ngoặc:
- Ngoặc 1: $D \cdot C \cdot V_{x\_p}$
- Ngoặc 2: $(256 - D) \cdot C \cdot V_{x\_p} - (256 - D) \cdot C \cdot V_{dd}$

Cộng hai ngoặc và gom các số hạng chứa $V_{x\_p}$:
$$Q_{\text{mới},p} = \big[D + (256 - D)\big] C \cdot V_{x\_p} - (256 - D)C \cdot V_{dd} = 256C \cdot V_{x\_p} - (256 - D)C \cdot V_{dd}$$

**Bước 3 — Áp dụng bảo toàn điện tích $Q_{\text{mới},p} = Q_{\text{cũ},p}$:**
$$256C \cdot V_{x\_p} - (256 - D)C \cdot V_{dd} = 256C \cdot (V_{cm} - V_{in\_n})$$

Chia cả hai vế cho $256C$:
$$V_{x\_p} - \frac{256 - D}{256}\cdot V_{dd} = V_{cm} - V_{in\_n}$$

Tách $\frac{256 - D}{256} = 1 - \frac{D}{256}$, chuyển vế và nhân $V_{dd}$ vào trong ngoặc:
$$V_{x\_p} = V_{cm} - V_{in\_n} + \left(1 - \frac{D}{256}\right)\cdot V_{dd} = V_{cm} + V_{dd} - V_{in\_n} - \underbrace{\frac{D}{256}\cdot V_{dd}}_{V_{\text{DAC}}}$$

Thay $V_{dd} = 1000\text{ mV}$, $V_{cm} = 500\text{ mV}$:
$$\boxed{V_{x\_p} = 1500 - V_{in\_n} - V_{\text{DAC}} \quad (\text{mV})}$$

---

### 2.2. Nhánh âm `Vx_n` (`outn`)

**Bước 1 — Pha lấy mẫu (`S = 1`):**  
Toàn bộ $256C$ có *top plate* nối $V_{cm}$ và *bottom plate* nối $V_{in\_p}$:
$$Q_{\text{cũ},n} = 256C \cdot (V_{cm} - V_{in\_p})$$

**Bước 2 — Pha chuyển đổi (`S = 0`, *top plate* thả nổi):**  
Nhóm $D \cdot C$ nối lên $V_{dd}$ và nhóm $(256 - D) \cdot C$ nối xuống `0 V`:
$$Q_{\text{mới},n} = D \cdot C \cdot (V_{x\_n} - V_{dd}) + (256 - D) \cdot C \cdot (V_{x\_n} - 0)$$

Nhân phá từng ngoặc:
- Ngoặc 1: $D \cdot C \cdot V_{x\_n} - D \cdot C \cdot V_{dd}$
- Ngoặc 2: $(256 - D) \cdot C \cdot V_{x\_n}$

Cộng hai ngoặc và gom các số hạng chứa $V_{x\_n}$:
$$Q_{\text{mới},n} = \big[D + (256 - D)\big] C \cdot V_{x\_n} - D \cdot C \cdot V_{dd} = 256C \cdot V_{x\_n} - D \cdot C \cdot V_{dd}$$

**Bước 3 — Áp dụng bảo toàn điện tích $Q_{\text{mới},n} = Q_{\text{cũ},n}$:**
$$256C \cdot V_{x\_n} - D \cdot C \cdot V_{dd} = 256C \cdot (V_{cm} - V_{in\_p})$$

Chia cả hai vế cho $256C$ và chuyển vế:
$$V_{x\_n} - \frac{D}{256}\cdot V_{dd} = V_{cm} - V_{in\_p} \implies V_{x\_n} = V_{cm} - V_{in\_p} + \underbrace{\frac{D}{256}\cdot V_{dd}}_{V_{\text{DAC}}}$$

Thay $V_{dd} = 1000\text{ mV}$, $V_{cm} = 500\text{ mV}$:
$$\boxed{V_{x\_n} = 500 - V_{in\_p} + V_{\text{DAC}} \quad (\text{mV})}$$

---

### 2.3. Hai hệ quả quan trọng để kiểm chứng nhanh mạch mô phỏng

1. **Tại bước thử MSB (`d7 = 1`, mã `1000 0000`, $D = 128 \Rightarrow V_{\text{DAC}} = \frac{1}{2}V_{dd} = 500\text{ mV}$):**
   $$V_{x\_p} = -V_{in\_n} + \frac{1}{2}V_{dd} + V_{cm} = 1000 - V_{in\_n}$$
   $$V_{x\_n} = -V_{in\_p} + \frac{1}{2}V_{dd} + V_{cm} = 1000 - V_{in\_p}$$
   *(Khớp hoàn toàn với Kardonik 2013, Fig. 1.6, tr. 9.)*  
   Với tín hiệu vi sai đối xứng quanh $V_{cm} = 500\text{ mV}$ (tức $V_{in\_p} + V_{in\_n} = 1000\text{ mV}$), ngay tại bước thử MSB ta có **$V_{x\_p} = V_{in\_p}$ và $V_{x\_n} = V_{in\_n}$**.

2. **Bất biến tổng điện áp chế độ chung (*common-mode sum invariant*):**  
   Cộng hai phương trình $V_{x\_p}$ và $V_{x\_n}$, thành phần $V_{\text{DAC}}$ triệt tiêu hoàn toàn ở **mọi nhịp bit cycling**:
   $$V_{x\_p} + V_{x\_n} = 2V_{cm} + V_{dd} - (V_{in\_p} + V_{in\_n})$$
   Do đó khi $V_{in\_p} + V_{in\_n} \approx V_{dd}$, điện áp chế độ chung tại ngõ vào comparator luôn ổn định quanh $\frac{V_{x\_p} + V_{x\_n}}{2} \approx V_{cm} = 500\text{ mV}$ suốt quá trình chuyển đổi (ưu điểm cốt lõi của *bottom-plate sampling*).

---

## 3. Ví dụ số: Chu trình Bit Cycling từ `d7` → `d0`

Xét mẫu đầu vào thực tế từ mô phỏng:
$$V_{in\_p} = 539.40\text{ mV}, \qquad V_{in\_n} = 460.62\text{ mV}$$

Thay vào hai công thức đã chứng minh ở Mục 2:
$$V_{x\_p} = 1500 - 460.62 - V_{\text{DAC}} = 1039.38 - V_{\text{DAC}} \quad (\text{mV})$$
$$V_{x\_n} = 500 - 539.40 + V_{\text{DAC}} = -39.40 + V_{\text{DAC}} \quad (\text{mV})$$
$$\Delta V_x = V_{x\_p} - V_{x\_n} = 1078.78 - 2V_{\text{DAC}} \quad (\text{mV})$$

### Bảng diễn biến điện áp từng nhịp chuyển đổi

| Bước | Bit thử | Mã thử (`d7..d0`) | $D$ | $V_{\text{DAC}}$ (mV) | $V_{x\_p}$ (mV) | $V_{x\_n}$ (mV) | $\Delta V_x = V_{x\_p} - V_{x\_n}$ (mV) | So sánh | Quyết định SAR |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `d7 = 1` | `1000 0000` | 128 | 500.00000 | **539.38000** | **460.60000** | $+78.78000$ | $V_{x\_p} > V_{x\_n}$ | **Giữ `d7 = 1`** |
| 2 | `d6 = 1` | `1100 0000` | 192 | 750.00000 | **289.38000** | **710.60000** | $-421.22000$ | $V_{x\_p} < V_{x\_n}$ | Trả `d6 = 0` |
| 3 | `d5 = 1` | `1010 0000` | 160 | 625.00000 | **414.38000** | **585.60000** | $-171.22000$ | $V_{x\_p} < V_{x\_n}$ | Trả `d5 = 0` |
| 4 | `d4 = 1` | `1001 0000` | 144 | 562.50000 | **476.88000** | **523.10000** | $-46.22000$ | $V_{x\_p} < V_{x\_n}$ | Trả `d4 = 0` |
| 5 | `d3 = 1` | `1000 1000` | 136 | 531.25000 | **508.13000** | **491.85000** | $+16.28000$ | $V_{x\_p} > V_{x\_n}$ | **Giữ `d3 = 1`** |
| 6 | `d2 = 1` | `1000 1100` | 140 | 546.87500 | **492.50500** | **507.47500** | $-14.97000$ | $V_{x\_p} < V_{x\_n}$ | Trả `d2 = 0` |
| 7 | `d1 = 1` | `1000 1010` | 138 | 539.06250 | **500.31750** | **499.66250** | $+0.65500$ | $V_{x\_p} > V_{x\_n}$ | **Giữ `d1 = 1`** |
| 8 | `d0 = 1` | `1000 1011` | 139 | 542.96875 | **496.41125** | **503.56875** | $-7.15750$ | $V_{x\_p} < V_{x\_n}$ | Trả `d0 = 0` |

### Kết quả cuối cùng & đánh giá độ chính xác

- **Mã nhị phân 8-bit đầu ra (`d7..d0`):** **`10001010`** ($D = 138$).
- **Điện áp hội tụ sau khi chốt `d0 = 0`:**
  $$V_{x\_p} = 500.3175\text{ mV}, \qquad V_{x\_n} = 499.6625\text{ mV}, \qquad \Delta V_x = +0.6550\text{ mV}$$
  Cả hai nút *top plate* hội tụ sát về mức điện áp chế độ chung $V_{cm} = 500\text{ mV}$.
- **Kiểm tra bất biến chế độ chung ở mọi bước:**
  $$V_{x\_p} + V_{x\_n} = 999.98\text{ mV} \implies V_{cm,\text{eff}} = 499.99\text{ mV} = \text{const}$$
- **Điện áp tái tạo qua DAC lý tưởng (dải $0\text{–}1\text{ V}$):**
  $$V_{\text{out}} = \frac{138}{256} \times 1000\text{ mV} = \mathbf{539.0625\text{ mV}}$$
- **Sai số lượng tử:**  
  So với giá trị vi sai quy đổi mục tiêu $V_{\text{target}} = 500 + \frac{V_{in\_p} - V_{in\_n}}{2} = 539.39\text{ mV}$:
  $$|e_q| = |539.39 - 539.0625| = 0.3275\text{ mV} \approx 0.084\text{ LSB} \ll 1\text{ LSB } (3.90625\text{ mV})$$

---

## 4. Trích dẫn tham khảo cho báo cáo

1. **Kardonik, M. (2013).** *Design of an Asynchronous SAR ADC*, Master's Report, The University of Texas at Austin (Supervisor: Prof. Nan Sun) — Section 1.5, Fig. 1.5–1.7 (pp. 8–10; PDF pp. 20–22); Section 2.3, Fig. 2.1 (pp. 13–15; PDF pp. 25–27). File: [MS_Thesis_Asynchronous_SAR_UTAustin_KARDONIK-MASTERSREPORT-2013.pdf](file:///c:/Users/ADMIN/Downloads/ADC/Analog-Design-of-Asynchronous-SAR-ADC/-%20References/Theses/MS_Thesis_Asynchronous_SAR_UTAustin_KARDONIK-MASTERSREPORT-2013.pdf).
2. **Gandara, M. (2012).** *SAR-Assisted Pipeline ADC*, Master's Report, The University of Texas at Austin (Supervisor: Prof. Nan Sun) — Section 1.3.1, Fig. 1.4, Eq. 1.20–1.28 (pp. 11–14; PDF pp. 24–27); Section 3.4.1–3.4.2, Fig. 3.11, Eq. 3.32–3.36 (pp. 75–78; PDF pp. 88–91). File: [MS_Thesis_SAR_Pipeine_Texas_Austin_gandara_report_20129.pdf](file:///c:/Users/ADMIN/Downloads/ADC/Analog-Design-of-Asynchronous-SAR-ADC/-%20References/Theses/MS_Thesis_SAR_Pipeine_Texas_Austin_gandara_report_20129.pdf).
