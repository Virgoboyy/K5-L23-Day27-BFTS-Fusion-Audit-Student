# Quyết định bàn giao · Day 27 (Nhóm BFTS · Trưởng QC: P4 Trịnh Đức Mạnh)

> **Lưu ý kiểm chứng bằng mắt:** Mọi quyết định dưới đây đều được rà soát nhất quán giữa `track_health_01..04.csv`, `flags_01..04.csv` (`13` cờ), `flags_holdout.csv` (`6` cờ, chạy đúng 1 lần trên `sequence_05` bằng `ket-qua/thresholds.yaml` giữ nguyên sau tag `lock-d27`), `check_report.md` và `qc6.csv`. Hiện `audit_log.csv` đang ở `12/30` lượt mở ảnh: **P3 đã xác nhận `10/10` lượt cho `sequence_03` trên CVAT `2.85.0`** (`7/7` cờ trên `sequence_03` là `yes,yes`, đã cập nhật `flags_confirmed` trên 3 dòng `sequence_03` trong `qc6.csv`) và **P2 đã mở `2` lượt đối chứng cho `sequence_02` (`f0 T7`, `f6 T1` trên `cam01`)** xác nhận sạch `Release`; còn `18/30` lượt quỹ cho `sequence_01, 04, 05` (tuyệt đối không ghi giả trước khi xem thật).

## 1. Bảng quyết định theo đơn vị nhỏ nhất

