# Báo cáo cá nhân — TrinhDucManh-2A202603167

## 1. Thông tin thành viên

- Họ tên: Trịnh Đức Mạnh
- MSSV: `2A202603167`
- Email: `trinhducmanh204@gmail.com`
- Bí danh & vai trò trong nhóm: `P4` — Trưởng QC (phụ trách `sequence_04`; chịu trách nhiệm `ket-qua/qc6.csv`, `ket-qua/decision.md`, đối chiếu nguyên nhân gốc `LBL/MDL/SNS/PRC`, và kiểm tra tính nhất quán có con số cho mọi kết luận của nhóm).

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Chủ trì hoàn thiện hồ sơ QC 6 & Quyết định bàn giao theo đơn vị nhỏ nhất**:
  - Rà soát, chuẩn hóa toàn bộ `15` dòng (`5 sequence × 3 camera`) trong [ket-qua/qc6.csv](../../ket-qua/qc6.csv) và bảng quyết định [ket-qua/decision.md](../../ket-qua/decision.md), đảm bảo nhất quán tuyệt đối giữa `track_health_01..04.csv`, `flags_01..04.csv` (`13` cờ từ `11` luật), `flags_holdout.csv` (`6` cờ từ `sequence_05` chạy 1 lần với ngưỡng giữ nguyên), `check_report.md` và `present.pdf`.
  - Lập **Bảng đối chiếu nguyên nhân gốc (`LBL / MDL / SNS / PRC`)** cho đủ `9` lỗi độc lập trên toàn bộ `sequence_01..05` (`seq01`: `cam03` calib `SNS`, `T3` size drift `LBL`; `seq03`: `cam05` sync `PRC`/`SNS`, `T2` yaw flip `LBL`, `T4↔T6` ID swap `LBL`; `seq04`: `T5` size plausible `LBL`, `T90` ghost `MDL`/`LBL`; `seq05` hold-out: `cam01 f12–19` calib `SNS` `0.75 deg` / yaw `-0.70°`, `T3↔T8 f14–15` ID swap `LBL` `95/91 m/s`), kiểm tra mọi nhận định đều gắn với số liệu định lượng cụ thể và điều kiện mở lại rõ ràng.
  - Kiểm chứng trực tiếp dữ liệu số liệu thô (`labels.json`, `calib_log.json`, `detections_2d.json`, `lidar/*.pcd` — không đưa ảnh `.jpg` vào AI) của `sequence_04` và `sequence_05`, xác nhận `10/11` track thật của `seq04` có `346–735` điểm LiDAR/frame so với `0` điểm của `T90`, và hoàn tất chuyển 3 dòng `sequence_05` trong `qc6.csv` / `decision.md` sau khi có `flags_holdout.csv`.
- **Ngưỡng đã đề xuất / thẩm định và con số làm căn cứ (trọng tâm `sequence_04` và biên an toàn QC)**:
  - `car_size_range.l = [3.0, 6.0]` m: trên `41` track của `track_health_01..04.csv`, `40/41` track có `l_mean ∈ [4.21, 4.90] m`; chỉ riêng `seq04 T5` đạt `l_mean = 9.50 m` (ngoài biên trên `+58%`), tách tuyệt đối không sinh cờ sai trên `seq02` sạch (`l ∈ [4.21, 4.63] m`).
  - `min_points: 10`, `no_support_frames: 3` và luật mở rộng `unmatched_2d_frames: 3`: trên `40/41` track thật số điểm LiDAR nằm trong `[336, 735]` điểm/frame và luôn khớp box 2D, còn `seq04 T90` có đúng `0` điểm LiDAR trong `8` frame liên tiếp (`f4–11`) và `0/16` khung chiếu khớp 2D (`median_residual_px` rỗng).
  - Giữ nguyên tiêu chí lô `calib_deg: 0.5` (`~9 px` tại `fx = 1000 px`), đồng thời dùng phân bố nền `sequence_02` (`1.60–3.06 px`) và `sequence_04` (`1.46–4.43 px`) làm chuẩn xác minh điều kiện mở lại (`Rework -> Release`).
