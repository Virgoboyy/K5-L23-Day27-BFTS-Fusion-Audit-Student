# Bảng đúng/sai của bộ kiểm tra · Day 27 (Nhóm BFTS · Mở rộng mức B/C)

> **Trạng thái xác nhận mắt trên CVAT:** `18 / 30` lượt đã ghi trong [audit_log.csv](audit_log.csv) — **P1 đã xác nhận `3` lượt cho `sequence_01` trên CVAT `2.84.0` Task `69`** (`3/3` cờ đều đúng); **P2 ghi `2` lượt xác nhận `sequence_02` sạch**; **P3 đã xác nhận `10/10` lượt cho `sequence_03` trên CVAT `2.85.0`** (`7/7` cờ đều đúng); **P5 đã xác nhận `3` lượt cho `sequence_05` (hold-out, Task `42`, `6/6` cờ đúng)**. Còn `12` lượt quỹ cho `sequence_04`; không điền giả cờ cho sequence chưa xem.

## 1. Bảng kết quả 11 luật (6 luật gốc + 5 luật mở rộng Nhánh B/C)

| Luật              | Nhóm        | Sequence      | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem)   | Ghi chú                                                                                          |
| ----------------- | ----------- | ------------- | -----: | -----: | ---: | --: | ------------------------- | ------------------------------------------------------------------------------------------------ |
| `calib_step`      | Gốc         | `sequence_01` |      1 |      1 |    1 |   0 | `1/1 (100%)`              | `cam03` f8–19 (`1.10 deg`, trung vị f8–19: `17.0–22.2 px`, P1 xác nhận CVAT Task 69)             |
| `moving_only`     | Gốc         | `sequence_03` |      1 |      1 |    1 |   0 | `1/1 (100%)`              | `cam05` f0–9 (`moving-static 9.7 px`, P3 xác nhận CVAT `10/10`)                                  |
| `size_plausible`  | Gốc         | `sequence_04` |      1 |      0 |    0 |   0 | `0/0` (chờ xác nhận CVAT) | `track_id=5` f0–19 (`l=9.50 m` ngoài khoảng `[3.0, 6.0]`)                                        |
| `size_drift`      | Gốc         | `sequence_01` |      1 |      1 |    1 |   0 | `1/1 (100%)`              | `track_id=3` f10–19 (`l`: `4.35 → 5.44 m`, `+25%`, `size_cv=0.1111`, P1 xác nhận CVAT Task 69)   |
| `yaw_flip`        | Gốc         | `sequence_03` |      1 |      1 |    1 |   0 | `1/1 (100%)`              | `track_id=2` f6–9 (lật `180.0°` tại `5→6` và `9→10`, P3 xác nhận CVAT)                           |
| `implied_speed`   | Gốc         | `sequence_03` |      2 |      2 |    2 |   0 | `2/2 (100%)`              | `track_id=4` và `track_id=6` f11–12 (`84 m/s`, đổi ID, P3 xác nhận CVAT)                         |
| `no_support`      | Gốc         | `sequence_04` |      1 |      0 |    0 |   0 | `0/0` (chờ xác nhận CVAT) | `track_id=90` f4–11 (`0` điểm LiDAR vs `336–735` ở 40 track thật)                                |
| `unmatched_2d`    | Mở rộng B   | `sequence_04` |      1 |      0 |    0 |   0 | `0/0` (chờ xác nhận CVAT) | `track_id=90` f4–11 (`16/16` khung chiếu không có box 2D trong 120 px)                           |
| `accel_spike`     | Mở rộng B   | `sequence_03` |      2 |      2 |    2 |   0 | `2/2 (100%)`              | `track_id=4` (`850 m/s²`) và `track_id=6` (`844 m/s²`) tại f11–12 (cặp đổi ID T4/T6 đã xác nhận) |
| `floating_box`    | Mở rộng B/C | `01..04`      |      0 |      0 |    0 |   0 | `0/0` (chưa có cờ)        | Kiểm `z - h/2` quanh `-1.8 m`; 41/41 track đều `[-1.90, -1.71] m`                                |
| `calib_cusum`     | Mở rộng C   | `sequence_01` |      1 |      1 |    1 |   0 | `1/1 (100%)`              | `cam03` f8–19 (`CUSUM max=182.4 px`, `k=1.5`, `h=8.0`), điểm đổi `f8` (P1 xác nhận CVAT Task 69)  |
| `sync_regression` | Mở rộng C   | `sequence_03` |      1 |      1 |    1 |   0 | `1/1 (100%)`              | `cam05` f0–19 (`a=1.98 px/(m/s)`, `r=0.49`, chữ ký đồng bộ đã xác nhận CVAT)                     |

