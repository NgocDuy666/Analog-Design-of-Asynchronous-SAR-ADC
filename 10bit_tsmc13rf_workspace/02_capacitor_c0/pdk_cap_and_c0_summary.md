# Tổng hợp tụ PDK `tsmc13rf` & Quy trình chọn tụ đơn vị $C_0$ (10-bit)

> **Tài liệu nghiên cứu chi tiết:**  
> - [c0_sizing_literature_review.md](../../reports/design_plan/c0_sizing_literature_review.md)  
> - [notes_dnl_mismatch_proof_binary_cdac.md](../../reports/design_plan/notes_dnl_mismatch_proof_binary_cdac.md)  
> - [notes_sar_mit_capacitor_and_noise.md](../../reports/design_plan/notes_sar_mit_capacitor_and_noise.md)

---

## 1. Phân loại tụ hiện có trong thư viện `tsmc13rf` (From PDK list)

Trong thư mục `Capacitors` của `tsmc13rf` không có tụ MOM chuẩn mà gồm 2 nhóm chính:

| Tiêu chí | `mimcap` / `mimcap_um` (MIMCAP) | `nmos1vcap`, `nmos3vcap`, `pmos1vcap`, `pmos3vcap` (MOSCAP) |
|---|---|---|
| **Cấu trúc** | Tụ kim loại–điện môi–kim loại (Metal–Insulator–Metal) nằm ở các lớp kim loại trên cao | Tụ cổng oxit MOSFET (Gate–Channel/Bulk) |
| **Độ tuyến tính theo điện áp ($C(V)$)** | **Rất tuyến tính** (hệ số điện áp $VCC$ rất nhỏ) | **Phi tuyến mạnh** theo $V_{GB}$ (tích tụ / nghèo / đảo) |
| **Tụ ký sinh xuống nền** | Nhỏ hơn nhiều (xa substrate) | Lớn (gần substrate / N-well) |
| **Độ khớp (Matching)** | Tốt, phù hợp làm mảng tỷ số chính xác | Kém ổn định điện dung khi điện áp bản cực thay đổi |
| **Ứng dụng trong SAR ADC** | **Chọn làm tụ chính cho mảng CDAC** (`mimcap` hoặc `mimcap_um` tùy rule tối thiểu) | Chỉ dùng làm tụ lọc nguồn (`decoupling cap`) ở $V_{DD}/V_{\text{ref}}$ hoặc tụ bootstrap nếu điện áp phân cực cố định |

> **Cần đo trong Cadence:** Kiểm tra cửa sổ thuộc tính `Q` của `mimcap` và `mimcap_um` để lấy chính xác $W_{\min}$, $L_{\min}$, $C_{\min}$ và bản cực nào là top-plate (ít ký sinh hơn) / bottom-plate (ký sinh xuống substrate lớn hơn).

---

## 2. Công thức chuẩn chọn $C_0$ (LaTeX sẵn sàng copy vào Notion)

### 2.1. Giới hạn bởi nhiễu nhiệt $kT/C$ (Vi sai)

Với mạch lấy mẫu vi sai hoàn toàn ($C_{\text{tot}} = 2^N C_0$ mỗi nhánh) và ràng buộc công suất nhiễu nhiệt không vượt quá $10\%$ công suất nhiễu lượng tử ($P_{\text{th}} \le 0.1 P_q$):

$$P_{\text{th,diff}} = \frac{2 k_B T}{C_{\text{tot}}} \le 0.1 \cdot \frac{\text{LSB}_{\text{diff}}^2}{12}$$

$$\implies C_{\text{tot,min}} = \frac{240 k_B T}{\text{LSB}_{\text{diff}}^2}, \qquad C_{0,\text{th}} = \frac{C_{\text{tot,min}}}{2^N}$$

- **Kết quả cho 10-bit ($V_{\text{FS,diff}} = 2.0\text{ V}$, $T = 300\text{ K}$):** $C_{\text{tot,min}} = 260.59\text{ fF} \implies C_{0,\text{th}} = 0.2545\text{ fF}$.