- **Cờ đã xem và xác nhận trực quan trên CVAT (`sequence_04`, Task `42` trên CVAT `2.81.0`, `3` lượt — `3/3` cờ đúng)**:
  - Đã đóng gói `../d27-cvat/seq04.zip`, đẩy đủ `11` Track vào task `D27-BFTS-seq04` (Task `42`) và mở đúng `3` lượt (ghi đủ `3` dòng trong `ket-qua/audit_log.csv`, nâng tổng quỹ nhóm lên `21/30` lượt, hoàn tất `5/5` sequence):
    1. `size_plausible` — `sequence_04`, `frame 0`, `track_id=5`, `cam01` (**đúng**): trên 3D/Top/Side hộp `T5` (`l = 9.50 m`, `w = 1.77 m`, `h = 1.50 m`, `res = 8.5 px`) kéo dài gấp đôi cụm điểm LiDAR xe con (hai đầu hộp rỗng), trên `cam01` chỉ là `1` xe con thường → xác nhận lỗi nhãn **`LBL`**.
    2. `no_support` + `unmatched_2d` — `sequence_04`, `frame 4`, `track_id=90`, `cam01` (**đúng**): hộp `T90` (`4.5 × 1.8 × 1.5 m`) hoàn toàn trống trơn không có điểm LiDAR thân xe (`0` điểm phía trên mặt đường) và không có xe trên ảnh `cam01` → xác nhận box ma (`ghost`, **`MDL`/`LBL`**).
    3. Xác nhận chéo `sequence_04`, `frame 8`, `track_id=90`, `cam05` (**đúng**): tại `f8` hộp `T90` tiếp tục trống `0` điểm LiDAR thân xe và không có xe trên ảnh `cam05` → chốt xóa box ma `T90` (`f4–11`).
- **Một lần đổi ý khi thấy số liệu mới**:
  - **Đổi ý về đơn vị quyết định trên `sequence_04` và nguyên nhân của `T5`**: Ban đầu khi thấy `flags_04.csv` báo `3` cờ (`size_plausible` ở `T5`, `no_support` và `unmatched_2d` ở `T90`), tôi dự định đưa ra quyết định **Rework cả `sequence_04`** (hoặc Rework chung cả 3 camera). Tuy nhiên khi đối chiếu kỹ `track_health_04.csv` và thống kê từng camera trong `check_report.md`, số liệu cho thấy:
    - Cả 3 camera của `sequence_04` đều sạch calibration và đồng bộ (`cam01`: đỗ `2.58 px`, chạy `2.09 px`, `a = -0.084`; `cam03`: đỗ `1.79 px`, chạy `2.92 px`, `a = 0.089`; `cam05`: đỗ `3.08 px`, chạy `2.31 px`, `a = -0.115`).
    - Hai track lỗi `T5` và `T90` không hề chiếu vào `cam03`, và `9/11` track còn lại (`T1–4, T6–10`) sạch hoàn toàn (`size_cv = 0.0`, `l ∈ [4.25, 4.79] m`, `res ∈ [1.5, 4.4] px`).
    - Riêng `T5` (`l = 9.50 m`), nếu chỉ nhìn chiều dài dễ tưởng xe tải/bus gắn nhầm class, nhưng số liệu `w = 1.77 m`, `h = 1.50 m` (chuẩn xe con) đi kèm `median_residual_px = 8.5 px` lại cho thấy hộp bị kéo dài sai tâm chiếu trên ảnh (`LBL`).
  - Vì vậy tôi đã thu gọn quyết định về **đơn vị nhỏ nhất**: **Release** riêng `cam03` và `9/11` track sạch trên `cam01`/`cam05`, chỉ **Rework** đúng `T90` (`f4–11`) và `T5` (`f0–19`) kèm điều kiện kiểm lớp/kích thước trên CVAT.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ**:
  - Đối chiếu **độ lệch trung vị của nhóm xe đỗ (`v <= 1 m/s`) với nhóm xe chạy (`v > 1 m/s`) trên cùng một camera**, kết hợp kiểm tra bước nhảy theo thời gian (`CUSUM`) và hệ số dốc hồi quy `px = a·v + b`:
    - **Lỗi Calibration (`SNS`)**: xe đỗ và xe chạy lệch **như nhau**, không phụ thuộc tốc độ (`a ≈ 0`), và thường xuất hiện bước nhảy bậc thang giữ nguyên từ một frame (`seq01 cam03`: `f0–7` sạch `1.15–3.05 px`, từ `f8–19` nhảy lên `17.90–20.27 px`, xe đỗ `15.84 px` vs xe chạy `13.28 px`, `a = -0.127`).
    - **Lỗi Đồng bộ thời gian (`PRC`/`SNS`)**: xe đỗ vẫn **khớp ảnh**, chỉ xe chạy bị lệch và độ lệch tăng tuyến tính theo tốc độ (`seq03 cam05`: xe đỗ `2.08 px` vs xe chạy `9.59 px`, `moving-static = 9.7 px`, `a = 1.981 px/(m/s)`, `r = 0.494`, ước lượng `Δt ≈ 179.4 ms`).

## 3. Bằng chứng

