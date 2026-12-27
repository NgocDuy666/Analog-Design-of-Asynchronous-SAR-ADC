# [Mẫu] Nhật ký phiên Debug mạch Cadence

- **Mã phiên:** `DBG-YYYYMMDD-01`
- **Mạch test:** `ADC / ...`
- **Liên kết Bug:** `BUG-01` (hoặc mô tả ngắn lỗi)

---

## 1. Giả thuyết kiểm tra trong phiên này
- **Giả thuyết:** *(Ví dụ: 3 TG top-plate `1vlvt` gây rò dòng / tụ ký sinh quá lớn trên nút nổi `to_comp_p/n` khi tăng `WP`)*
- **Thay đổi cô lập (chỉ đổi 1 biến mỗi lần):** *(Ví dụ: Thay tạm 3 TG top-plate bằng `ahdlLib/switch`, giữ nguyên `Switch NW` dùng TG `WN=10u`, quét `WP = 5u, 10u, 20u`)*

---

## 2. Số liệu đo `iprobe` & điện áp (Ideal vs TG)

| Điểm đo (`iprobe` / node) | Pha đo (`Sample` / `Hold`) | Giá trị bản Ideal | Giá trị bản TG | Chênh lệch / Bất thường |
|---|---|---|---|---|
| `IPRB_TOP_P` (dòng nút nổi) | Hold (`t1..t2`) | | | |
| $\Delta V_{\text{droop}} = \frac{1}{C_{\text{tot}}}\int I\,dt$ | Hold (`25 ns`) | | | |
| `IPRB_VREFP` / `IPRB_VREFN` | Chuyển bit MSB | | | *(Có shoot-through mA không?)* |
| `IPRB_BULK_P` (chân Bulk PMOS) | Sample / Hold | `0 A` | | *(Có diode thuận không?)* |
| `V(to_comp_p)` / `V(vout)` | Cuối chu kỳ | | | |

---

## 3. Kết luận & Hành động tiếp theo
- **Giả thuyết được:** `[ ] Xác nhận` / `[ ] Bác bỏ` / `[ ] Cần đo thêm`
- **Nguyên nhân gốc phát hiện được:** `...`
- **Chỉnh sửa sẽ làm ở phiên tới:** `...`