Tổng cộng trên `sequence_01..04`: **13 cờ** (`sequence_01`: 3, `sequence_02`: 0, `sequence_03`: 7, `sequence_04`: 3). Đã xác nhận mắt trên CVAT: **10/10 cờ** ở `sequence_01` (`3/3`) và `sequence_03` (`7/7`) (`Precision = 10/10 = 100.0%`, `0` cờ sai; tính cả hold-out `sequence_05` là **`16/16 = 100.0%`**); chỉ còn `sequence_04` (3 cờ) chờ lượt mở CVAT.

## 2. Sequence sạch (`sequence_02`) và các ngưỡng/luật đã điều chỉnh

- **`sequence_02` là sequence sạch hoàn toàn**: cả 10/10 track đều có `size_cv = 0.0000`, `max_yaw_jump_deg = 0.0°`, chiều dài `l ∈ [4.21, 4.63] m`, số điểm LiDAR `∈ [336, 618]`, và toàn bộ 11 luật cho đúng **0 cờ sai** (`flags_02.csv` = 0 dòng).
- **Điều chỉnh khi kiểm thử trên `sequence_02` sạch**:
  1. **Loại bỏ ý tưởng luật `box_overlap` ngây thơ**: trên `sequence_02`, hai track `T7` và `T9` đi gần nhau có `BEV IoU` lên tới `0.520` ở frame 0 (`0.447` ở f1, `0.419` ở f2); dùng `box_overlap` sẽ sinh cờ sai trên sequence sạch.
  2. **Đặt `max_accel_ms2: 60.0`**: do nhiễu vị trí ~0.1–0.2 m giữa các frame, xe bình thường trên `sequence_02` có gia tốc cục bộ tối đa `25.8 m/s²` (`T3` f10→11→12), nên giữ ngưỡng `60.0 m/s²` để đạt 0 cờ sai trên `seq02` mà vẫn bắt sạch cặp đổi ID `T4`/`T6` ở `seq03` (`844–850 m/s²`).
  3. **Hiệu chỉnh CUSUM (`cusum_mu0: 2.5`, `cusum_k: 1.5`, `cusum_h: 8.0`)**: lấy từ phân bố nền 3 camera trên `sequence_02` (`1.6–3.1 px`); giá trị tích lũy CUSUM trên `sequence_02` luôn `< 2.0 px` (`0` báo động giả).

## 3. Tách Calibration và Đồng bộ bằng xe đỗ / xe chạy, CUSUM và Hồi quy OLS

| Sequence      | Camera  |             Xe đỗ median (px) |           Xe chạy median (px) | OLS `px = a·v + b`   | Hệ số `r` | CUSUM hit           | Kết luận định lượng                                                                                           |
| ------------- | ------- | ----------------------------: | ----------------------------: | -------------------- | --------: | ------------------- | ------------------------------------------------------------------------------------------------------------- |
| `sequence_01` | `cam01` |                           2.4 |                           2.0 | `-0.005·v + 2.82`    |    -0.012 | Không               | Sạch                                                                                                          |
| `sequence_01` | `cam03` | **15.8** _(f8–19: 17.0–19.5)_ | **13.3** _(f8–19: 18.3–22.2)_ | `-0.127·v + 13.21`   |    -0.073 | **f8** (`182.4 px`) | **Lệch Calibration (`SNS`)** từ f8 (`0.90°`; quét yaw `-0.90°` giảm dư về `2.2 px`)                           |
| `sequence_01` | `cam05` |                           2.4 |                           2.2 | `0.003·v + 2.71`     |     0.010 | Không               | Sạch                                                                                                          |
| `sequence_02` | `cam01` |                           1.7 |                           2.3 | `0.061·v + 2.10`     |     0.180 | Không               | Sạch                                                                                                          |
| `sequence_02` | `cam03` |                           1.6 |                           3.1 | `0.111·v + 2.06`     |     0.251 | Không               | Sạch                                                                                                          |
| `sequence_02` | `cam05` |                           2.1 |                           2.5 | `0.032·v + 2.50`     |     0.099 | Không               | Sạch                                                                                                          |
| `sequence_03` | `cam01` |                           2.2 |                           1.7 | `-0.041·v + 2.81`    |    -0.092 | Không               | Sạch                                                                                                          |
| `sequence_03` | `cam03` |                           2.1 |                           2.2 | `0.042·v + 2.16`     |     0.138 | Không               | Sạch                                                                                                          |
| `sequence_03` | `cam05` |                       **2.1** |    **9.6** _(f0–9: 8.8–15.5)_ | **`1.981·v + 1.28`** | **0.494** | Không               | **Lệch Đồng bộ (`SNS`/`PRC`)**: xe đỗ khớp, xe chạy lệch tỉ lệ tốc độ (`Δt ≈ 179.4 ms`, IQR `136.7–207.1 ms`) |
| `sequence_04` | `cam01` |                           2.6 |                           2.1 | `-0.084·v + 4.10`    |    -0.132 | Không               | Sạch camera (chứa lỗi nhãn T5, T90)                                                                           |
| `sequence_04` | `cam03` |                           1.8 |                           2.9 | `0.089·v + 2.34`     |     0.192 | Không               | Sạch                                                                                                          |
| `sequence_04` | `cam05` |                           3.1 |                           2.3 | `-0.115·v + 4.03`    |    -0.267 | Không               | Sạch camera (chứa lỗi nhãn T5, T90)                                                                           |