| Sequence | Đơn vị nhỏ nhất (camera / track / đoạn frame) | Quyết định | Mã gốc | Con số làm bằng chứng | Điều kiện mở lại / bàn giao |
| --- | --- | --- | --- | --- | --- |
| `sequence_01` | `cam03`, frame `0–7` | **Release** | — | Độ lệch trung vị từng frame `1.15–3.05 px` (`< 9 px` tương đương `0.5°`), `CUSUM = 0` | Phát hành riêng đoạn `f0–7` trước bước nhảy |
| `sequence_01` | `cam03`, frame `8–19` | **Rework** | `SNS` | `calib_step = 1.10 deg`, `CUSUM hit = f8` (`max = 182.36 px`), trung vị `f8–19` đạt `17.90–20.27 px`, xe đỗ `15.84 px` vs xe chạy `13.28 px`, OLS `a = -0.127`; quét yaw `-0.90°` giảm dư từ `18.71 px` về `2.24 px` | Hiệu chuẩn lại ngoại tham số `cam03` (`-0.90°`) từ `f8–19`; mở lại khi độ lệch trung vị `<= 0.5°` (`~9 px`) và xác nhận `2` lượt CVAT (`f8 T4`, `f8 T7` trên `cam03`) |
| `sequence_01` | `cam01`, `cam05` — 9 track sạch (`T1–2, T4–10`), `f0–19` | **Release** | — | `cam01`: xe đỗ `2.41 px`, xe chạy `2.01 px` (`a = -0.005`); `cam05`: xe đỗ `2.44 px`, xe chạy `2.15 px` (`a = 0.003`); `9/10` track `size_cv = 0.0000` | Không cần sửa ngoại tham số hay 9 track này |
| `sequence_01` | `track_id=3` (`cam01`, `cam05`), frame `10–19` | **Rework** | `LBL` | `size_drift`: chiều dài `l` tăng `+25%` (`4.35 → 5.44 m`), `size_cv = 0.1111` (gấp `2.2×` ngưỡng `0.05`) | Khóa lại kích thước `T3` về `l = 4.35 m` cho `f10–19`; mở lại khi `size_cv <= 0.05` và xác nhận `1` lượt CVAT (`f14 T3`) |
| `sequence_02` | Toàn bộ (`cam01`, `cam03`, `cam05`, `10/10` track, `f0–19`) | **Release** | — | `0/0` cờ qua cả `11` luật; `10/10` track `size_cv = 0.0000`, `max_yaw_jump = 0.0°`, `l ∈ [4.21, 4.63] m`, độ lệch `1.60–3.06 px`, `CUSUM max <= 0.13 px` | P2 đã mở `2` lượt đối chứng trực quan (`f0 T7 cam01`, `f6 T1 cam01`) trong `audit_log.csv`, xác nhận sạch và đủ điều kiện bàn giao lô |
| `sequence_03` | `cam01`, `cam03` — 7 track sạch (`T1, T3, T5, T7–10`), `f0–19` | **Release** | — | `cam01`: đỗ `2.19 px`, chạy `1.71 px` (`a = -0.041`); `cam03`: đỗ `2.05 px`, chạy `2.23 px` (`a = 0.042`); `0` cờ calib/sync | Bàn giao phần camera `cam01`/`cam03` và `7/10` track sạch |
| `sequence_03` | `cam05`, frame `0–19` | **Rework** | `PRC` *(hoặc `SNS`)* | Xe đỗ khớp (`2.08 px`) vs xe chạy lệch (`9.59 px`), `moving_only` `f0–9`: `moving-static = 9.7 px`, OLS `a = 1.981 px/(m/s)` (`r = 0.494`), ước lượng trễ `Δt = 179.4 ms` (`95% CI [163.9, 188.7] ms`) | Căn chỉnh đồng bộ timestamp `cam05` (`~180 ms`); mở lại khi `moving-static <= 6.0 px`, hệ số dốc `a < 0.8 px/(m/s)` và xác nhận `3` lượt CVAT (`f2 T5`, `f2 T7`, `f3 T10` trên `cam05`) |
| `sequence_03` | `track_id=2` (`f6–9`) và cặp `track_id=4, 6` (`f11–12`) | **Rework** | `LBL` | `T2`: `yaw_flip = 180.0°` tại `5→6` và `9→10`; `T4`/`T6`: `implied_speed = 84.5 / 84.4 m/s` (> `50 m/s`), `accel_spike = 850 / 844 m/s²` (> `60 m/s²`), `size_cv = 0.0208 / 0.0210` do đổi ID giữa 2 xe dài `4.416 ↔ 4.478 m` | Xoay lại yaw `180°` cho `T2` (`f6–9`) và tách/đổi đúng `track_id` `T4 ↔ T6` từ `f12–19`; mở lại khi `max_yaw_jump_deg < 120°`, `implied_speed <= 50 m/s`, `accel <= 60 m/s²` |
| `sequence_04` | `cam03` (toàn bộ `f0–19`) | **Release** | — | `0` cờ; `T5` và `T90` không chiếu vào `cam03`; xe đỗ `1.79 px`, xe chạy `2.92 px`, trung vị từng frame `1.46–3.17 px`, OLS `a = 0.089` | Đủ điều kiện phát hành riêng góc nhìn `cam03` |
| `sequence_04` | `cam01`, `cam05` — 9 track sạch (`T1–4, T6–10`), `f0–19` | **Release** | — | `cam01`: đỗ `2.58 px`, chạy `2.09 px` (`a = -0.084`); `cam05`: đỗ `3.08 px`, chạy `2.31 px` (`a = -0.115`); `9/11` track `l ∈ [4.25, 4.79] m`, `size_cv = 0.0000`, `346–735` điểm LiDAR/frame, `median_residual_px ∈ [1.5, 4.4] px` | Không cần hiệu chỉnh lại camera hay sửa `9` track này |
| `sequence_04` | `track_id=90` (`cam01`, `cam05`), frame `4–11` | **Rework** | `MDL` *(hoặc `LBL`)* | Box ma (`ghost`): `no_support` với `0` điểm LiDAR trong `8` frame liên tiếp (so với `346–735` điểm trên `10` track thật của `seq04`); `unmatched_2d` với `0/16` khung chiếu khớp 2D trong cổng `120 px`; `median_residual_px` rỗng | Xóa hoàn toàn `track_id=90` (`f4–11`) và rà bước lọc hậu xử lý mô hình tiền gán nhãn (`min_points >= 10`); xác nhận bằng `2` lượt CVAT (`f4 cam01`, `f8 cam05`) |
| `sequence_04` | `track_id=5` (`cam01`, `cam05`), frame `0–19` | **Rework** | `LBL` | `size_plausible`: `l = 9.50 m` (vượt xa khoảng xe con `[3.0, 6.0] m`) trong khi `w = 1.77 m`, `h = 1.50 m` đúng chuẩn xe con (`357–386` điểm LiDAR); `median_residual_px = 8.5 px` (cao nhất `seq04`, gấp `2–5×` nền `1.5–4.4 px`) | Mở `1` lượt CVAT (`f0 T5 cam01`) xác nhận: nếu gộp 2 xe / kéo quá dài thì cắt lại cuboid về chuẩn xe con (`l ∈ [3.0, 6.0] m`, `res <= 5 px`); nếu là xe đặc thù thì gắn đúng lớp ngoài `car` |
| `sequence_05` | `cam01`, frame `0–11` | **Release** | — | Trung vị từng frame `1.55–2.90 px` (`static = 2.31 px`, `moving = 2.08 px`), trước bước nhảy `f12` | Phát hành riêng đoạn `f0–11` của `cam01` |
| `sequence_05` | `cam01`, frame `12–19` | **Rework** | `SNS` | `calib_step = 0.75 deg`, `calib_cusum hit = f12` (`CUSUM max = 72.8 px`), trung vị `f12–19` nhảy lên `12.37–14.55 px` (`static = 13.40 px` vs `moving = 12.41 px`, OLS `a = -0.197 ≈ 0`); quét yaw xe đỗ `-0.70°` giảm dư từ `13.40 px` về `2.04 px` | Hiệu chuẩn lại ngoại tham số `cam01` (`-0.70°`) từ `f12–19`; mở lại khi độ lệch trung vị `<= 0.5°` (`~9 px`) và xác nhận `2` lượt CVAT (`f12 T1`, `f12 T7` trên `cam01`) |
| `sequence_05` | `cam03`, `cam05` — 8 track sạch (`T1–2, T4–7, T9–10`), `f0–19` | **Release** | — | `cam03`: đỗ `2.29 px`, chạy `2.62 px` (`a = 0.037`); `cam05`: đỗ `2.18 px`, chạy `2.09 px` (`a = -0.040`); `0` cờ calib/sync; `8/10` track `size_cv = 0.0000`, `max_yaw_jump = 0.0°`, `332–408` điểm LiDAR | Không cần hiệu chỉnh `cam03`/`cam05` hay `8` track này |
| `sequence_05` | Cặp `track_id=3, 8` (`cam01`, `cam03`, `cam05`), từ `f14→15` (`f15–19`) | **Rework** | `LBL` | `implied_speed = 95 / 91 m/s` (> `50 m/s`), `accel_spike = 947 / 943 m/s²` (> `60 m/s²`); tại `f14→15` xe đỗ `T3` `(18.91, -6.07, l=4.402 m)` và xe chạy `T8` `(14.28, 1.79, l=4.312 m)` tráo hoàn toàn vị trí & kích thước (`size_cv = 0.0089 / 0.0090`) | Tách và đổi lại đúng `track_id` `T3 ↔ T8` từ `f15–19`; mở lại khi `implied_speed <= 50 m/s`, `accel <= 60 m/s²`, `size_cv = 0.0` và xác nhận `1` lượt CVAT (`f15 T3 cam03`) |

