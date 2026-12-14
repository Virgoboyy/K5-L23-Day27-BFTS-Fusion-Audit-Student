# Báo cáo nhóm · Day 27 (Nhóm BFTS · Lớp L2A)

## 1. Thông tin nhóm

- Tên nhóm: **BFTS**
- Nhánh thực hiện: **B** (đã mở rộng thêm các chỉ số mức **C**: CUSUM, hồi quy OLS, ước lượng góc yaw và độ trễ `Δt`)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)
- Repo nhóm: [K5-L23-Day27-BFTS-Fusion-Audit-Student](https://github.com/Virgoboyy/K5-L23-Day27-BFTS-Fusion-Audit-Student)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- **Bảng sức khỏe track**: `41` track trên `sequence_01..04` trong `ket-qua/track_health_01..04.csv` (`25` track đỗ `<= 0.75 m/s`, `16` track chạy `6.77–13.36 m/s`).
- **Bảng ngưỡng**: [ket-qua/thresholds.yaml](../../ket-qua/thresholds.yaml) giữ nguyên `calib_deg: 0.5`, đầy đủ `# lý do:` từ phân bố thực tế cho cả `6` ngưỡng bắt buộc và ngưỡng của `5` luật mở rộng (`11` luật tổng cộng). *(Ngưỡng giữ nguyên tuyệt đối, không chỉnh sửa khi chạy `sequence_05`.)*
- **Bảng đúng/sai & tách calibration vs đồng bộ**: xem [ket-qua/check_report.md](../../ket-qua/check_report.md).
  - Tổng cờ phát hiện trên `sequence_01..04`: **13 cờ** (`sequence_01`: 3, `sequence_02`: **0 cờ sai**, `sequence_03`: 7, `sequence_04`: 3).
  - Calibration (`seq01 cam03 f8–19`): xe đỗ lệch `15.84 px` (`f8–19: 17.0–19.5 px`), xe chạy lệch `13.28 px` (`f8–19: 18.3–22.2 px`), OLS `a = -0.127`, `CUSUM hit = f8` (`max = 182.4 px`), quét yaw xe đỗ `-0.90°` đưa dư về `2.24 px`.
  - Đồng bộ (`seq03 cam05 f0–19`): xe đỗ khớp `2.08 px`, xe chạy lệch `9.59 px` (`f0–9: 8.8–15.5 px`), OLS `a = 1.981 px/(m/s)` (`r = 0.494`), ước lượng độ trễ `Δt = 179.4 ms` (`95% CI [163.9, 188.7] ms`).
- **Quỹ lượt mở ảnh đã dùng**: `18 / 30` lượt trong [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv) (**P1 đã xác nhận `3` lượt cho `sequence_01` trên CVAT `2.84.0` Task `69`** đạt `3/3` cờ đúng; **P2 đã mở `2` lượt đối chứng `sequence_02` trên `cam01`** xác nhận sạch `Release`; **P3 đã xác nhận `10/10` lượt cho `sequence_03` trên CVAT `2.85.0`** đạt `7/7` cờ đúng; **P5 đã xác nhận `3` lượt cho `sequence_05` trên CVAT `2.85.0` Task `42`** đạt `6/6` cờ hold-out đúng; tổng precision toàn bộ phần đã kiểm đạt **`16/16 = 100%`**, `0` cờ sai; còn `12` lượt quỹ cho `sequence_04`, tuyệt đối không điền giả).

## 3. Kết quả sequence kiểm tra (sequence 05)

Sau khi khóa ngưỡng tại tag `lock-d27`, chạy đúng **1 lần** trên `data/sequence_05` bằng [ket-qua/thresholds.yaml](../../ket-qua/thresholds.yaml) không chỉnh sửa, xuất [ket-qua/flags_holdout.csv](../../ket-qua/flags_holdout.csv) (qua `python -m labkit --checkpoint holdout`) với **6 cờ, 0 cờ sai**:

- **Lỗi Calibration (`SNS`) — `cam01`, frame `12–19`**:
  - Bị bắt đồng thời bởi `calib_step` (`0.75 deg`) và `calib_cusum` (`CUSUM hit = f12`, `max = 72.8 px`).
  - Đối chiếu số liệu: `f0–11` sạch (`1.55–2.90 px`, đỗ `2.31` vs chạy `2.08 px`); từ `f12–19` nhảy bậc thang lên `12.37–14.55 px` đồng đều trên cả xe đỗ (`13.40 px`) và xe chạy (`12.41 px`, OLS `a = -0.197 ≈ 0`); quét yaw `-0.70°` giảm độ lệch về `2.04 px`.
- **Lỗi Đổi ID (`ID swap`, `LBL`) — cặp `track_id=3` và `track_id=8`, tại `f14→15`**:
  - Bị bắt đồng thời bởi `implied_speed` (`T3`: `95 m/s`, `T8`: `91 m/s`) và `accel_spike` (`T3`: `947 m/s²`, `T8`: `943 m/s²`).
  - Tại `f14→15`, xe đỗ `T3` (`l = 4.402 m`) và xe chạy `T8` (`l = 4.312 m`) tráo hoàn toàn tọa độ và chiều dài (`size_cv = 0.0089 / 0.0090`).
- **Phần sạch của `sequence_05`**: `cam03` (`2.29–2.62 px`, `a = 0.037`) và `cam05` (`2.09–2.18 px`, `a = -0.040`) sạch cảm biến (`0` cờ calib/sync); `8/10` track còn lại sạch hoàn toàn (`size_cv = 0.0`, `max_yaw_jump = 0.0°`, `332–408` điểm LiDAR/frame).

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong [ket-qua/qc6.csv](../../ket-qua/qc6.csv) và [ket-qua/decision.md](../../ket-qua/decision.md)):