- [ket-qua/qc6.csv](../../ket-qua/qc6.csv): Phiếu QC 6 đủ `15` dòng (`5 sequence × 3 camera`), nhất quán mã nguyên nhân gốc `LBL/MDL/SNS/PRC`, đơn vị nhỏ nhất, `flags_confirmed` đã đối khớp CVAT (`sequence_04`: `3, 0, 3`) và điều kiện mở lại có số đo cụ thể cho cả `sequence_01..05`.
- [ket-qua/decision.md](../../ket-qua/decision.md): Bảng quyết định bàn giao tách rõ `Release / Rework` ở đơn vị nhỏ nhất, Bảng đối chiếu `9` lỗi (`seq01..05`) ↔ mã nguyên nhân gốc, và tổng hợp thực trạng xác nhận CVAT `21/30` lượt (`5/5` sequence).
- [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv), [ket-qua/track_health_04.csv](../../ket-qua/track_health_04.csv), [ket-qua/flags_04.csv](../../ket-qua/flags_04.csv) và [ket-qua/flags_holdout.csv](../../ket-qua/flags_holdout.csv): `3` lượt xác nhận CVAT Task `42` của `P4` trên `sequence_04` (`3/3` cờ `yes,yes`), số liệu gốc `11` track (`9/11` sạch) và kết quả hold-out `sequence_05` (`6/6` cờ `yes,yes`).
- [ket-qua/check_report.md](../../ket-qua/check_report.md) và [ket-qua/thresholds.yaml](../../ket-qua/thresholds.yaml): Đối chiếu nhất quán ngưỡng và bảng tách calibration / đồng bộ trên `12` cặp `(seq, cam)`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian (time-sync offset)** giữa đồng hồ ảnh camera và đồng hồ LiDAR/nhãn 3D (chữ ký `moving_only`). Khi hai cảm biến lệch nhau một khoảng thời gian `Δt`, xe đỗ (`v ≈ 0`) gần như không đổi vị trí nên hộp chiếu vẫn khớp thân xe trên ảnh; ngược lại, xe đang chạy đã di chuyển quãng đường `Δs = v · Δt`, khiến hộp chiếu trượt lệch khỏi thân xe trên ảnh (càng nhanh hoặc càng gần camera càng lệch mạnh). Mã nguyên nhân gốc theo quy định là **`SNS`** (đồng bộ cảm biến) hoặc **`PRC`** (quy trình ghép/xử lý timestamp).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Vì `sequence_05` là **tập kiểm tra độc lập (hold-out)** dùng để đánh giá khả năng tổng quát hóa thực sự của bộ ngưỡng và quy tắc kiểm định trên dữ liệu chưa từng gặp. Nếu không khóa ngưỡng bằng tag `lock-d27` trước khi nhận `sequence_05`, nhóm có thể vô tình hoặc cố ý chỉnh ngưỡng theo lỗi đã thấy ở `sequence_05` (rò rỉ dữ liệu kiểm tra / quá khớp — *data leakage / overfitting*), làm kết quả đo độ chính xác và tỉ lệ bắt lỗi mất tính khách quan.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời:
     - **Hai nguyên nhân có thể**:
       1. **Tráo / đổi ID (`ID swap`, `LBL`)**: giữa hai frame liên tiếp (`Δt = 0.1 s`), `track_id` của xe này bị gán nhầm sang một xe khác đang đứng cách đó `~8 m` (ví dụ cặp `T4 ↔ T6` ở `seq03` f11→12 tạo ra `84 m/s`).
       2. **Đặt sai vị trí hộp đột ngột / lỗi nhảy tọa độ hoặc mất đồng bộ frame (`LBL`/`PRC`)**: chỉ có một xe nhưng cuboid của track đó bị kéo nhảy vọt sang vị trí sai (hoặc ghép nhầm hộp ma / thiếu mốc thời gian giữa các frame).
     - **Một lượt mở ảnh để phân biệt**: Mở đúng **frame xảy ra bước nhảy** (frame `t` ngay sau khoảng nhảy `t−1 → t`) trên camera nhìn thấy rõ khu vực đó (kết hợp xem vị trí 3D của track): nếu thấy **hai xe thật khác nhau** cùng tồn tại ở hai vị trí trước và sau bước nhảy và hai `track_id` tráo chỗ cho nhau thì là **ID swap**; còn nếu vị trí mới không có xe tương ứng hoặc hộp bị đặt lệch hẳn khỏi cụm điểm LiDAR của chính chiếc xe duy nhất đó thì là **lỗi kéo/nhảy tọa độ hộp (hoặc lỗi timestamp)**.
