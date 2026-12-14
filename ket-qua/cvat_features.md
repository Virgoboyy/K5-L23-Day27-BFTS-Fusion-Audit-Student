# Xưởng tính năng CVAT · Nhóm BFTS

Chỉ ghi số tổng hợp và mã nguồn. Không dán ảnh dữ liệu, ảnh chụp màn hình hay nhãn gốc.

## Nhật ký chỗ đau khi dùng CVAT (Community v2.84.0)

| # | Đang làm gì | Tốn bao nhiêu (click / giây / frame phải lướt) | Mong CVAT làm gì | Bản trả phí có chưa? |
| --- | --- | --- | --- | --- |
| 1 | Mở job 3D `D27-BFTS-seq01` tìm frame bắt đầu lệch calibration của `cam03` | Phải lướt qua 20 frame × 3 camera (60 khung nhìn), ~40 click trước khi phát hiện bậc thang tại `f8` | Hiển thị dải **đèn tín hiệu frame × camera** theo độ lệch chiếu trung vị để nhảy thẳng tới frame đỏ | Chưa có cảnh báo fusion theo camera |
| 2 | Phân biệt lỗi đồng bộ thời gian với lỗi calibration trên `seq03 cam05` | Mở nhiều track chạy/đỗ luân phiên, mất ~6–8 lượt mở ảnh (~90 giây/sequence) để so sánh bằng mắt | Tự tách xe đỗ (`<= 1 m/s`) với xe chạy (`> 1 m/s`), tính hệ số dốc `a` và ước lượng độ trễ `Δt` | Không có |
| 3 | Xem tab **Issues** sau khi gắn cờ tự động trên task 3D | CVAT Community v2.84.0 chỉ hiển thị tab Issues trên job ảnh 2D, không hiện trên workspace Standard 3D | Hỗ trợ Issues hoặc tự sinh **task ảnh 2D chỉ chứa frame bị cờ** kèm box Issue đặt sẵn | Không có cho 3D fusion |
| 4 | Kiểm tra kích thước trôi (`T3`) hoặc đổi ID (`T4/T6`) giữa 10 track trong job | Phải bấm từng track qua 20 frame (~200 lượt chọn đối tượng) để xem chiều dài `l` có đổi từ `4.35 → 5.44 m` hay không | Tự đánh dấu bất thường hình học (độ biến thiên kích thước, gia tốc `> 60 m/s²`, hộp thiếu 2D match) | Chỉ có kiểm tra chung sau khi nộp, chưa có vật lý 3D |
| 5 | Tự kiểm ngưỡng trước khi khóa `lock-d27` trên bản Community | Không có honeypot/GT cho 3D cuboid (`cvat#11396`), nhóm không biết ngưỡng `0.5°` bắt tốt cỡ lỗi nào | Cho phép gieo lỗi góc có kiểm soát trên bản sao sequence sạch để đo tỉ lệ bắt và sai số ước lượng | Honeypot chỉ hỗ trợ 2D |