## 2. Đối chiếu nguyên nhân gốc (`LBL / MDL / SNS / PRC`) & rà soát nhất quán QC (`seq01..05`)

| # | Lỗi phát hiện | Nguồn cờ (`flags_0N.csv` / `flags_holdout.csv`) | Chỉ số đối chiếu | Mã nguyên nhân gốc (theo Rubric) | Nhất quán `qc6.csv` ↔ `decision.md` |
| --: | --- | --- | --- | --- | --- |
| 1 | Lệch góc xoay `cam03` từ `f8` (`seq01`) | `calib_step`, `calib_cusum` | `1.10 deg`, `CUSUM f8 = 182.36 px`, đỗ `15.84` vs chạy `13.28 px`, yaw `-0.90°` | **`SNS`** (cảm biến / ngoại tham số) | Khớp (`calib_step_frame=8`, `sync=khong`, `SNS`) |
| 2 | Kích thước trôi `T3` `f10–19` (`seq01`) | `size_drift` | `l: 4.35 → 5.44 m` (`+25%`), `size_cv = 0.1111` | **`LBL`** (người gán nhãn) | Khớp (`cam01`, `cam05`, `LBL`, chỉ sửa `T3`) |
| 3 | Lệch đồng bộ `cam05` `f0–19` (`seq03`) | `moving_only`, `sync_regression` | `moving-static = 9.7 px` (`f0–9`), đỗ `2.08` vs chạy `9.59 px`, `a = 1.981`, `Δt ≈ 179.4 ms` | **`PRC`** (chấp nhận cả **`SNS`**) | Khớp (`sync=co`, `PRC`, chỉ `cam05`) |
| 4 | Lật hướng `T2` `f6–9` (`seq03`) | `yaw_flip` | `max_yaw_jump_deg = 180.0°` tại `5→6` và `9→10` | **`LBL`** (người gán nhãn) | Khớp (`cam01/03/05`, chỉ sửa `T2`) |
| 5 | Đổi ID `T4 ↔ T6` `f11–12` (`seq03`) | `implied_speed`, `accel_spike` | `84.5 / 84.4 m/s`, `850 / 844 m/s²`, `size_cv = 0.0208 / 0.0210` | **`LBL`** (người gán nhãn) | Khớp (`cam01/03/05`, chỉ tách `T4↔T6`) |
| 6 | Kích thước bất thường `T5` `f0–19` (`seq04`) | `size_plausible` | `l = 9.50 m` (`w=1.77, h=1.50`), `median_residual_px = 8.5 px` | **`LBL`** (người gán nhãn) | Khớp (`cam01`, `cam05`, không ảnh hưởng `cam03`) |
| 7 | Box ma `T90` `f4–11` (`seq04`) | `no_support`, `unmatched_2d` | `0` điểm LiDAR (`8` frame), `0/16` khớp 2D, `median_residual_px` rỗng | **`LBL`** hoặc **`MDL`** (mô hình tiền gán nhãn) | Khớp (`cam01`, `cam05`, không ảnh hưởng `cam03`) |
| 8 | Lệch góc xoay `cam01` từ `f12` (`seq05` hold-out) | `calib_step`, `calib_cusum` | `0.75 deg`, `CUSUM f12 = 72.8 px`, `f12–19` đỗ `13.40` vs chạy `12.41 px`, yaw `-0.70° → 2.04 px` | **`SNS`** (cảm biến / ngoại tham số) | Khớp (`calib_step_frame=12`, `sync=khong`, `SNS`) |
| 9 | Đổi ID `T3 ↔ T8` `f14–15` (`seq05` hold-out) | `implied_speed`, `accel_spike` | `95 / 91 m/s`, `947 / 943 m/s²`, `l` tráo `4.402 ↔ 4.312 m` | **`LBL`** (người gán nhãn) | Khớp (`cam01/03/05`, chỉ tách `T3↔T8`) |

