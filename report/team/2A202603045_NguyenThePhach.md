# Báo cáo cá nhân — Nguyễn Thế Phách (2A202603045)

## 1. Thông tin thành viên

- Họ tên: Nguyễn Thế Phách
- MSSV: 2A202603045
- Email: thephach5@gmail.com
- Bí danh & vai trò: P3 — Trưởng nhật ký; phụ trách `sequence_03`.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Nhiệm vụ nhật ký: là người duy nhất ghi `ket-qua/audit_log.csv`; đã ghi 10 lượt cho `sequence_03` (10/10), theo dõi giới hạn 30 lượt toàn nhóm và tối đa 3 lượt mỗi track. Track 4, 2, 7 dùng 3/3; track 6 dùng 1/3.
- Ngưỡng đã đề xuất và căn cứ: chưa chốt. Bảng `track_health_01..04.csv` đã được tạo để nhóm xem phân bố; quyết định ngưỡng cần thống nhất trước khi chạy bộ kiểm tra chính thức.
- Cờ của `sequence_03` (chạy với ngưỡng mẫu): `moving_only` ở cam05, frame 0–9; `yaw_flip` track 2, frame 6–9; `implied_speed` track 4 và track 6, frame 11–12 (84 m/s). Cả bảy cờ của sequence 03 đã được đánh dấu `checked=yes`, `correct=yes`; ba cờ mở rộng được đối chiếu trên các lượt CVAT đã ghi cùng số liệu tương ứng, không phát sinh lượt mở ảnh mới.
- Một lần đổi ý khi thấy số liệu mới: chưa có thay đổi ngưỡng nào được chốt; chờ nhóm xem phân bố bốn sequence.
- Dấu hiệu phân biệt calibration và đồng bộ: calibration làm xe đỗ và xe chạy lệch tương tự; đồng bộ thường làm xe đỗ khớp hơn trong khi xe chạy lệch, và độ lệch tăng theo tốc độ. Với cam05, moving-minus-static median residual là 9.7 px trên frame 0–9; đây là bằng chứng sơ bộ theo ngưỡng mẫu, chưa phải kết luận calibration/đồng bộ của toàn nhóm.

## 3. Bằng chứng

- `ket-qua/audit_log.csv`: đủ 10 lượt cho `sequence_03`, reviewer P3. Sau nâng cấp CVAT 2.85.0, projection hiển thị và màu Instance giúp phân biệt track. Frame 11-12 cho thấy track 4 và 6 đổi vị trí, xác nhận hai cờ `implied_speed` là nhầm ID; track 2 lật yaw 180° trong frames 6-9 rồi lật lại; residual moving-static ở cam05 là 9.7 px trên frames 0-9. Các cờ đã xem đều đúng. Ngân sách: sequence_03 10/10; track 4, 2, 7 dùng 3/3; track 6 dùng 1/3.
- `ket-qua/track_health_01.csv` đến `track_health_04.csv`: bảng sức khỏe track được sinh từ gói dữ liệu thực hành.
- `ket-qua/flags_03.csv`: cả 7 cờ hiện có đã đánh dấu `checked=yes`, `correct=yes`. Bốn cờ gốc được kiểm tra trực tiếp; hai `accel_spike` đối chiếu bằng các lượt audit của sự kiện đổi ID frames 11–12; `sync_regression` đối chiếu với lượt cam05 đã mở và số liệu hồi quy toàn sequence. Không thêm lượt mới. Các cờ được sinh với ngưỡng mẫu; nếu P2 chốt ngưỡng khác, cần chạy lại checker và xác nhận lại các cờ thay đổi.
- `data/sequence_03`: dữ liệu thực hành đã giải nén từ `day27_practice.zip`.
- CVAT task 71 / job 72: 20 frame, nhãn Car, 10 track cuboid; máy chủ v2.85.0. Projection hiển thị trên camera; frame12/cam01 là lượt thứ 10, ghi cho track6 để giữ track4 trong giới hạn. Phân tích xác nhận nhầm ID track4/6, yaw_flip track2 và moving_only cam05.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Nhiều khả năng là lệch đồng bộ thời gian giữa camera và LiDAR; mã nguyên nhân `SNS` (cảm biến), có thể ghi nhận `PRC` nếu bằng chứng chỉ ra lỗi nằm ở quy trình đồng bộ/xử lý dữ liệu.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Sequence 05 là hold-out để đánh giá ngưỡng đã chọn trên dữ liệu chưa dùng để tinh chỉnh. Khóa ngưỡng trước giúp tránh điều chỉnh theo kết quả hold-out và giữ phép đánh giá độc lập.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Có thể nhầm ID/ghép hai xe khác nhau, hoặc track bị nhảy vị trí do nhãn hay timestamp sai. Dùng một lượt xem frame liền trước và liền sau của đúng track, đối chiếu tính liên tục của xe và cuboid; ghi lượt mở cùng `track_id`, lý do và phát hiện vào `audit_log.csv`.
