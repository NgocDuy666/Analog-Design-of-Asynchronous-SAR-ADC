# Theo dõi Bug đang mở & Kế hoạch Debug (`iprobe` Ideal vs TG)

## 1. Mô tả Bug đang mở (`BUG-01`: Tăng `WP` của TG trong CDAC làm `Vout` xấu dần)

- **Triệu chứng đã quan sát:**
  1. Ban đầu dùng TG (`WN = 10u, WP = 5u`) cho cả `Vin` và CDAC: `Vout` ra gần giống `Vin` nhưng biên độ bị giới hạn (tối đa `~650 mV`, tối thiểu vài trăm mV).
  2. Khi thay riêng công tắc `Vin` bằng **switch lý tưởng (`ahdlLib/switch`)**: mạch chạy **khá ổn**.
  3. **Hiện tượng bất thường:** Giữ `Vin` là switch lý tưởng, **tăng `WP` của các TG còn lại trong CDAC** (đáng lẽ giảm $R_{\text{on}}$ làm mạch tốt hơn) thì **`Vout` càng lúc càng xấu (gần như không chạy)**.

---

## 2. Top 3 giả thuyết cần kiểm chứng (theo thứ tự xác suất)

| # | Giả thuyết | Cơ chế vật lý giải thích vì sao `WP` tăng $\to$ `Vout` xấu hơn | Cách kiểm chứng nhanh |
|---|---|---|---|
| **H1** | **3 TG top-plate (`Vcm`/short) nối vào nút nổi `to_comp_p/n` bị rò $I_{\text{off}}$ + quá nhiều $C_{jd}(V)$ & clock feedthrough** | Các nút `to_comp_p/n` thả nổi suốt pha chuyển đổi ($25\text{ ns}$). `pmos1vlvt` có $I_{\text{off}}$ cao và $C_{jd}$ tỷ lệ thuận `WP`; khi `WP` tăng, dòng rò và điện tích bơm vào nút nổi tăng tỷ lệ thuận, làm trôi điện áp so sánh & sai bit liên hoàn. | **Test A:** Thay tạm 3 TG top-plate bằng ideal switch, giữ nguyên TG ở `Switch NW`, rồi tăng `WP` xem còn hỏng không. |
| **H2** | **Quá tải tụ cổng $C_g$ trên toàn mạng Switch NW** | Có ~91 TG đang cùng dùng `WN = 10u` và `WP` lớn $\to$ tổng $C_g$ làm sườn xung điều khiển `Sb`/`db` bị chậm, gây **trùng dẫn (overlap / shoot-through)** giữa nhánh `Vrefp` và `Vrefn` hoặc đóng chưa kịp trước khi comparator chốt. | **Test B:** Đo trực tiếp dạng sóng xung điều khiển tại chân `C` và `CB` của TG MSB + đo dòng từ nguồn `Vrefp`/`Vrefn`. |
| **H3** | **Lỗi đấu nối bên trong cell `TG`: Bulk PMOS nối nhầm `gnd` hoặc đảo pha `C`/`CB`** | Nếu Bulk PMOS nối nhầm `gnd`, diode `P+/N-well` sẽ phân cực thuận kẹp áp nút quanh `~650 mV` và dòng kẹp tăng mạnh theo `WP`. Nếu đảo `C`/`CB`, PMOS mở lúc lẽ ra phải tắt. | **Test C:** Mở schematic cell `TG` kiểm tra trực tiếp chân `B` của PMOS (`vdd` = `1 V`), NMOS (`gnd` = `0 V`) và kiểm tra cực `C`/`CB` tại nút cổng. |

---

## 3. Kế hoạch đo dòng `iprobe` so sánh Ideal vs TG (Bổ sung góp ý của Sếp)

### 4 vị trí vàng đặt `analogLib/iprobe`
1. **`IPRB_TOP_P` (Nút top-plate `to_comp_p` — giữa 3 TG `Vcm`/short và mảng tụ):** Quan trọng nhất để đo dòng rò $I_{\text{off}}$ và xung clock feedthrough làm trôi nút nổi trong pha Hold/Conversion.
2. **`IPRB_VIN` (Nối tiếp công tắc đầu vào `Vin`):** Đo dòng nạp trong pha Sample và dòng rò từ `Vin` lọt qua trong pha Hold.
3. **`IPRB_VREFP` và `IPRB_VREFN` (Tại chân nguồn tham chiếu cấp cho `Switch NW`):** Phát hiện ngay hiện tượng trùng dẫn (shoot-through) giữa `Vrefp` và `Vrefn` (dòng vọt lên hàng mA thay vì xung nạp tụ ngắn rồi về `0`).
4. **`IPRB_BULK_P` (Chân Bulk của PMOS trong 1 TG đại diện):** Nếu có dòng DC khác `0` ($\mu\text{A}$–$\text{mA}$) thì chắc chắn dính lỗi diode thuận (H3).

### Quy trình xử lý số liệu đúng trong Cadence (Tránh 4 bẫy đo)
1. **Bật lưu dòng:** `ADE -> Outputs -> Save All -> Select device currents = all`.
2. **Tách riêng pha Sample và pha Hold khi zoom:** Trong pha Sample, dòng nạp $I = C \frac{dV}{dt}$ cỡ hàng trăm $\mu\text{A}$–$\text{mA}$ sẽ che khuất hoàn toàn dòng rò cỡ $\text{nA}$. Phải `clip()` đúng cửa sổ pha Hold (sau khi xung lấy mẫu tắt ổn định) để soi dòng rò.
3. **Tính trực tiếp sụt áp do dòng rò bằng tích phân:**
   $$\Delta V_{\text{droop}} = \frac{1}{C_{\text{tot}}} \int_{t_{\text{hold,start}}}^{t_{\text{hold,end}}} I_{\text{probe}}(t)\,dt$$
   Biểu thức Calculator: `integ(clip(IT("/IPRB_TOP_P/PLUS") t1 t2)) / C_tot` (so với ngân sách $< 97.66\;\mu\text{V}$ cho $0.1\text{ LSB}_{\text{SE}}$).
4. **Cẩn thận bẫy vòng kín (closed-loop divergence):** Nếu so sánh dạng sóng Ideal vs TG trên toàn mạch SAR đang chạy vòng kín, chỉ cần sai 1 bit MSB đầu tiên là toàn bộ dòng các bit sau sẽ khác hẳn nhau (không phải do rò mà do mã bit đã rẽ nhánh khác). Hãy **cố định tín hiệu điều khiển hoặc kiểm tra từ chu kỳ bit đầu tiên (`d9`/`d7`)** nơi 2 mạch bắt đầu tách nhau.

---

## 4. Kết quả đo dự kiến điền sau phiên chạy tới
*(Dùng file mẫu [template_debug_session_log.md](./template_debug_session_log.md) để ghi kết quả chi tiết từng lần chạy).*
