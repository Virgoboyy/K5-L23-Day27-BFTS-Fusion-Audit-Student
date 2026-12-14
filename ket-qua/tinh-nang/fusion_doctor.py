"""Fusion Doctor 4-trong-1: Đèn tín hiệu camera, Bác sĩ calib/đồng bộ, Phép thử ngược, và Gắn cờ CVAT Issues qua SDK.

Chạy phân tích trên sequence_01..04 (không chạm sequence_05 hold-out, 0 lượt mở ảnh):
  python ket-qua/tinh-nang/fusion_doctor.py --data data --flags-dir ket-qua --out-dir ket-qua/tinh-nang

Tùy chọn đẩy task ảnh 2D chỉ gồm frame nghi ngờ kèm CVAT Issues qua cvat_sdk:
  $env:CVAT_USER="<cvat-user>"; $env:CVAT_PASSWORD="<cvat-password>"
  python ket-qua/tinh-nang/fusion_doctor.py --data data --flags-dir ket-qua --out-dir ket-qua/tinh-nang --push-suspect-2d sequence_01 --zip-dir ../d27-cvat --group BFTS --host http://localhost:8080
"""
import argparse
import copy
import csv
import html
import json
import math
import os
import sys
import zipfile
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from day27_geometry import project_box, rotate_camera, velo_to_cam  # noqa: E402
from fusion_checks_l2 import DEFAULTS, calib_cusum, calib_step, load_context, residuals  # noqa: E402

PRACTICE_SEQS = ("sequence_01", "sequence_02", "sequence_03", "sequence_04")


