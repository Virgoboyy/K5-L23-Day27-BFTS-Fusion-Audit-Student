# Quyết định bàn giao · Day 27 (Nhóm BFTS)

> **Lưu ý kiểm chứng bằng mắt:** Các quyết định dưới đây đã được chứng minh bằng số liệu tự đo trên `data/sequence_01..04` (`flags_01..04.csv` qua 11 luật). Hiện `audit_log.csv` đang ở `0/30` lượt mở ảnh (tránh ghi giả); cần mở xác nhận mẫu trên CVAT local (`task 69` / `task 70` đã nạp sẵn) và chạy `sequence_05` sau `lock-d27` trước khi phát hành chính thức.

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| `sequence_01` | `cam03` từ frame `8–19` | **Rework** (`SNS`) | `calib_step = 1.10 deg`, `CUSUM hit = f8` (`max = 182.4 px`), xe đỗ lệch `17.0–19.5 px`, xe chạy `18.3–22.2 px`, quét yaw `-0.90°` giảm dư về `2.24 px` | Hiệu chuẩn lại ngoại tham số `cam03` (`-0.90°`) từ frame 8; mở 2 lượt CVAT (`T4`, `T7` f8 trên `cam03`) xác nhận trước/sau sửa |
| `sequence_01` | `track_id=3` (`cam01`, `cam05`), frame `10–19` | **Rework** (`LBL`) | `size_drift`: `l` nhảy `4.35 → 5.44 m` (`+25%`), `size_cv = 0.1111` (> `0.05`) | Khóa lại chiều dài `T3` về `4.35 m` cho `f10–19`; giữ nguyên các track khác của `cam01`/`cam05` (`2.0–2.4 px`) |
| `sequence_02` | Toàn bộ (`cam01`, `cam03`, `cam05`) | **Release** | `0/0` cờ qua cả 11 luật; `10/10` track `size_cv = 0.0000`, `max_yaw_jump = 0°`, độ lệch `1.6–3.1 px` | Mở nhanh 2 lượt đối chứng (`f5 T1 cam05`, `f5 T7 cam03`) xác nhận trực quan sạch trước khi bàn giao lô |
| `sequence_03` | `cam05`, frame `0–19` | **Rework** (`PRC`/`SNS`) | Xe đỗ khớp (`2.08 px`), xe chạy lệch (`9.59 px`), `moving-static = 9.7 px` (`f0–9`), OLS `a = 1.981 px/(m/s)` (`r = 0.494`), ước lượng trễ `Δt = 179.4 ms` (`95% CI [163.9, 188.7]`) | Căn chỉnh lại đồng bộ timestamp `cam05` (`~180 ms`), mở 3 lượt CVAT (`f2 T5`, `f2 T7`, `f3 T10` trên `cam05`) xác nhận lại |
| `sequence_03` | `track_id=2` (`f6–9`) và `track_id=4, 6` (`f11–12`) | **Rework** (`LBL`) | `T2`: `yaw_flip = 180.0°` tại `5→6` & `9→10`; `T4/T6`: `implied_speed = 84.5/84.4 m/s`, `accel_spike = 850/844 m/s²`, đổi chiều dài `4.416 ↔ 4.478 m` | Xoay lại yaw `180°` cho `T2` (`f6–9`) và tách/đổi đúng `track_id` `T4 ↔ T6` từ `f12–19` |
| `sequence_04` | `cam03` | **Release** | `0` cờ; `T5` và `T90` không chiếu vào `cam03`; độ lệch nền `1.8–2.9 px` | Đủ điều kiện bàn giao riêng góc nhìn `cam03` |
| `sequence_04` | `track_id=5` (`f0–19`) và `track_id=90` (`f4–11`) trên `cam01`, `cam05` | **Rework** (`LBL`/`MDL`) | `T5`: `l = 9.50 m` (ngoài `[3.0, 6.0] m`); `T90`: `0` điểm LiDAR (vs `336–735` ở 40 track thật) và `0/16` khung chiếu có 2D match | Xóa box ma `T90` (`f4–11`) và rà lại kích thước/lớp thật của `T5` (xe dài hoặc nhãn sai) trên CVAT |
| `sequence_05` | `cam01`, `cam03`, `cam05` | **Hold** (`chua_kiem`) | Chưa có gói hold-out `sequence_05` | Chờ phát `day27_holdout_seq05.zip` sau khi gắn tag `lock-d27`; chạy đúng 1 lần bằng `ket-qua/thresholds.yaml` đã khóa |

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`).