## 3. Thực trạng và kế hoạch xác nhận mắt trên CVAT (`12/30` đã dùng, `9/30` lượt dự kiến còn lại)

Giữ nguyên tắc `<= 3` lượt/track, `<= 10` lượt/sequence, tổng `<= 30` lượt. Mọi lượt mở thực tế gửi `P3` (Nguyễn Thế Phách) ghi duy nhất vào `ket-qua/audit_log.csv`:

- **`sequence_02` (`P2`, ĐÃ XONG `2` lượt trong `audit_log.csv`)**: P2 đã mở xác nhận `(f0, T7, cam01)` (xác nhận `T7–T9` gần nhau không lỗi nhãn, calib/sync/yaw sạch) và `(f6, T1, cam01)` (xe đỗ lún nhẹ `9 cm` dưới ngưỡng `30 cm`, xác nhận `Release`).
- **`sequence_03` (`P3`, ĐÃ XONG `10/10` lượt trong `audit_log.csv`)**: P3 đã mở xác nhận trên CVAT `2.85.0` (`T4` 3/3 lượt, `T2` 3/3 lượt, `T7` 3/3 lượt, `T6` 1/3 lượt), xác nhận toàn bộ `7/7` cờ (`moving_only`, `yaw_flip`, `implied_speed`, `accel_spike`, `sync_regression`), `0` cờ sai.
- **`sequence_01` (`P1`, dự kiến `3` lượt — chờ mở)**: `(f8, T4, cam03)` + `(f8, T7, cam03)` (xác nhận `calib_step` trên xe đỗ & xe chạy), `(f14, T3, cam01)` (`size_drift`).
- **`sequence_04` (`P4` — Trịnh Đức Mạnh, 3 lượt)**:
  1. `(f0, T5, cam01)` — kiểm tra `size_plausible` (`l=9.50 m, res=8.5 px`).
  2. `(f4, T90, cam01)` — kiểm tra `no_support` + `unmatched_2d` (box ma không có xe & 0 điểm LiDAR).
  3. `(f8, T90, cam05)` — xác nhận chéo trên góc nhìn `cam05` giữa khoảng `f4–11`.
- **`sequence_05` (`P5` / `P1`, 3 lượt sau `lock-d27`)**:
  1. `(f12, T1, cam01)` — xác nhận `calib_step` trên xe đỗ (`f12–19`).
  2. `(f12, T7, cam01)` — xác nhận `calib_step` trên xe chạy (`cam01` lệch đồng đều cả xe đỗ & chạy → `SNS`).
  3. `(f15, T3, cam03)` — xác nhận `ID swap` `T3 ↔ T8` ngay sau bước nhảy `f14→15` (`LBL`).

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`).
Hold: ghi rõ cần kiểm gì thêm.