- **Phân biệt bằng số liệu cụ thể**:
  - **Calibration (`sequence_01`, `cam03`, frame 8–19)**: xe đỗ (`T4` lệch `19.0–19.8 px`, `T6` lệch `18.3–19.2 px`) và xe chạy (`T7` lệch `20.5–23.6 px`, `T10` lệch `23.0–24.7 px`) cùng lệch như nhau (`a = -0.127 ≈ 0`, bậc thang đột ngột tại `f8`).
  - **Đồng bộ (`sequence_03`, `cam05`, frame 0–19)**: xe đỗ khớp (`T5` `0.4–2.1 px`, `T6` `1.5–1.7 px`), chỉ xe chạy lệch (`T7` `13.6–14.7 px`, `T8` `15.6–16.3 px`, `T10` ở gần camera lệch `79.8–92.3 px`), độ dốc OLS `a = 1.981 px/(m/s)`.

## 4. Ước lượng Recall & Kiểm chứng AI

- **Recall (mở rộng C):**
  - **Trên dữ liệu đã xác nhận mắt CVAT (`sequence_01`: P1 kiểm `3` lượt, `sequence_03`: P3 kiểm `10/10` lượt):** bắt đủ **`5/5` nhóm lỗi xác nhận** trên tập thực hành (`seq01`: `cam03` calibration, `T3` `size_drift`; `seq03`: `cam05` đồng bộ, `T2` `yaw_flip`, `T4↔T6` ID swap) tương ứng **`10/10` cờ (`Recall = 100.0%`, `Precision = 10/10 = 100.0%`)**, không bỏ sót track/khung nào trong [audit_log.csv](audit_log.csv); trên hold-out `sequence_05` (P5 kiểm `3` lượt Task `42`) bắt đủ **`2/2` nhóm lỗi / `6/6` cờ (`Recall = 100.0%`, `Precision = 6/6 = 100.0%`)**.
  - **`sequence_04`:** đang ghi `0/0 (chờ xác nhận mắt trên CVAT)`; trên kiểm chứng định lượng tự động của `seq01..04`, bộ 11 luật đã phủ toàn bộ các dạng lỗi dữ liệu số gồm lệch calib `seq01 cam03`, size drift `seq01 T3`, lệch đồng bộ `seq03 cam05`, yaw flip `seq03 T2`, ID swap `seq03 T4/T6`, size ngoài khoảng `seq04 T5`, và box ma `seq04 T90`, đồng thời `0` cờ sai trên `seq02`.
- **Quy định AI (`RULES.md`):** Chỉ dùng AI phân tích trên tệp số liệu JSON/PCD/CSV và mã nguồn Python, **không** đưa ảnh `.jpg` vào AI; toàn bộ ngưỡng, độ lệch px, CUSUM và hồi quy đều được kiểm chứng lại bằng script cục bộ chạy trực tiếp trên `data/sequence_01..04`.
