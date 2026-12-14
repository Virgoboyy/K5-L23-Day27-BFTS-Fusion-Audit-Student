# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): BFTS
- Lớp / Level: Lớp A, Level 2 (`L2A`)
- Nhánh thực hiện: B
- Repo nhóm: [K5-L23-Day27-BFTS-Fusion-Audit-Student](https://github.com/Virgoboyy/K5-L23-Day27-BFTS-Fusion-Audit-Student)

## Thành viên

Danh sách 5 thành viên nhóm BFTS (giữ nguyên thứ tự bí danh `P1`–`P5` từ Day 25–26). Dùng cột `Bí danh` (`P1` … `P5`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Sequence phụ trách | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------------------ | ------- |
| 1 | Lã Thái Hòa | 2A202603069 | lathaihoa2003@gmail.com | P1 | `sequence_01` | Người chạy lệnh & Script (`labkit --health`, `fusion_checks_l2.py` gồm cả chạy 1 lần `sequence_05`, cập nhật `flags_01..04.csv`, viết 2 luật nhánh B nếu làm) |
| 2 | Phan Lê Hoàng Phúc | 2A202603180 | phuchoang.path@gmail.com | P2 | `sequence_02` | Trưởng guideline (phân tích `track_health_01..04.csv`, chốt `ket-qua/thresholds.yaml` kèm `# lý do:`, viết `ket-qua/check_report.md` gồm precision và tách calib/đồng bộ) |
| 3 | Nguyễn Thế Phách | 2A202603045 | thephach5@gmail.com | P3 | `sequence_03` | Trưởng nhật ký (người duy nhất ghi `ket-qua/audit_log.csv`, quản lý quỹ ≤ 30 lượt mở ảnh, ≤ 3/track, ≤ 10/seq) |
| 4 | Trịnh Đức Mạnh | 2A202603167 | trinhducmanh204@gmail.com | P4 | `sequence_04` | Trưởng QC (`ket-qua/qc6.csv`, `ket-qua/decision.md`, đối chiếu nguyên nhân gốc `LBL/MDL/SNS/PRC`, kiểm mỗi nhận định có số) |
| 5 | Nguyễn Huy Vượng | 2A202603133 | vuongvnbn1@gmail.com | P5 | `sequence_05` (hold-out T4) | Điều phối & Quản lý fork (giữ repo chung, kiểm `labkit --checkpoint`, gắn tag `lock-d27` phút 80, giữ mốc giờ, tổng hợp `report/team/group_report.md` và 5 slide `ket-qua/present.pdf`) |

### Quy tắc phối hợp trên CVAT
- Mỗi sequence `01..05` chỉ dựng và mở trên đúng một máy CVAT theo phân công ở bảng trên; thành viên nào cần xác nhận cờ của sequence nào thì xem trên máy phụ trách sequence đó.
- `P3` (Nguyễn Thế Phách) là người duy nhất cập nhật `ket-qua/audit_log.csv` để đảm bảo quỹ 30 lượt không bị đếm trùng.
- Mọi thành viên tự viết báo cáo cá nhân kèm 3 câu Exit ticket tại `report/team/<MSSV>_<HoTen>.md` trước mốc phút 135.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

- Xe đỗ track: `track_id=4` (`v = 0.36 m/s`, `l = 4.35 m`)
- Xe chạy track: `track_id=7` (`v = 13.05 m/s`, `l = 4.78 m`)
- Nhân chứng đang bất đồng (nếu có): Không có bất đồng ở frame 0 — trên CVAT `v2.84.0` Task `69` (`D27-BFTS-seq01`), cả 3 nhân chứng (đám mây điểm LiDAR, hộp cuboid 3D và khung dây chiếu lên `cam01`/`cam03`/`cam05`) đều khớp nhau (lượt làm quen T1, không tính vào quỹ 30 lượt).

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng `report/team/MSSV_HoTen.md` (không dấu, không khoảng trắng):

- `report/team/2A202603069_LaThaiHoa.md`
- `report/team/2A202603180_PhanLeHoangPhuc.md`
- `report/team/2A202603045_NguyenThePhach.md`
- `report/team/2A202603167_TrinhDucManh.md`
- `report/team/2A202603133_NguyenHuyVuong.md`
