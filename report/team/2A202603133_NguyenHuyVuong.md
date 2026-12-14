# Báo cáo cá nhân — NguyenHuyVuong-2A202603133

## 1. Thông tin thành viên

- Họ tên: Nguyễn Huy Vượng
- MSSV: `2A202603133`
- Email: `vuongvnbn1@gmail.com`
- Bí danh & vai trò trong nhóm: `P5` — Điều phối & Quản lý fork (`sequence_05` hold-out; phụ trách repo fork công khai chung, phân công & chốt `TEAM.md`, kiểm `check_setup.py` và `labkit --checkpoint`, điều phối các mốc T1–T6, rà soát tổng thể `report/team/group_report.md` và hồ sơ nộp bài).

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Quản lý fork chung, phân công nhóm và kiểm tra môi trường / CVAT**:
  - Khởi tạo và quản lý repo fork công khai chung `K5-L23-Day27-BFTS-Fusion-Audit-Student`, phân quyền collaborator cho cả 5 thành viên và chốt bảng phân công cân bằng 5 máy = 5 sequence (`P1: seq01`, `P2: seq02`, `P3: seq03`, `P4: seq04`, `P5: seq05`) trong `TEAM.md` để hạn chế xung đột Git.
  - Cài đặt phụ thuộc (`pyyaml 6.0.4`, `cvat-sdk 2.85.0`), giải nén dữ liệu thực hành `day27_practice.zip` và hold-out `day27_holdout_seq05.zip` vào `data/` (được `.gitignore` chặn, không rò dữ liệu vào Git).
  - Phát hiện CVAT local trên máy đang ở bản `2.82.1` (chưa hỗ trợ chiếu cuboid 3D lên ảnh camera), sao lưu 3 volume (`cvat_data.tgz`, `cvat_db.tgz`, `cvat_keys.tgz`) vào `~/cvat-backups/2026-12-14-v2.74.0-284-gbc2fdaebb` và nâng cấp thành công lên **`v2.85.0`** (`python check_setup.py --data data --cvat-url http://localhost:8080` đạt `Sẵn sàng.`).
  - Đóng gói `../d27-cvat/seq05.zip` ra ngoài repo và đẩy task 3D `D27-BFTS-seq05` (Task ID `42`, `10` Track) lên CVAT `v2.85.0` để trực tiếp xác nhận mắt `3` lượt cho `sequence_05` sau mốc `lock-d27`.
- **Ngưỡng đã rà soát và con số làm căn cứ**:
  - Đối chiếu phân bố 41 track trong `ket-qua/track_health_01..04.csv` trước mốc khóa `lock-d27`: thống nhất giữ nguyên `calib_deg: 0.5` (tiêu chí lô), `calib_min_frames: 3` (tách nhiễu đơn frame max `5.7 px` trên `seq02` sạch khỏi bước nhảy `12` frame ở `seq01 cam03` và `8` frame ở `seq05 cam01`), `moving_px: 6.0` (tách nền `seq02` max `4.5 px` khỏi `seq03 cam05` `6.6–13.8 px`), và `v_max_car_ms: 50` (tách 39/41 track bình thường `<= 14.1 m/s` khỏi cặp đổi ID `84.4–84.5 m/s` ở `seq03` và `91–95 m/s` ở `seq05`).
- **Cờ trọng tâm thuộc `sequence_05` (hold-out chạy 1 lần sau `lock-d27`, đã mở mắt xác nhận `3` lượt trên CVAT `v2.85.0` Task 42)**:
  - Lượt 1 `(seq05, f12, track 1, cam01)` & Lượt 2 `(seq05, f12, track 7, cam01)`: hộp chiếu xe đỗ `track 1` lệch hẳn khỏi thân xe và xe chạy `track 7` lệch tương đương xe đỗ → xác nhận `calib_step` (`0.75 deg`, `f12–19`) & `calib_cusum` (`CUSUM hit = f12`, `max = 72.8 px`, đỗ `13.40 px` vs chạy `12.41 px`, OLS `a = -0.197 ≈ 0`, quét yaw `-0.70°` giảm dư về `2.04 px`) là lỗi **`SNS`** (calibration), không phải đồng bộ.
  - Lượt 3 `(seq05, f15, track 3, cam03)`: xác nhận trực quan `ID` bị tráo giữa `track 3` và `track 8` từ `f14→15` → xác nhận `implied_speed` (`95 / 91 m/s`) & `accel_spike` (`947 / 943 m/s²`) là lỗi **`LBL`** (`ID swap`).
  - Các camera còn lại `cam03` (`2.29–2.62 px`) và `cam05` (`2.09–2.18 px`) sạch cảm biến (`0` cờ calib/sync).
