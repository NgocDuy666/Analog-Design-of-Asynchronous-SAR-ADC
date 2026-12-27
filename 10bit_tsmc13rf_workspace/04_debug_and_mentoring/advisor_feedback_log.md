# Nhật ký góp ý của Sếp & Thầy + Phân tích kỹ thuật

Tài liệu này lưu lại toàn bộ góp ý chuyên môn nhận được trong quá trình thiết kế để đảm bảo mọi hành động chỉnh sửa mạch đều truy nguyên được lý do.

---

## 1. Góp ý của Sếp — Đo dòng (`probe i`) so sánh Ideal vs TG

- **Nguyên văn góp ý:**  
  > *"Này e phải probe i để xem dòng, so sánh giữa trường hợp ideal và tg."*
- **Kiểm chứng & đánh giá:** **Hoàn toàn đúng về mặt phương pháp** (trong Analog IC, nhìn điện áp `Vout` chỉ thấy hậu quả, nhìn dòng `I` mới thấy nguyên nhân gốc: rò kênh, rò diode bulk, trùng dẫn nguồn, hay nạp không kịp).
- **4 bẫy kỹ thuật cần tránh khi thực hiện trong Cadence:**
  1. **Thang đo $C\frac{dV}{dt}$ che khuất dòng rò:** Dòng nạp tụ pha Sample cỡ mA che lấp dòng rò pha Hold cỡ nA $\to$ phải dùng `clip()` cắt riêng pha Hold.
  2. **Chỉ đo nhánh `D/S` mà quên nhánh Bulk `B`:** Nếu Bulk nối sai gây diode thuận, dòng thoát qua chân `B` thay vì `S` $\to$ phải probe thêm chân Bulk.
  3. **Mạch SAR vòng kín phân kỳ sau lỗi bit đầu tiên:** Khi sai 1 bit, logic rẽ nhánh khác khiến dòng toàn chu kỳ sau lệch hoàn toàn khỏi bản Ideal $\to$ chỉ so sánh chặt trước thời điểm sai bit đầu tiên hoặc chạy open-loop / testbench cô lập.
  4. **Quên bật `Save All currents = all`:** Dùng `analogLib/iprobe` sẽ sạch và ít lỗi hơn bấm trực tiếp vào chân pin.
- **Hành động áp dụng:** Triển khai 4 vị trí vàng `iprobe` và tính $\Delta V_{\text{droop}} = \frac{1}{C_{\text{tot}}}\int I\,dt$ theo hướng dẫn ở [active_bugs_and_debug_plan.md](./active_bugs_and_debug_plan.md).

---

## 2. Góp ý của Thầy — Không tăng `W` đơn quá lớn, thay bằng `m` (multiplier)

- **Nguyên văn góp ý:**  
  > *"E tăng w quá lớn thì có thể model nó ko chính xác, nên có thể thay vì tăng w e tăng m (multi)."*
- **Kiểm chứng & đánh giá:** **Hoàn toàn chính xác theo thực hành thiết kế PDK (BSIM binning & layout matching).**
  - Khi `W` vượt khỏi phạm vi bin mô hình chuẩn của PDK, tham số nội suy không còn sát silicon thực tế; đồng thời điện trở cổng $R_g$ tăng cao.
  - Dùng transistor đơn vị `W_unit` nằm trong vùng tin cậy rồi nhân lên bằng **`m` (multiplier)** và/hoặc **`nf` (number of fingers)** giúp giữ đúng mô hình, dễ layout đối xứng và dễ scale theo trọng số nhị phân trong CDAC.
- **Bổ sung kỹ thuật (`nf` vs `m`):**
  - `m` tạo nhiều transistor rời song song $\to$ giữ nguyên tụ tiếp giáp trên mỗi phần tử ($C_{jd,\text{tot}} = m \cdot C_{jd,1}$).
  - `nf` chia nhiều ngón dùng chung vùng khuếch tán S/D $\to$ **giảm gần 50% tụ tiếp giáp $C_{jd}$** so với `m` cùng tổng độ rộng!
  - Khuyến nghị: kết hợp `W_unit = 1 µm`, `L = 130 nm` (hoặc `W_unit = 2.5 µm`), dùng `nf` bên trong 1 unit cell để giảm $C_{jd}$, và dùng `m` ở cấp mảng CDAC để scale tỷ số nhị phân (`m = 1, 2, 4, 8...`).
- **Hành động áp dụng:** Cập nhật tham số trong `TG` cell từ `WN = 10u, WP = 5u` sang dạng `W_unit + nf + m` (chi tiết bảng quy đổi ở [tg_sizing_summary_and_adexl_guide.md](../03_switches_tg_bootstrap/tg_sizing_summary_and_adexl_guide.md)).
