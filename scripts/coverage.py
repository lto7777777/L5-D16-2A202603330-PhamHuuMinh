"""Dem anh truoc khi gop va dem canh sau khi gop tren kho nuScenes, roi do do phu.

    python -I -X utf8 coverage.py            # chay day du, co bam sha256
    python -I -X utf8 coverage.py --no-hash  # bo qua bam de chay nhanh

Dau vao: index_keyframes.json (34.149 keyframe, 850 canh), scene.json, log.json,
work/ego_keyframes.json (do ego_keyframes.py tao).

Nguong gop duoc chon tren split train roi moi ap dung cho split val, nen so bao cao
khong bi chon theo ket qua. Ket qua ghi ra work/ va cac bang minh chung trong de-D/.
"""
import csv
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

# Chi mot duong dan can doi khi chay may khac: bien moi truong NUSCENES_DIR.
NUSC = os.environ.get("NUSCENES_DIR", "D:/AIA/nuscenes/trainval")
META = os.path.join(NUSC, "v1.0-trainval")
SUB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(SUB, "work")
T_MOVE = 1.0
T_YAW = math.radians(5.0)
TARGET = 6
POOL = "val"
DEV = "train"
LOC = {"boston-seaport": "bos", "singapore-onenorth": "one",
       "singapore-queenstown": "que", "singapore-hollandvillage": "hol"}
ACCESS = "2026-11-30"
CHECKER = "Pham Huu Minh"
RAIN = re.compile(r"\brain")
AFTER = re.compile(r"after rain")
NIGHT = re.compile(r"\bnight")


def table(name):
    with open(os.path.join(META, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def scene_meta():
    logs = {l["token"]: l for l in table("log")}
    out = {}
    for s in table("scene"):
        lg = logs[s["log_token"]]
        d = s["description"].lower()
        night = bool(NIGHT.search(d))
        rain = bool(RAIN.search(d)) and not AFTER.search(d)
        out[s["name"]] = {
            "token": s["token"], "desc": s["description"], "location": lg["location"],
            "date": lg["date_captured"], "vehicle": lg["vehicle"], "nbr": s["nbr_samples"],
            "time": "dem" if night else "ngay", "weather": "mua" if rain else "khong_mua",
            "cell": "%s_%s_%s" % (LOC[lg["location"]], "dem" if night else "ngay",
                                  "mua" if rain else "khong_mua")}
    return out


def dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a[:2], b[:2])))