- **Release (4/15 dòng QC6 + các đoạn/track sạch tách riêng)**: `sequence_02` (`cam01`, `cam03`, `cam05`: `0` cờ, `1.60–3.06 px`) và `sequence_04 cam03` (`0` cờ, `1.46–3.17 px`, không chứa `T5`/`T90`); ngoài ra giữ Release riêng đoạn `seq01 cam03 f0–7`, `seq05 cam01 f0–11` và các tập track sạch trên từng camera.
- **Rework cảm biến / đồng bộ (3/15 dòng QC6)**:
  - `sequence_01 cam03` từ `f8–19` (`SNS`: hiệu chuẩn yaw `-0.90°`).
  - `sequence_03 cam05` `f0–19` (`PRC`/`SNS`: đồng bộ timestamp `~179.4 ms`) + sửa nhãn `T2`, `T4↔T6`.
  - `sequence_05 cam01` từ `f12–19` (`SNS`: hiệu chuẩn yaw `-0.70°`) + tách `T3↔T8` (`f14–15`).
- **Rework chỉ riêng track lỗi nhãn / box ma (8/15 dòng QC6)**:
  - `sequence_01 cam01/cam05`: chỉ sửa `T3` `f10–19` (`size_drift` `+25%`, `LBL`).
  - `sequence_03 cam01/cam03`: chỉ sửa `T2` (`yaw_flip` `f6–9`) và tách `T4 ↔ T6` (`f11–12`, `LBL`).
  - `sequence_04 cam01/cam05`: chỉ xóa box ma `T90` (`f4–11`, `0` điểm LiDAR, `0/16` 2D match, `LBL`/`MDL`) và rà lại `T5` (`l = 9.50 m`, `res = 8.5 px`, `LBL`).
  - `sequence_05 cam03/cam05`: chỉ tách `T3 ↔ T8` từ `f15–19` (`95/91 m/s`, `947/943 m/s²`, `LBL`).

## 5. Tổng hợp đóng góp và phần nâng cao

- Đóng góp cá nhân và 3 câu Exit ticket của từng thành viên nằm trong `report/team/<MSSV>_<HoTen>.md` (đã hoàn thiện đủ **`5/5`** báo cáo: [2A202603069_LaThaiHoa.md](2A202603069_LaThaiHoa.md), [2A202603180_PhanLeHoangPhuc.md](2A202603180_PhanLeHoangPhuc.md), [2A202603045_NguyenThePhach.md](2A202603045_NguyenThePhach.md), [2A202603167_TrinhDucManh.md](2A202603167_TrinhDucManh.md), [2A202603133_NguyenHuyVuong.md](2A202603133_NguyenHuyVuong.md)).
- **Phần cộng điểm Xưởng tính năng CVAT (+10)**: Đã xây dựng công cụ **Fusion Doctor 4-trong-1** tại [ket-qua/tinh-nang/fusion_doctor.py](../../ket-qua/tinh-nang/fusion_doctor.py) và hồ sơ [ket-qua/cvat_features.md](../../ket-qua/cvat_features.md) (giảm frame duyệt `80 → 16`, Phép thử ngược bắt `3/3` lỗi `>= 0.5°`, tích hợp `cvat_sdk` tạo task 2D `D27-BFTS-seq01-suspect-2D` ID `70` kèm `5` CVAT Issues).
