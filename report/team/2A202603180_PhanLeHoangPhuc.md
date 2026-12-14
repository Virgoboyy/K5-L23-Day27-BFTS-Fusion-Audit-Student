# Báo cáo cá nhân — PhanLeHoangPhuc-2A202603180

## 1. Thông tin thành viên

- Họ tên: Phan Lê Hoàng Phúc
- MSSV: `2A202603180`
- Email: `phuchoang.path@gmail.com`
- Bí danh & vai trò trong nhóm: `P2` — **Trưởng guideline** (phân tích `track_health_01..04.csv`, chốt `ket-qua/thresholds.yaml` kèm `# lý do:`, hoàn thiện `ket-qua/check_report.md` gồm bảng đúng/sai, Precision/Recall và tách calibration vs đồng bộ) & phụ trách kiểm tra `sequence_02` trên CVAT.

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ** (từ `ket-qua/track_health_01..04.csv` và kiểm chứng 0 cờ sai trên `sequence_02` sạch):
  - `calib_deg: 0.5` (giữ nguyên tiêu chí lô), `calib_min_frames: 3` (tách nhiễu đơn frame max `5.7 px` trên `seq02` sạch khỏi lỗi kéo dài `12` frame ở `seq01 cam03` và `10` frame ở `seq03 cam05`).
  - `moving_speed_ms: 1.0`: 41 track tách rõ thành 25 track đỗ `<= 0.75 m/s` và 16 track chạy `[6.77, 13.36] m/s`.
  - `moving_px: 6.0`: trên `seq02` sạch chênh lệch moving–static max `4.5 px`, trong khi `seq03 cam05` lệch `6.6–13.8 px` tại `f0–9`.
  - `max_accel_ms2: 60.0`: nhiễu tọa độ trên `seq02` sạch cho gia tốc cục bộ tối đa `25.8 m/s²` (`T3`), đặt `60.0 m/s²` đạt 0 cờ sai mà vẫn bắt cặp đổi ID `seq03 T4/T6` (`844–850 m/s²`).
  - Hiệu chỉnh `CUSUM` (`cusum_mu0: 2.5`, `cusum_k: 1.5`, `cusum_h: 8.0`) dựa trên phân bố nền `1.6–3.1 px` của 3 camera trên `seq02` sạch (CUSUM max `< 2.0 px` trên `seq02`, bắt chính xác điểm đổi `f8` của `seq01 cam03`).
- **Một cờ / mẫu đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao):**
  - `sequence_02 / frame 0 / track_id 7 & 9 / cam01` (và kiểm thêm `track_id 1` tại `frame 6`): xác nhận **sequence sạch** về calibration, đồng bộ thời gian và hướng đầu (không có xe lật 180°); ghi nhận hai xe chạy `T7` và `T9` đi sát/chồng nhẹ ở các frame đầu (khớp với `BEV IoU = 0.520` tại f0 trong `check_report.md`, củng cố quyết định bỏ luật `box_overlap`) và một vài xe đỗ (`T1`, `T5`) lún nhẹ dưới 10–15 cm (`z_bot ≈ -1.88 m`, vẫn nằm trong dung sai `ground_tol_m = 0.30 m`).
- **Một lần đổi ý khi thấy số liệu mới:**
  - Ban đầu dự định thêm luật `box_overlap` để bắt lỗi va chạm/chồng hộp, nhưng khi kiểm thử trên `sequence_02` sạch phát hiện hai track `T7` và `T9` đi gần nhau có `BEV IoU` lên tới `0.520` (f0), `0.447` (f1), `0.419` (f2) — dùng `box_overlap` sẽ sinh cờ sai trên sequence sạch nên đã loại bỏ và thay bằng `accel_spike` + `unmatched_2d`.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ:**
  - So sánh độ lệch hình chiếu giữa **xe đỗ** và **xe chạy** kết hợp hệ số dốc hồi quy OLS `px = a·v + b`:
    - **Lệch calibration (`seq01 cam03`, `f8–19`):** xe đỗ (`15.8 px`, f8–19: `17.0–19.5 px`) và xe chạy (`13.3 px`, f8–19: `18.3–22.2 px`) lệch như nhau, độ dốc `a = -0.127 ≈ 0`, CUSUM báo bậc thang tại `f8`.
    - **Lệch đồng bộ (`seq03 cam05`, `f0–19`):** xe đỗ khớp (`2.1 px`), chỉ xe chạy lệch (`9.6 px`, f0–9: `8.8–15.5 px`), độ dốc `a = 1.981 px/(m/s)` (`r = 0.494`, `Δt ≈ 179.4 ms`).

## 3. Bằng chứng

- [ket-qua/thresholds.yaml](../../ket-qua/thresholds.yaml): chốt toàn bộ ngưỡng của 11 luật (mức B/C) kèm `# lý do:` từ phân bố thực tế `track_health_01..04.csv`.
- [ket-qua/check_report.md](../../ket-qua/check_report.md): bảng tổng hợp 11 luật, phân tích `sequence_02` sạch (0 cờ sai), bảng tách calibration vs đồng bộ (OLS & CUSUM) và cập nhật Precision/Recall sau xác nhận mắt.
- [ket-qua/flags_02.csv](../../ket-qua/flags_02.csv): kiểm chứng `sequence_02` đạt `0` cờ sai.
- [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv): lượt mở ảnh xác nhận `sequence_02` với `reviewer=P2` (do `P3` ghi nhận).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nằm ở **đồng bộ thời gian (timestamp sync)** giữa camera và LiDAR/nhãn, vì xe đỗ không di chuyển nên vẫn khớp ảnh còn xe chạy đã dịch chuyển một quãng `v·Δt` trong khoảng trễ. Mã nguyên nhân gốc là **`SNS` / `PRC`** (cảm biến hoặc quy trình ghép timestamp của pipeline thu thập).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để tránh **overfitting / data leakage** (chỉnh ngưỡng chạy theo dữ liệu kiểm tra), đảm bảo đánh giá khách quan khả năng tổng quát hóa của bộ luật trên tập hold-out `sequence_05` đúng như điều kiện nghiệm thu thực tế.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) ID swap** (trao đổi `track_id` giữa hai xe ở gần nhau giữa hai frame liên tiếp) hoặc **(2) lỗi gán nhãn nhảy vị trí / nhiễu cục bộ** (hộp của cùng một track bị kéo lệch đột ngột sang vị trí khác rồi quay lại). Chỉ cần **1 lượt mở ảnh** tại frame xảy ra bước nhảy (`f` và đối chiếu `f-1` trên CVAT): nếu thấy `track_id` nhảy sang nằm khít trên thân một chiếc xe khác đang tồn tại thì là **ID swap**, còn nếu hộp nhảy ra khoảng trống/lệch hẳn khỏi thân xe thì là **lỗi vị trí nhãn**.