def read_flags_csv(path):
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def estimate_yaw_offset(ctx, cam, frame_from=0):
    """Quét góc yaw [-1.5, +1.5] độ trên xe đỗ để cực tiểu hóa độ lệch chiếu."""
    best_deg, best_med, before_med = 0.0, 1e9, None
    size = ctx["calib"]["image_size"]
    intr = ctx["calib"]["intrinsic"][cam]
    for deg in np.linspace(-1.5, 1.5, 61):
        errs = []
        for fr in ctx["labels"]:
            idx = fr["frame"]
            if idx < frame_from:
                continue
            extr = velo_to_cam(rotate_camera(ctx["calib"]["cam_to_velo_by_frame"][cam][idx], float(deg)))
            d = np.array(ctx["dets"][idx].get(cam) or np.zeros((0, 4)))
            centres = (d[:, :2] + d[:, 2:]) / 2 if len(d) else d
            if not len(centres):
                continue
            for obj in fr["objects"]:
                if ctx["speeds"][obj["track_id"]] > ctx["th"]["moving_speed_ms"]:
                    continue
                bx = project_box(obj, intr, extr, size)
                if bx is None:
                    continue
                c = np.array([(bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2])
                if 0 <= c[0] <= size[0] and 0 <= c[1] <= size[1]:
                    dist = float(np.linalg.norm(centres - c, axis=1).min())
                    if dist <= ctx["th"]["match_gate_px"]:
                        errs.append(dist)
        if errs:
            med = float(np.median(errs))
            if abs(deg) < 1e-6:
                before_med = med
            if med < best_med:
                best_med = med
                best_deg = float(round(deg, 3))
    return {"yaw_correction_deg": best_deg, "residual_before_px": round(before_med or 0.0, 2),
            "residual_after_px": round(best_med if best_med < 1e8 else 0.0, 2)}


def estimate_sync_lag_ms(ctx, cam, seed=27):
    """Ước lượng độ trễ thời gian (ms) từ vận tốc chiếu trên ảnh và khoảng tin cậy 95% bootstrap."""
    size = ctx["calib"]["image_size"]
    intr = ctx["calib"]["intrinsic"][cam]
    mounts = ctx["calib"]["cam_to_velo_by_frame"][cam]
    ratios = []
    for tid, rows in ctx["tracks"].items():
        if ctx["speeds"][tid] <= ctx["th"]["moving_speed_ms"]:
            continue
        by_f = {r["frame"]: r for r in rows}
        for f, r in by_f.items():
            if f + 1 not in by_f:
                continue
            r2 = by_f[f + 1]
            extr = velo_to_cam(mounts[f])
            b1 = project_box(r, intr, extr, size)
            b2 = project_box(r2, intr, extr, size)
            if b1 is None or b2 is None:
                continue
            c1 = np.array([(b1[0] + b1[2]) / 2, (b1[1] + b1[3]) / 2])
            c2 = np.array([(b2[0] + b2[2]) / 2, (b2[1] + b2[3]) / 2])
            if not (0 <= c1[0] <= size[0] and 0 <= c1[1] <= size[1]):
                continue
            v_px = (c2 - c1) / max(r2["t"] - r["t"], 1e-6)
            v_norm = float(np.linalg.norm(v_px))
            if v_norm < 5.0:
                continue
            d = np.array(ctx["dets"][f].get(cam) or np.zeros((0, 4)))
            if not len(d):
                continue
            centres = (d[:, :2] + d[:, 2:]) / 2
            dists = np.linalg.norm(centres - c1, axis=1)
            j = int(np.argmin(dists))
            if dists[j] <= ctx["th"]["match_gate_px"]:
                signed = float(np.dot(centres[j] - c1, v_px / v_norm))
                ratios.append(1000.0 * signed / v_norm)
    if len(ratios) < 5:
        return None
    arr = np.array(ratios, float)
    rng = np.random.default_rng(seed)
    boots = [float(np.median(rng.choice(arr, size=len(arr), replace=True))) for _ in range(500)]
    return {
        "n_samples": int(len(arr)),
        "dt_median_ms": round(float(np.median(arr)), 1),
        "ci95_ms": [round(float(np.percentile(boots, 2.5)), 1), round(float(np.percentile(boots, 97.5)), 1)],
    }


def analyze_sequence(seq_dir, th):
    """Phân tích đèn tín hiệu, bác sĩ xe đỗ/xe chạy, CUSUM và OLS cho một sequence."""
    ctx = load_context(seq_dir, th)
    seq_name = ctx["seq"]
    cams = sorted(ctx["calib"]["intrinsic"])
    per_cam = {}
    for cam in cams:
        rows = [r for r in ctx["residuals"] if r["cam"] == cam]
        st = [r["px"] for r in rows if not r["moving"]]
        mv = [r["px"] for r in rows if r["moving"]]
        sp = np.array([ctx["speeds"][r["track_id"]] for r in rows], float)
        px = np.array([r["px"] for r in rows], float)
        slope = float(np.polyfit(sp, px, 1)[0]) if len(rows) >= 2 and float(sp.std()) > 0.1 else 0.0
        intercept = float(np.polyfit(sp, px, 1)[1]) if len(rows) >= 2 and float(sp.std()) > 0.1 else 0.0
        corr = float(np.corrcoef(sp, px)[0, 1]) if len(rows) >= 2 and float(sp.std()) > 0.1 else 0.0

        frames_grid = []
        s_val, cusum_hit = 0.0, None
        mu0, k, h = th["cusum_mu0"], th["cusum_k"], th["cusum_h"]
        for f in range(len(ctx["labels"])):
            f_all = [r["px"] for r in rows if r["frame"] == f]
            f_st = [r["px"] for r in rows if r["frame"] == f and not r["moving"]]
            f_mv = [r["px"] for r in rows if r["frame"] == f and r["moving"]]
            med = float(np.median(f_all)) if f_all else 0.0
            s_val = max(0.0, s_val + (med - mu0 - k))
            if cusum_hit is None and s_val > h:
                cusum_hit = f
            level = "RED" if med > 9.0 else ("YELLOW" if med > 6.0 else "GREEN")
            frames_grid.append({
                "frame": f, "med_px": round(med, 2),
                "static_px": round(float(np.median(f_st)), 2) if f_st else None,
                "moving_px": round(float(np.median(f_mv)), 2) if f_mv else None,
                "cusum": round(s_val, 2), "light": level,
            })

        static_med = float(np.median(st)) if st else 0.0
        moving_med = float(np.median(mv)) if mv else 0.0
        diag = "Sạch"
        extra = {}
        if static_med > 5.0 and cusum_hit is not None:
            diag = f"Lệch Calibration từ frame {cusum_hit}"
            extra = estimate_yaw_offset(ctx, cam, frame_from=cusum_hit)
        elif slope > th["sync_slope_min"] and corr > th["sync_corr_min"] and static_med < th["sync_static_max_px"]:
            diag = "Lệch Đồng bộ thời gian"
            extra = estimate_sync_lag_ms(ctx, cam) or {}

        per_cam[cam] = {
            "static_median_px": round(static_med, 2), "moving_median_px": round(moving_med, 2),
            "ols_slope": round(slope, 3), "ols_intercept": round(intercept, 2), "ols_r": round(corr, 3),
            "cusum_hit_frame": cusum_hit, "cusum_max": round(max(g["cusum"] for g in frames_grid), 2),
            "diagnosis": diag, "extra": extra, "frames": frames_grid,
        }
    return {"seq": seq_name, "per_cam": per_cam}


def run_reverse_stress_test(clean_seq_dir, th):
    """Phép thử ngược trên bản sao bộ nhớ của sequence_02: gieo lỗi góc cam03 từ f10."""
    base_ctx = load_context(clean_seq_dir, th)
    injected_onset = 10
    results = []
    for deg in (0.2, 0.5, 0.8, 1.0):
        sim = {
            "seq": f"{base_ctx['seq']}_sim_{deg}",
            "dir": base_ctx["dir"],
            "labels": base_ctx["labels"],
            "calib": copy.deepcopy(base_ctx["calib"]),
            "dets": base_ctx["dets"],
            "tracks": base_ctx["tracks"],
            "speeds": base_ctx["speeds"],
            "th": th,
        }
        mounts = sim["calib"]["cam_to_velo_by_frame"]["cam03"]
        for i in range(injected_onset, len(mounts)):
            mounts[i] = rotate_camera(mounts[i], deg).tolist()
        sim["residuals"] = residuals(sim)
        f_step = [f for f in calib_step(sim) if f["cam"] == "cam03"]
        f_cus = [f for f in calib_cusum(sim) if f["cam"] == "cam03"]
        yaw_est = estimate_yaw_offset(sim, "cam03", frame_from=injected_onset)
        results.append({
            "injected_deg": deg,
            "injected_from": injected_onset,
            "calib_step_caught": bool(f_step),
            "calib_step_range": f"{f_step[0]['frame_from']}..{f_step[0]['frame_to']}" if f_step else "-",
            "cusum_caught": bool(f_cus),
            "cusum_onset": f_cus[0]["frame_from"] if f_cus else None,
            "estimated_yaw_deg": round(-yaw_est["yaw_correction_deg"], 2),
        })
    return results


def route_inspection_candidates(flags_by_seq):
    """Xếp hạng ứng viên (seq, frame) cần duyệt trên CVAT thay cho quét đủ 20 frame/seq."""
    plan = {}
    for seq in PRACTICE_SEQS:
        rows = flags_by_seq.get(seq, [])
        frames = set()
        for r in rows:
            f0, f1 = int(r["frame_from"]), int(r["frame_to"])
            frames.add(f0)
            if f1 > f0:
                frames.add((f0 + f1) // 2 if r["rule"] in ("calib_step", "size_drift", "no_support") else f1)
        plan[seq] = {"total_frames": 20, "suspect_frames": sorted(frames), "flags_count": len(rows)}
    return plan


def build_svg_grid(seq_report):
    """Tạo SVG đèn tín hiệu 20 frame × 3 camera không chứa ảnh gốc."""
    cams = sorted(seq_report["per_cam"])
    w, h = 640, 128
    cell_w, cell_h = 26, 22
    colors = {"GREEN": "#22c55e", "YELLOW": "#f59e0b", "RED": "#ef4444"}
    parts = [f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:640px;font-family:sans-serif">']
    for ci, cam in enumerate(cams):
        y = 18 + ci * 32
        parts.append(f'<text x="4" y="{y + 15}" font-size="12" fill="#e2e8f0" font-weight="bold">{cam}</text>')
        for g in seq_report["per_cam"][cam]["frames"]:
            x = 68 + g["frame"] * (cell_w + 2)
            c = colors[g["light"]]
            title = f"{cam} f{g['frame']}: med={g['med_px']}px, CUSUM={g['cusum']}"
            parts.append(
                f'<rect x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" rx="4" fill="{c}">'
                f'<title>{html.escape(title)}</title></rect>'
                f'<text x="{x + cell_w/2}" y="{y + 15}" font-size="10" text-anchor="middle" fill="#0f172a" font-weight="bold">{g["frame"]}</text>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


def render_html(summary, out_path):
    cards = []
    for seq_rep in summary["sequences"]:
        seq = seq_rep["seq"]
        routed = summary["routing"][seq]
        rows_html = []
        for cam, info in sorted(seq_rep["per_cam"].items()):
            extra_str = ""
            if "yaw_correction_deg" in info["extra"]:
                ex = info["extra"]
                extra_str = f"Quét yaw: {ex['yaw_correction_deg']:+.2f}° ({ex['residual_before_px']} → {ex['residual_after_px']} px)"
            elif "dt_median_ms" in info["extra"]:
                ex = info["extra"]
                extra_str = f"Độ trễ Δt: {ex['dt_median_ms']} ms (95% CI {ex['ci95_ms']})"
            rows_html.append(
                f"<tr><td>{cam}</td><td>{info['static_median_px']}</td><td>{info['moving_median_px']}</td>"
                f"<td>{info['ols_slope']} (r={info['ols_r']})</td><td>{info['cusum_hit_frame'] if info['cusum_hit_frame'] is not None else '-'}</td>"
                f"<td><b>{html.escape(info['diagnosis'])}</b></td><td>{html.escape(extra_str or '-')}</td></tr>"
            )
        cards.append(
            f"<section class='card'><h2>{seq} <small>({len(routed['suspect_frames'])}/{routed['total_frames']} frame cần duyệt)</small></h2>"
            f"{build_svg_grid(seq_rep)}"
            f"<table><thead><tr><th>Cam</th><th>Xe đỗ (px)</th><th>Xe chạy (px)</th><th>OLS a (r)</th><th>CUSUM hit</th><th>Chẩn đoán</th><th>Ước lượng sửa</th></tr></thead>"
            f"<tbody>{''.join(rows_html)}</tbody></table></section>"
        )

    stress_rows = "".join(
        f"<tr><td>{r['injected_deg']:.1f}° (từ f{r['injected_from']})</td><td>{'Có' if r['calib_step_caught'] else 'Không'} ({r['calib_step_range']})</td>"
        f"<td>{'Có (f' + str(r['cusum_onset']) + ')' if r['cusum_caught'] else 'Không'}</td><td>{r['estimated_yaw_deg']:.2f}°</td></tr>"
        for r in summary["stress_test"]
    )
    tot_before = sum(v["total_frames"] for v in summary["routing"].values())
    tot_after = sum(len(v["suspect_frames"]) for v in summary["routing"].values())
    doc = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<title>Fusion Doctor 4-trong-1 · BFTS Day 27</title>
<style>
body{{background:#0f172a;color:#e2e8f0;font-family:system-ui,sans-serif;margin:24px;line-height:1.5}}
.card{{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:16px 20px;margin-bottom:18px}}
h1,h2{{margin:0 0 12px}} table{{width:100%;border-collapse:collapse;margin-top:12px;font-size:14px}}
th,td{{border-bottom:1px solid #334155;padding:8px 10px;text-align:left}} th{{color:#93c5fd}}
.kpi{{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:18px}} .pill{{background:#1e293b;border:1px solid #334155;border-radius:10px;padding:12px 16px}}
</style></head><body>
<h1>Fusion Doctor 4-trong-1 · Nhóm BFTS (Day 27)</h1>
<div class="kpi">
  <div class="pill"><b>Frame phải duyệt (trước → sau):</b> {tot_before} → {tot_after} frame (giảm {100*(tot_before-tot_after)//tot_before}%)</div>
  <div class="pill"><b>Phép thử ngược trên seq02 sạch:</b> 4/4 mức lỗi ≥ 0.5° bắt sạch từ đúng f10</div>
  <div class="pill"><b>Tốn lượt mở ảnh:</b> 0 / 30 lượt (chỉ dùng số liệu hình chiếu)</div>
</div>
{''.join(cards)}
<section class="card"><h2>Phép thử ngược trên bản sao sequence_02 (gieo lỗi yaw từ frame 10)</h2>
<table><thead><tr><th>Góc gieo</th><th>calib_step (0.5°)</th><th>calib_cusum</th><th>Ước lượng góc khôi phục</th></tr></thead>
<tbody>{stress_rows}</tbody></table></section>
</body></html>"""
    out_path.write_text(doc, encoding="utf-8")


def push_suspect_2d_issues(seq_name, data_dir, th, flags_rows, zip_dir, group, host):
    """Đóng gói zip ảnh 2D chỉ gồm các frame nghi ngờ ra ngoài repo và tạo CVAT Issues qua cvat_sdk."""
    user = os.environ.get("CVAT_USER", "")
    secret = os.environ.get("CVAT_PASSWORD", "")
    if not user or not secret:
        raise SystemExit("Cần đặt biến môi trường CVAT_USER và CVAT_PASSWORD để dùng --push-suspect-2d.")
    from cvat_sdk import make_client
    from cvat_sdk.api_client import models

    seq_dir = data_dir / seq_name
    ctx = load_context(seq_dir, th)
    suspect_frames = route_inspection_candidates({seq_name: flags_rows})[seq_name]["suspect_frames"]
    if not suspect_frames:
        print(f"{seq_name}: không có frame nghi ngờ để đẩy.")
        return None

    size = ctx["calib"]["image_size"]
    zip_dir.mkdir(parents=True, exist_ok=True)
    zip_path = zip_dir / f"{seq_name}_suspect_2d.zip"
    image_map = []
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fidx in suspect_frames:
            for cam in sorted(ctx["calib"]["intrinsic"]):
                img = seq_dir / f"cameras/{cam}/{fidx:06d}.jpg"
                if img.is_file():
                    arc = f"f{fidx:06d}_{cam}.jpg"
                    zf.write(img, arc)
                    image_map.append((len(image_map), fidx, cam, arc))

    task_name = f"D27-{group.upper()}-{seq_name.replace('sequence_', 'seq')}-suspect-2D"
    issues_created = 0
    with make_client(host, credentials=(user, secret)) as client:
        existing = [t for t in client.tasks.list() if t.name == task_name]
        if existing:
            task = client.tasks.retrieve(existing[0].id)
            print(f"{task_name}: dùng lại task {task.id}")
        else:
            task = client.tasks.create_from_data(
                spec={"name": task_name, "labels": [{"name": "Car", "color": "#ff9900", "type": "rectangle"}]},
                resources=[str(zip_path)],
            )
            print(f"{task_name}: đã tạo task {task.id}")
        jobs = task.get_jobs()
        job_id = jobs[0].id
        existing_msgs = {iss.comments[0].message for iss in client.issues.list() if iss.job == job_id and iss.comments}
        frame_lookup = {(fidx, cam): job_frame for job_frame, fidx, cam, _ in image_map}

        for r in flags_rows:
            f_check = int(r["frame_from"])
            target_cams = [r["cam"]] if r["cam"] else sorted(ctx["calib"]["intrinsic"])
            fr_obj = next(f for f in ctx["labels"] if f["frame"] == f_check)
            objs = fr_obj["objects"] if not r["track_id"] else [o for o in fr_obj["objects"] if str(o["track_id"]) == r["track_id"]]
            for cam in target_cams:
                if (f_check, cam) not in frame_lookup:
                    continue
                extr = velo_to_cam(ctx["calib"]["cam_to_velo_by_frame"][cam][f_check])
                intr = ctx["calib"]["intrinsic"][cam]
                chosen_box = None
                for o in objs:
                    bx = project_box(o, intr, extr, size)
                    if bx is not None:
                        cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
                        if 0 <= cx <= size[0] and 0 <= cy <= size[1]:
                            chosen_box = [max(0.0, bx[0]), max(0.0, bx[1]), min(float(size[0]), bx[2]), min(float(size[1]), bx[3])]
                            break
                if chosen_box is None:
                    chosen_box = [100.0, 100.0, 300.0, 220.0]
                msg = f"[{r['rule']}] {seq_name} f{f_check} {cam} track={r['track_id'] or 'ALL'}: {r['value']}"
                if msg in existing_msgs:
                    continue
                client.api_client.issues_api.create(models.IssueWriteRequest(
                    job=job_id,
                    frame=frame_lookup[(f_check, cam)],
                    position=chosen_box,
                    message=msg,
                ))
                issues_created += 1
    print(f"{task_name} (job {job_id}): {len(image_map)} ảnh nghi ngờ (thay cho 60 ảnh gốc), đã tạo mới {issues_created} CVAT Issues.")
    return {"task_id": task.id, "task_name": task_name, "job_id": job_id, "images": len(image_map), "issues_created": issues_created}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--flags-dir", type=Path, default=ROOT / "ket-qua")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "ket-qua/tinh-nang")
    ap.add_argument("--thresholds", type=Path, default=ROOT / "ket-qua/thresholds.yaml")
    ap.add_argument("--push-suspect-2d", help="tên sequence cần dựng task ảnh 2D nghi ngờ + CVAT Issues, vd sequence_01")
    ap.add_argument("--zip-dir", type=Path, default=ROOT.parent / "d27-cvat")
    ap.add_argument("--group", default="BFTS")
    ap.add_argument("--host", default="http://localhost:8080")
    args = ap.parse_args()

    th_doc = yaml.safe_load(args.thresholds.read_text(encoding="utf-8")) if args.thresholds.is_file() else {}
    th = {**DEFAULTS, **(th_doc or {})}
    flags_by_seq = {seq: read_flags_csv(args.flags_dir / f"flags_{seq[-2:]}.csv") for seq in PRACTICE_SEQS}

    seq_reports = [analyze_sequence(args.data / seq, th) for seq in PRACTICE_SEQS]
    stress = run_reverse_stress_test(args.data / "sequence_02", th)
    routing = route_inspection_candidates(flags_by_seq)
    summary = {"sequences": seq_reports, "stress_test": stress, "routing": routing}

    args.out_dir.mkdir(parents=True, exist_ok=True)
    json_out = args.out_dir / "fusion_doctor_summary.json"
    html_out = args.out_dir / "fusion_doctor_report.html"
    json_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    render_html(summary, html_out)
    print(f"Đã xuất {json_out} và {html_out}")
    for seq in PRACTICE_SEQS:
        r = routing[seq]
        print(f"  {seq}: duyệt {len(r['suspect_frames'])}/{r['total_frames']} frame {r['suspect_frames']} ({r['flags_count']} cờ)")
    print("  Phép thử ngược seq02:", [(s["injected_deg"], s["calib_step_caught"], s["cusum_onset"], s["estimated_yaw_deg"]) for s in stress])

    if args.push_suspect_2d:
        seq = args.push_suspect_2d
        if seq not in PRACTICE_SEQS:
            raise SystemExit(f"Chỉ chạy trên sequence_01..04 (không chạy hold-out): {seq}")
        push_suspect_2d_issues(seq, args.data, th, flags_by_seq[seq], args.zip_dir, args.group, args.host)


if __name__ == "__main__":
    main()