### 2.2. Giới hạn bởi độ lệch tụ (Mismatch — Binary-Weighted CDAC)

Chuyển trạng thái xấu nhất của mảng binary-weighted xảy ra tại điểm giữa thang (`011...1` $\to$ `100...0`), khi tụ MSB ($2^{N-1} C_0$) và tổng các tụ còn lại ($2^{N-1} C_0$) chuyển ngược chiều nhau:

- **Đơn cực (Single-ended):**
$$\sigma_{\text{DNL,max,SE}} \approx 2^{N/2}\,\frac{\sigma_C}{C}$$

- **Vi sai (Fully Differential — hệ số $1/\sqrt{2}$ vì 2 nhánh P/N độc lập cộng phương sai gấp 2 nhưng điện áp bước $\text{LSB}_{\text{diff}}$ gấp 2 lần, nên tỷ số $\sigma_{\Delta V}/\text{LSB}_{\text{diff}}$ giảm đi $\sqrt{2}$):**
$$\sigma_{\text{DNL,max,diff}} \approx \frac{2^{N/2}}{\sqrt{2}}\,\frac{\sigma_C}{C}$$

- **Điều kiện không mất mã ở mức $3\sigma$ ($3\sigma_{\text{DNL,max}} < 0.5\text{ LSB}$):**
  - Đơn cực: $\dfrac{\sigma_C}{C} < \dfrac{1}{6 \cdot 2^{N/2}}$
  - Vi sai: $\dfrac{\sigma_C}{C} < \dfrac{\sqrt{2}}{6 \cdot 2^{N/2}}$ ($\approx 0.7366\%$ với $N = 10$).

- **Liên hệ định luật Pelgrom để suy ra $C_0$ tối thiểu:**
$$\frac{\sigma_C}{C} = \frac{A_C}{\sqrt{C_0}} \quad (\text{hoặc } \frac{K_\sigma}{\sqrt{W L}}) \implies C_{0,\text{mis}} > 18 \cdot 2^N \cdot A_C^2 \quad (\text{vi sai})$$

*(Đơn vị chú ý: nếu $A_C$ tính theo $\%\cdot\sqrt{\text{fF}}$ thì đổi sang số thập phân trước khi bình phương, hoặc dùng $C_0\text{ [fF]} > 18 \cdot 2^N \cdot (A_C\text{ [\%}\cdot\sqrt{\text{fF}}\text{]} / 100)^2$.)*

### 2.3. Nguyên tắc chốt $C_0$ cuối cùng

$$C_0 = \max\Big(C_{0,\text{th}},\; C_{0,\text{mis}},\; C_{\min,\text{PDK}}\Big)$$

Sau đó kiểm tra lại ngân sách **settling** ($R_{\text{on}} \cdot C_{\text{tot}}$) và **năng lượng chuyển mạch DAC** ($E_{\text{sw}} \propto C_{\text{tot}} V_{\text{ref}}^2$) để đảm bảo không chọn $C_0$ quá lớn gây tốn diện tích và đòi hỏi công tắc quá rộng.

---

## 3. Quy trình đo $A_C$ thực tế trong Cadence (khi PDK không ghi sẵn)

1. Tạo testbench 1 tụ `mimcap` với kích thước $C_{\text{test}}$ (ví dụ `10 fF` hoặc `20 fF`), đặt nguồn AC `1 V` ở $f = 1\text{ MHz}$ và đo $C = \dfrac{\text{Im}(I)}{2\pi f}$.
2. Chạy **ADE XL Monte Carlo (`Mismatch only`, `N = 200–500` điểm)**.
3. Trích trung bình $\mu_C$ và độ lệch chuẩn $\sigma_C$, sau đó tính:
   $$A_C = \left(\frac{\sigma_C}{\mu_C}\right) \cdot \sqrt{\mu_C}$$
4. Ghi toàn bộ kết quả vào file mẫu [template_c0_mc_measurement_log.md](./template_c0_mc_measurement_log.md).