def dyaw(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def groups_of(seq, ego, t_move=T_MOVE, t_yaw=T_YAW):
    """Gop lien tiep: mot keyframe o lai nhom hien tai khi ego gan nhu khong doi."""
    out = []
    cur = []
    anchor = None
    for tok in seq:
        e = ego[tok]
        if anchor is None or dist(e["ego"], anchor["ego"]) > t_move or dyaw(e["yaw"], anchor["yaw"]) > t_yaw:
            if cur:
                out.append(cur)
            cur = [tok]
            anchor = e
        else:
            cur.append(tok)
    if cur:
        out.append(cur)
    return out


def main():
    do_hash = "--no-hash" not in sys.argv
    with open(os.path.join(NUSC, "index_keyframes.json"), encoding="utf-8") as fh:
        idx = json.load(fh)
    classes = idx["classes"]
    with open(os.path.join(WORK, "ego_keyframes.json"), encoding="utf-8") as fh:
        ego = json.load(fh)
    meta = scene_meta()

    samples = {}
    by_scene = defaultdict(list)
    for s in idx["samples"]:
        hist = Counter(classes[b[0]] for b in s["boxes"])
        samples[s["token"]] = {"scene": s["scene"], "split": s["split"], "ts": s["timestamp"],
                               "lidar": s["lidar"], "nbox": len(s["boxes"]), "hist": hist}
        by_scene[s["scene"]].append(s["token"])
    for sc in by_scene:
        by_scene[sc].sort(key=lambda t: samples[t]["ts"])
    del idx

    # Phan bo khoang di chuyen giua hai keyframe lien tiep, tinh tren split dev (train).
    dev_d = []
    for sc, toks in by_scene.items():
        if samples[toks[0]]["split"] != DEV:
            continue
        for a, b in zip(toks, toks[1:]):
            dev_d.append(dist(ego[a]["ego"], ego[b]["ego"]))
    edges = [0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 100.0]
    hist_dev = [sum(1 for d in dev_d if lo <= d < hi) for lo, hi in zip(edges, edges[1:])]
    print("split dev (train): %d cap lien tiep" % len(dev_d))
    for (lo, hi), n in zip(zip(edges, edges[1:]), hist_dev):
        print("  %5.2f - %5.2f m : %6d  (%4.1f%%)" % (lo, hi, n, 100.0 * n / len(dev_d)))

    pool_scenes = sorted(sc for sc, toks in by_scene.items() if samples[toks[0]]["split"] == POOL)
    pool_toks = [t for sc in pool_scenes for t in by_scene[sc]]
    print("")
    print("kho (split %s): %d canh, %d keyframe" % (POOL, len(pool_scenes), len(pool_toks)))

    # Gop va do nhay cua ket qua theo nguong
    sens = {}
    for t in (0.5, 1.0, 2.0):
        sens[t] = sum(len(groups_of(by_scene[sc], ego, t_move=t)) for sc in pool_scenes)
    groups = {sc: groups_of(by_scene[sc], ego) for sc in pool_scenes}
    n_view = sum(len(g) for g in groups.values())
    print("diem nhin sau khi gop (nguong 1,0 m / 5 do): %d" % n_view)
    for t in sorted(sens):
        print("  nguong %.1f m -> %d diem nhin (%.1f%% so anh)" % (t, sens[t], 100.0 * sens[t] / len(pool_toks)))

    gid = {}
    for sc, gs in groups.items():
        for i, g in enumerate(gs):
            for t in g:
                gid[t] = "%s-v%03d" % (sc, i + 1)
    pairs = []
    for sc in pool_scenes:
        toks = by_scene[sc]
        for a, b in zip(toks, toks[1:]):
            ha, hb = samples[a]["hist"], samples[b]["hist"]
            l1 = sum((ha - hb).values()) + sum((hb - ha).values())
            pairs.append({"scene": sc, "left_id": a, "right_id": b,
                          "dist_m": round(dist(ego[a]["ego"], ego[b]["ego"]), 3),
                          "dyaw_deg": round(math.degrees(dyaw(ego[a]["yaw"], ego[b]["yaw"])), 2),
                          "grouped": gid[a] == gid[b], "nbox_left": samples[a]["nbox"],
                          "nbox_right": samples[b]["nbox"], "class_l1": l1, "group_id": gid[a]})
    os.makedirs(WORK, exist_ok=True)
    with open(os.path.join(WORK, "pairs_all.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(pairs[0].keys()))
        w.writeheader()
        for p in pairs:
            w.writerow({k: (str(v).lower() if isinstance(v, bool) else v) for k, v in p.items()})
    ng = sum(1 for p in pairs if p["grouped"])
    print("cap lien tiep trong kho: %d | thuat toan gop: %d (%.1f%%)" % (len(pairs), ng, 100.0 * ng / len(pairs)))
    same = sum(1 for p in pairs if p["grouped"] and p["class_l1"] == 0)
    print("  cap da gop ma so luong tung lop giong nhau: %d (%.1f%%)" % (same, 100.0 * same / max(ng, 1)))

    cells = {}
    for loc in LOC.values():
        for tm in ("ngay", "dem"):
            for wt in ("khong_mua", "mua"):
                cells["%s_%s_%s" % (loc, tm, wt)] = {"scenes": [], "keyframes": 0, "views": 0}
    for sc in pool_scenes:
        c = cells[meta[sc]["cell"]]
        c["scenes"].append(sc)
        c["keyframes"] += len(by_scene[sc])
        c["views"] += len(groups[sc])
    rows = []
    for cid in sorted(cells):
        c = cells[cid]
        rows.append((cid, len(c["scenes"]), c["keyframes"], c["views"], max(0, TARGET - len(c["scenes"]))))
    print("")
    print("o do phu (chi tieu %d canh moi o):" % TARGET)
    print("  %-18s %6s %9s %8s %6s" % ("cell_id", "canh", "keyframe", "diemnhin", "thieu"))
    for r in rows:
        print("  %-18s %6d %9d %8d %6d" % r)
    tot_gap = sum(r[4] for r in rows)
    empty = [r[0] for r in rows if r[1] == 0]
    print("  tong thieu: %d luot canh | o trong: %d (%s)" % (tot_gap, len(empty), ", ".join(empty)))

    with open(os.path.join(SUB, "evidence", "quota.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cell_id", "target"])
        for cid, *_ in rows:
            w.writerow([cid, TARGET])
    with open(os.path.join(SUB, "evidence", "observations.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sample_id", "cell_id", "scene_id"])
        for t in pool_toks:
            w.writerow([t, meta[samples[t]["scene"]]["cell"], samples[t]["scene"]])

    hashes = {}
    if do_hash:
        for i, t in enumerate(pool_toks):
            p = os.path.join(NUSC, samples[t]["lidar"].replace("/", os.sep))
            h = hashlib.sha256()
            with open(p, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            hashes[t] = h.hexdigest()
            if (i + 1) % 1500 == 0:
                print("  bam %d/%d" % (i + 1, len(pool_toks)), flush=True)
    with open(os.path.join(SUB, "data_manifest.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sample_id", "source_name", "source_url", "source_version", "source_item_id",
                    "access_date", "license_ref", "rights_status", "approved_use", "rights_checked_on",
                    "rights_checked_by", "share_allowed", "transformations", "checksum", "role", "group_id"])
        for t in pool_toks:
            w.writerow([t, "nuScenes", "https://www.nuscenes.org/nuscenes", "v1.0-trainval",
                        samples[t]["lidar"], ACCESS, "CC BY-NC-SA 4.0", "allowed", "hoc tap", ACCESS,
                        CHECKER, "yes", "none", hashes.get(t, ""), "pool", samples[t]["scene"]])

    cand = sorted([p for p in pairs if p["grouped"]], key=lambda p: -p["class_l1"])[:30]
    cand += sorted([p for p in pairs if p["grouped"] and p["class_l1"] == 0], key=lambda p: p["dist_m"])[:10]
    cand += sorted([p for p in pairs if not p["grouped"]], key=lambda p: p["dist_m"])[:10]
    cand += sorted([p for p in pairs if not p["grouped"]], key=lambda p: -p["dist_m"])[:5]
    with open(os.path.join(WORK, "candidates.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(pairs[0].keys()))
        w.writeheader()
        for p in cand:
            w.writerow({k: (str(v).lower() if isinstance(v, bool) else v) for k, v in p.items()})

    summary = {
        "pool": {"split": POOL, "scenes": len(pool_scenes), "keyframes": len(pool_toks),
                 "viewpoints": n_view, "sensitivity_m": {str(k): v for k, v in sens.items()}},
        "dataset": {"keyframes": len(samples), "scenes": len(by_scene)},
        "pairs": {"total": len(pairs), "grouped": ng, "grouped_same_class_counts": same},
        "thresholds": {"move_m": T_MOVE, "yaw_deg": 5.0, "target_scenes_per_cell": TARGET},
        "dev_hist": {"edges": edges, "counts": hist_dev, "pairs": len(dev_d)},
        "cells": [{"cell_id": r[0], "scenes": r[1], "keyframes": r[2], "viewpoints": r[3], "gap": r[4]} for r in rows],
        "gap_total": tot_gap, "cells_empty": empty,
        "scene_meta": {sc: meta[sc] for sc in pool_scenes},
        "groups": {sc: groups[sc] for sc in pool_scenes},
    }
    with open(os.path.join(WORK, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False)
    print("")
    print("da ghi work/summary.json, work/pairs_all.csv, work/candidates.csv,")
    print("de-D/data_manifest.csv (%d dong), evidence/observations.csv, evidence/quota.csv" % len(pool_toks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
