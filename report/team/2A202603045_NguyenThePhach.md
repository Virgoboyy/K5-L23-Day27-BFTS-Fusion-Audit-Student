# Báo cáo cá nhân — Nguyễn Thế Phách (2A202603045)

## 1. Thông tin thành viên

- Họ tên: Nguyễn Thế Phách
- MSSV: 2A202603045
- Email: thephach5@gmail.com
- Vai trò: P3 — Trưởng nhật ký; phụ trách `sequence_03`.

## 2. Phần việc và kết quả

- Ghi nhật ký CVAT cho `sequence_03`; hoàn tất 10/10 lượt. Số lượt theo track: T4, T2, T7 mỗi track 3; T6 1. Không vượt giới hạn 3 lượt/track.
- Đã kiểm tra 7/7 cờ của chuỗi; cả 7 đều được đánh dấu `checked=yes`, `correct=yes` trong `flags_03.csv`.
- Các phát hiện chính: T2 bị lật yaw; T4/T6 đổi mã; cam05 có dấu hiệu lệch đồng bộ ở xe chạy.

## 3. Bằng chứng

- `ket-qua/audit_log.csv`: ghi lại các lượt kiểm tra T4/T6 ở khung 11–12, T2 ở khung 6–9 và T7 trên các camera. Cam01/cam03 được dùng để nhận diện, đối chiếu; số đo `moving_only` lấy từ cam05.
- `ket-qua/flags_03.csv` và `ket-qua/thresholds.yaml`: yaw đổi 180° (ngưỡng 120°); tốc độ suy ra 84 m/s (giới hạn 50 m/s); gia tốc 844–850 m/s² (giới hạn 60 m/s²). Ở cam05, `moving_only` là 9,7 px so với ngưỡng 6 px; `sync_regression` có độ dốc 1,98 px/(m/s), r=0,49. Số 9,7 px là trung vị của chênh lệch theo từng khung 0–9, không phải hiệu giữa trung vị riêng của xe chạy 9,6 px và xe đỗ 2,1 px.
- CVAT task 71 / job 72: 20 khung, nhãn Car, 10 track cuboid; CVAT 2.85.0.
- Tại thời điểm cập nhật, `ket-qua/check_report.md` ghi nhận 21/30 lượt trên 5/5 sequence và 19/19 cờ đã xem là đúng.

## 4. Exit ticket

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi có thể nằm ở đâu, mã nguyên nhân nào?**
   Có thể là lệch đồng bộ thời gian camera–LiDAR (`SNS`); dùng `PRC` nếu bằng chứng chỉ ra lỗi ở quy trình đồng bộ hoặc xử lý dữ liệu.
2. **Vì sao cần khóa ngưỡng trước khi chạy sequence 05?**
   Đây là tập hold-out; khóa ngưỡng trước giúp đánh giá trên dữ liệu chưa dùng để tinh chỉnh.
3. **Cờ `implied_speed` báo 80 m/s ở xe con: nêu hai nguyên nhân và cách kiểm tra.**
   Có thể nhầm ID giữa hai xe hoặc track nhảy do nhãn/timestamp. Kiểm tra một khung liền trước hoặc sau, đối chiếu tính liên tục của xe và hộp 3D, rồi ghi kết quả vào `audit_log.csv`.