- **Một lần đổi ý khi thấy số liệu mới**:
  - Ban đầu trong phân công nhóm dự kiến để P1 gộp cả `sequence_01`, `sequence_05` và viết `check_report.md`, còn P5 chỉ điều phối. Khi rà lại khối lượng 4 sequence thực hành (`10–11` track, `200–208` box mỗi sequence) và áp lực mốc phút 80, mình đã chủ động điều chỉnh lại phân công thành **5 máy = 5 sequence** (chuyển `check_report.md` sang P2 và nhận giữ `sequence_05` cùng quản lý fork), đồng thời kiểm tra lại tính nhất quán số lượt `audit_log.csv` (`12/30` gồm 2 lượt P2 và 10 lượt P3) giữa `check_report.md` và `group_report.md`.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ**:
  - So sánh trực tiếp độ lệch hình chiếu trung vị giữa **xe đỗ (`v <= 1 m/s`) và xe chạy** trên cùng camera: nếu cả hai nhóm cùng lệch một khoảng tương đương từ một frame trở đi và độ dốc hồi quy theo vận tốc `a ≈ 0` (như `seq01 cam03 f8–19`: đỗ `15.84 px` vs chạy `13.28 px`, hay `seq05 cam01 f12–19`: đỗ `13.40 px` vs chạy `12.41 px`) thì chắc chắn là **lệch calibration (`SNS`)**; ngược lại nếu xe đỗ khớp (`~2 px`) còn xe chạy lệch mạnh tỉ lệ thuận với tốc độ (`a > 0`, như `seq03 cam05`: đỗ `2.08 px` vs chạy `9.59 px`, `a = 1.981 px/(m/s)`) thì là **lệch đồng bộ thời gian (`SNS`/`PRC`)**.

## 3. Bằng chứng

- [TEAM.md](../../TEAM.md): thông tin nhóm BFTS, phân công 5 vai trò & 5 sequence (`commit 8f15312`).
- [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv): `3` dòng xác nhận mắt của `P5` cho `sequence_05` trên CVAT `v2.85.0` Task 42 (tổng quỹ toàn nhóm `21/30` lượt, `5/5` sequence).
- [ket-qua/flags_holdout.csv](../../ket-qua/flags_holdout.csv) & [ket-qua/qc6.csv](../../ket-qua/qc6.csv): `6/6` cờ `sequence_05` sau tag `lock-d27` đã xác nhận `checked=yes, correct=yes` (`0` cờ sai).
- [report/team/group_report.md](group_report.md) & [ket-qua/present.pdf](../../ket-qua/present.pdf): báo cáo tổng hợp và slide cuối đã đồng bộ `21/30` lượt `audit_log.csv`, `19/19` cờ đúng (`100%`) và đủ `5/5` báo cáo cá nhân.
- Xác nhận toàn bộ hồ sơ qua `python -m labkit --checkpoint submit` (exit code `0`, không rò dữ liệu `data/` hay `.zip` vào Git).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian (time-sync)** giữa ảnh camera và LiDAR/nhãn 3D. Vì xe đỗ có vận tốc `v ≈ 0` nên độ trễ thời gian `Δt` không gây sai lệch vị trí, còn xe đang chạy đã dịch chuyển một quãng `Δs = v · Δt` nên hộp chiếu bị lệch khỏi thân xe theo hướng di chuyển. Mã nguyên nhân gốc là **`SNS`** (cảm biến/đồng bộ) hoặc **`PRC`** (quy trình xử lý timestamp).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để tránh **rò rỉ dữ liệu kiểm tra (data leakage)** và thiên lệch chỉnh ngưỡng theo đáp án (`overfitting` vào `sequence_05`). Khi khóa cứng `thresholds.yaml` tại tag `lock-d27` và chỉ chạy đúng 1 lần trên `sequence_05`, kết quả hold-out mới phản ánh khách quan khả năng bắt lỗi và tỷ lệ báo động giả của bộ kiểm tra trên dữ liệu mới chưa từng thấy.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời:
     - **Hai nguyên nhân có thể:** (1) **Đổi/nhầm ID (`ID swap`)** giữa hai xe ở hai vị trí khác nhau giữa hai frame liền kề (khiến cùng một `track_id` nhảy từ xe này sang xe kia trong `0.1 s`), hoặc (2) **Lỗi đặt sai vị trí cuboid / nhảy hộp đơn frame (`bad box`)** của chính một xe do gán nhãn nhầm hoặc mô hình dự đoán sai tâm hộp.
     - **Một lượt mở ảnh để phân biệt:** Mở đúng frame xảy ra bước nhảy (ví dụ frame `f_k` sau bước nhảy) trên camera thấy rõ track đó kèm nhãn `track_id` (bật màu theo instance): nếu thấy **hai xe thật** tại hai vị trí và hai hộp bị tráo `track_id` cho nhau thì là **`ID swap`**; nếu chỉ có **một xe** còn hộp của track đó nhảy lệch ra khoảng trống hoặc sai vị trí thân xe thì là **`bad box`**.
