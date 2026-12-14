# Báo cáo nhóm · Day 27 (Nhóm BFTS · Lớp L2A)

## 1. Thông tin nhóm

- Tên nhóm: **BFTS**
- Nhánh thực hiện: **B** (đã mở rộng thêm các chỉ số mức **C**: CUSUM, hồi quy OLS, ước lượng góc yaw và độ trễ `Δt`)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)
- Repo nhóm: [K5-L23-Day27-BFTS-Fusion-Audit-Student](https://github.com/Virgoboyy/K5-L23-Day27-BFTS-Fusion-Audit-Student)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- **Bảng sức khỏe track**: `41` track trên `sequence_01..04` trong `ket-qua/track_health_01..04.csv` (`25` track đỗ `<= 0.75 m/s`, `16` track chạy `6.77–13.36 m/s`).
- **Bảng ngưỡng**: [ket-qua/thresholds.yaml](../../ket-qua/thresholds.yaml) giữ nguyên `calib_deg: 0.5`, đầy đủ `# lý do:` từ phân bố thực tế cho cả `6` ngưỡng bắt buộc và ngưỡng của `5` luật mở rộng (`11` luật tổng cộng). *(Chờ gắn tag `lock-d27` sau khi nhóm chốt xác nhận mắt trên CVAT.)*
- **Bảng đúng/sai & tách calibration vs đồng bộ**: xem [ket-qua/check_report.md](../../ket-qua/check_report.md).
  - Tổng cờ phát hiện trên `sequence_01..04`: **13 cờ** (`sequence_01`: 3, `sequence_02`: **0 cờ sai**, `sequence_03`: 7, `sequence_04`: 3).
  - Calibration (`seq01 cam03 f8–19`): xe đỗ lệch `15.84 px` (`f8–19: 17.0–19.5 px`), xe chạy lệch `13.28 px` (`f8–19: 18.3–22.2 px`), OLS `a = -0.127`, `CUSUM hit = f8` (`max = 182.4 px`), quét yaw xe đỗ `-0.90°` đưa dư về `2.24 px`.
  - Đồng bộ (`seq03 cam05 f0–19`): xe đỗ khớp `2.08 px`, xe chạy lệch `9.59 px` (`f0–9: 8.8–15.5 px`), OLS `a = 1.981 px/(m/s)` (`r = 0.494`), ước lượng độ trễ `Δt = 179.4 ms` (`95% CI [163.9, 188.7] ms`).
- **Quỹ lượt mở ảnh đã dùng**: `0 / 30` lượt trong [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv) (chờ thành viên phụ trách từng sequence xác nhận trực quan trên CVAT local; đã lập sẵn kế hoạch tối ưu `15/30` lượt và dựng task 3D ID `69` + task 2D nghi ngờ ID `70` trên `http://localhost:8080`).

## 3. Kết quả sequence kiểm tra (sequence 05)

- **Trạng thái hiện tại:** Chưa chạy `ket-qua/flags_holdout.csv` vì chưa phát gói `day27_holdout_seq05.zip` và nhóm chưa gắn tag `lock-d27` tại mốc phút 80. Quy trình đã sẵn sàng để P1 chạy đúng **1 lần** ngay khi có tag `lock-d27` và dữ liệu `sequence_05`.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong [ket-qua/qc6.csv](../../ket-qua/qc6.csv) và [ket-qua/decision.md](../../ket-qua/decision.md)):

- **Release (4 đơn vị)**: `sequence_02` (`cam01`, `cam03`, `cam05`: `0` cờ, `1.6–3.1 px`) và `sequence_04 cam03` (`0` cờ, `1.8–2.9 px`, không chứa `T5`/`T90`).
- **Rework (8 đơn vị)**:
  - `sequence_01 cam03` từ `f8–19` (`SNS`: hiệu chuẩn yaw `-0.90°`); `sequence_01 cam01/cam05` chỉ riêng `T3` `f10–19` (`LBL`: `size_drift` `+25%`).
  - `sequence_03 cam05` (`PRC`/`SNS`: đồng bộ timestamp `~179.4 ms`); `sequence_03 cam01/cam03/cam05` sửa nhãn `T2` (`yaw_flip` `f6–9`) và tách `T4 ↔ T6` (`f11–12`, `84 m/s`, `850 m/s²`, `LBL`).
  - `sequence_04 cam01/cam05`: xóa box ma `T90` (`f4–11`, `0` điểm LiDAR, `0` 2D match, `LBL`/`MDL`) và rà lại `T5` (`l = 9.50 m`, `LBL`).
- **Hold (3 đơn vị)**: `sequence_05` (`cam01`, `cam03`, `cam05` — `sync_signature=chua_kiem`, chờ chạy 1 lần sau `lock-d27`).

## 5. Tổng hợp đóng góp và phần nâng cao

- Đóng góp cá nhân và 3 câu Exit ticket của từng thành viên nằm trong `report/team/<MSSV>_<HoTen>.md` (hiện đã hoàn thiện [2A202603069_LaThaiHoa.md](2A202603069_LaThaiHoa.md); chờ 4 báo cáo cá nhân của P2–P5).
- **Phần cộng điểm Xưởng tính năng CVAT (+10)**: Đã xây dựng công cụ **Fusion Doctor 4-trong-1** tại [ket-qua/tinh-nang/fusion_doctor.py](../../ket-qua/tinh-nang/fusion_doctor.py) và hồ sơ [ket-qua/cvat_features.md](../../ket-qua/cvat_features.md) (giảm frame duyệt `80 → 16`, Phép thử ngược bắt `3/3` lỗi `>= 0.5°`, tích hợp `cvat_sdk` tạo task 2D `D27-BFTS-seq01-suspect-2D` ID `70` kèm `5` CVAT Issues).