## Thẻ 1 · Đèn tín hiệu Camera & CUSUM Jump Locator

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số 1 trong nhật ký |
| Lỗi thật hoặc chỗ đau hôm nay | `seq01` · mọi track visible trên `cam03` · `frame 8–19` · số đo: độ lệch trung vị nhảy từ `1.2–3.5 px` (`f0–7`) lên `17.0–22.2 px` (`f8–19`), `CUSUM max = 182.36 px` tại `f8`; người duyệt phải lướt 20 frame nếu không có chỉ báo |
| Họ lỗi | `calibration` / thao tác CVAT |
| Người gán nhãn đang khổ ở đâu | Khi vào workspace 3D, không có chỉ báo nào cho biết camera nào lệch và lệch từ frame nào nên phải bấm từng frame tìm bằng mắt. |
| Hành vi mong muốn trong CVAT | Khi mở job 3D có calibration, CVAT vẽ thanh timeline màu xanh/vàng/đỏ theo từng camera và nhảy thẳng tới frame đầu tiên vượt ngưỡng CUSUM để tiết kiệm lượt kiểm. |
| CVAT hiện có | Từ v2.84.0 đã chiếu được cuboid 3D lên ảnh camera (`cvat-image-meta`) nhưng không hiển thị độ lệch pixel so với detection 2D. |
| Còn thiếu | Cộng đồng đang đề nghị chiếu/gán nhãn đa camera theo calibration ([cvat#11396](https://github.com/cvat-ai/cvat/issues/11396), [cvat#5227](https://github.com/cvat-ai/cvat/issues/5227)). |
| Tier | ⭐ + ⭐⭐⭐ |

## Thẻ 2 · Bác sĩ xe đỗ / xe chạy, Tự hiệu chỉnh góc Yaw & Ước lượng độ trễ Δt

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số 2 trong nhật ký & lỗi thật `seq01 cam03`, `seq03 cam05` |
| Lỗi thật hoặc chỗ đau hôm nay | `seq01 · cam03 · f8–19`: xe đỗ lệch `15.84 px`, xe chạy `13.28 px`, OLS `a = -0.127`, quét yaw xe đỗ ước lượng `-0.90°` đưa dư từ `18.71 px` về `2.24 px`; `seq03 · cam05 · f0–19`: xe đỗ `2.08 px`, xe chạy `9.59 px`, OLS `a = 1.981 px/(m/s)` (`r = 0.494`), ước lượng độ trễ `Δt = 179.4 ms` (`95% CI [163.9, 188.7] ms`) |
| Họ lỗi | `calibration` vs `đồng bộ` |
| Người gán nhãn đang khổ ở đâu | Cùng thấy hộp trượt trên ảnh, annotator dễ sửa nhầm cuboid 3D hoặc nhầm lẫn giữa lệch góc gắn camera với lệch đồng bộ timestamp. |
| Hành vi mong muốn trong CVAT | Khi phát hiện độ lệch chiếu, CVAT tự tách nhóm xe đỗ và xe chạy, chẩn đoán nguyên nhân cảm biến và đề xuất góc yaw bù hoặc độ trễ timestamp để xác nhận nhanh. |
| CVAT hiện có | Có dữ liệu ngoại tham số theo frame và hình chiếu 3D→2D nhưng chưa có phân tích theo vận tốc track. |
| Còn thiếu | Chưa có công cụ chẩn đoán calibration/time-sync tích hợp ([cvat#11396](https://github.com/cvat-ai/cvat/issues/11396), [cvat#6417](https://github.com/cvat-ai/cvat/issues/6417)). |
| Tier | ⭐⭐ + ⭐⭐⭐ |

## Thẻ 3 · Task 2D chỉ chứa frame nghi ngờ & Gắn cờ CVAT Issues qua SDK

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số 3 trong nhật ký & lỗi thật `seq04 T90`, `seq01 cam03/T3` |
| Lỗi thật hoặc chỗ đau hôm nay | `seq01..04`: tổng `80` frame (`240` ảnh camera), nhưng thực tế chỉ có `16` frame nghi ngờ (`seq01`: 5, `seq02`: 0, `seq03`: 6, `seq04`: 5); `seq04 · T90 · f4–11` có `0` điểm LiDAR và `0/16` 2D match |
| Họ lỗi | `ghost` / mọi họ lỗi / thao tác CVAT |
| Người gán nhãn đang khổ ở đâu | Bản Community 2.84 không hiện tab Issues trên job 3D, và người QA phải tự tìm đúng camera/frame/xe giữa hàng chục ảnh. |
| Hành vi mong muốn trong CVAT | Khi có `flags_0N.csv`, hệ thống dựng tự động task 2D gọn nhẹ chỉ gồm các frame bị cờ và tạo sẵn Issue khoanh vùng hộp chiếu `[x1, y1, x2, y2]` kèm số liệu nguyên nhân. |
| CVAT hiện có | API `POST /api/issues` (`cvat_sdk` `models.IssueWriteRequest`) hoạt động ổn định và hiển thị đầy đủ trên job ảnh 2D. |
| Còn thiếu | Tab Issues trên workspace Standard 3D và bộ lọc "chỉ mở frame có cờ" trong job có sẵn. |
| Tier | ⭐⭐ + ⭐⭐⭐ |

## Thẻ 4 · Phép thử ngược (Synthetic Stress Test) kiểm chuẩn bộ phát hiện 3D

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số 5 trong nhật ký & `sequence_02` sạch |
| Lỗi thật hoặc chỗ đau hôm nay | Gieo lỗi góc `[0.2°, 0.5°, 0.8°, 1.0°]` trên `cam03` từ `f10` của `seq02` sạch: bắt được `0/1` ở `0.2°` (dưới ngưỡng `0.5°`), `3/3` ở mức `0.5°, 0.8°, 1.0°`, CUSUM bắt tại `f11` (`0.5°`) và đúng `f10` (`0.8°, 1.0°`), ước lượng lại góc chính xác `0.20°, 0.50°, 0.80°, 1.00°` |
| Họ lỗi | kiểm chính bộ kiểm |
| Người gán nhãn đang khổ ở đâu | Không có nhãn chuẩn và Community không hỗ trợ Honeypot cho 3D nên nhóm không đo được độ nhạy của bộ quy tắc theo độ lớn lỗi. |
| Hành vi mong muốn trong CVAT | Cho phép tạo bài kiểm tra gieo lỗi tự động trên bản sao dữ liệu sạch để xác minh ngưỡng QA trước khi nghiệm thu lô lớn. |
| CVAT hiện có | Bản Enterprise có Honeypots/GT cho 2D nhưng không có cho 3D cuboid calibration. |
| Còn thiếu | Cơ chế kiểm chuẩn tự động (synthetic QA calibration test) cho dự án 3D. |
| Tier | ⭐⭐⭐ |

---

## Tính năng đã làm thật: Ghép Thẻ 1 + 2 + 3 + 4 (`Fusion Doctor 4-trong-1`)

**Chạy lại (1 dòng từ gốc repo):**

```powershell
python ket-qua/tinh-nang/fusion_doctor.py --data data --flags-dir ket-qua --out-dir ket-qua/tinh-nang
```

*(Tùy chọn đẩy task ảnh 2D chỉ chứa frame nghi ngờ kèm CVAT Issues qua `cvat_sdk` `2.84.0`: đặt `CVAT_USER` và `CVAT_PASSWORD` trong biến môi trường rồi thêm `--push-suspect-2d sequence_01 --zip-dir ../d27-cvat --group BFTS --host http://localhost:8080`. Đã chạy thử thành công trên CVAT local tạo task `D27-BFTS-seq01-suspect-2D` ID `70`, job `62`, `15` ảnh thay cho `60` ảnh và tạo `5` CVAT Issues tại hộp chiếu.)*

**Đầu ra:**
- `ket-qua/tinh-nang/fusion_doctor_report.html`: mở bằng trình duyệt, xem lưới đèn tín hiệu SVG 20 frame × 3 camera, bảng chẩn đoán xe đỗ/xe chạy, ước lượng góc yaw (`-0.90°`) và độ trễ (`179.4 ms`), định tuyến frame cần duyệt và bảng Phép thử ngược.
- `ket-qua/tinh-nang/fusion_doctor_summary.json`: bản tóm tắt JSON có cấu trúc.

**Số đo trước / sau:**

| Sequence | Trước (duyệt tay tuần tự) | Sau (có `Fusion Doctor`) | Ghi chú |
| --- | --- | --- | --- |
| `01` | `20/20` frame (`60` ảnh) | `5/20` frame (`[8, 10, 13, 14, 19]`) | Giảm 75% frame; tự ước lượng bù yaw `-0.90°` (`18.71 → 2.24 px`) |
| `02` | `20/20` frame (`60` ảnh) | `0/20` frame (`0` cờ sai) | Tiết kiệm 100% lượt tìm lỗi trên seq sạch; Phép thử ngược bắt `3/3` lỗi `>= 0.5°` |
| `03` | `20/20` frame (`60` ảnh) | `6/20` frame (`[0, 6, 9, 11, 12, 19]`) | Tách đúng đồng bộ `cam05` (`a=1.981`, `Δt=179.4 ms`, `95% CI [163.9, 188.7]`) |
| `04` | `20/20` frame (`60` ảnh) | `5/20` frame (`[0, 4, 7, 11, 19]`) | Khoanh gọn `T5` (`size_plausible`) và `T90` (`0` pts, `0` 2D match) |
| **Tổng `01..04`** | **`80/80` frame (`240` ảnh)** | **`16/80` frame (giảm 80%)** | Nằm gọn trong ngân sách 30 lượt mở ảnh cho toàn nhóm |

**Giới hạn đã biết:**
- Tự hiệu chỉnh góc hiện quét theo trục yaw camera `[-1.5°, +1.5°]`, chưa ước lượng đồng thời lỗi pitch/roll hoặc tịnh tiến lớn.
- Ước lượng độ trễ `Δt` dựa vào hình chiếu tốc độ ảnh `v_px >= 5 px/s`; khi xe đi thẳng trực diện tâm ảnh (`v_px ≈ 0`) độ nhạy giảm.
- Tùy chọn `--push-suspect-2d` dựng task ảnh 2D riêng để hiển thị tab Issues (do CVAT v2.84 không hiện Issues trên workspace 3D), không thay thế hoàn toàn việc kiểm point cloud 3D trên task gốc.

**Dùng AI?** Có (chỉ phân tích số liệu JSON/PCD/CSV và viết script Python, **không** đưa ảnh camera vào AI); nhóm kiểm lại toàn bộ gợi ý bằng cách chạy trực tiếp script trên `data/sequence_01..04`, đối chiếu với `flags_01..04.csv` và kiểm nghiệm bằng Phép thử ngược trên `sequence_02`.

**Tốn lượt mở ảnh?** Không: `0` lượt (tùy chọn `--push-suspect-2d` chỉ chuẩn bị task/issue cho người kiểm duyệt; khi người mở ảnh xem thực tế mới ghi vào `audit_log.csv`).
