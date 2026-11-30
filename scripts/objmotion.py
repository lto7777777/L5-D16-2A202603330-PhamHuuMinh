"""Do chuyen dong that cua doi tuong giua hai keyframe, roi thu luat gop thu hai.

    python -I -X utf8 objmotion.py

Luat gop thu nhat (coverage.py) chi nhin vi tri xe, nen khi xe dung yen ma canh
vat chuyen dong thi no van gop. Script nay doc nhan goc de biet moi doi tuong
la ai (instance_token) va o dau trong he toa do chung, nho do do duoc:
    appeared / vanished  so doi tuong xuat hien hoac bien mat
    max_move_m           doi tuong khop nhau dich chuyen xa nhat
Luat gop thu hai: chi gop khi xe di chuyen it, khong qua 2 doi tuong doi, va
khong doi tuong nao dich chuyen qua 1 m.

Bang anh xa lop lay tu nusc_read.py, cung bang da dung de dung index_keyframes.json.
Chi doc du lieu, khong sua gi trong bo du lieu goc.
"""
import csv
import json
import math
import os
import re
import statistics
import sys
from collections import defaultdict

# Chi mot duong dan can doi khi chay may khac: bien moi truong NUSCENES_DIR.
NUSC = os.environ.get("NUSCENES_DIR", "D:/AIA/nuscenes/trainval")
META = os.path.join(NUSC, "v1.0-trainval")
WORK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work")
MOVE_M = 1.0
MAX_OBJ_MOVE = 1.0
MAX_SET_CHANGE = 2
# Ban kinh xet, bang dung ban kinh o hinh kiem bang mat (bev.py, RNG = 32 m), chon
# truoc khi co ket qua. Doi tuong xa hon nguoi kiem khong nhin thay nen khong tinh.
RADIUS = 32.0
STR = re.compile(r'"(\w+)":\s*"([^"]*)"')
DETECTION = {
    "movable_object.barrier": "barrier", "vehicle.bicycle": "bicycle",
    "vehicle.bus.bendy": "bus", "vehicle.bus.rigid": "bus", "vehicle.car": "car",
    "vehicle.construction": "construction_vehicle", "vehicle.motorcycle": "motorcycle",
    "human.pedestrian.adult": "pedestrian", "human.pedestrian.child": "pedestrian",
    "human.pedestrian.construction_worker": "pedestrian",
    "human.pedestrian.police_officer": "pedestrian",
    "movable_object.trafficcone": "traffic_cone", "vehicle.trailer": "trailer",
    "vehicle.truck": "truck",
}


def records(path):
    with open(path, encoding="utf-8") as fh:
        buf = None
        for line in fh:
            s = line.strip()
            if s == "{":
                buf = []
            elif s.startswith("}"):
                if buf is not None:
                    yield buf
                buf = None
            elif buf is not None:
                buf.append(s)


def table(name):
    with open(os.path.join(META, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def annotations(pool):
    """sample_token -> {instance_token: (x, y, z)} cho 10 lop dung trong bai."""
    cat = {c["token"]: c["name"] for c in table("category")}
    keep_inst = {i["token"] for i in table("instance") if DETECTION.get(cat[i["category_token"]])}
    out = defaultdict(dict)
    n = 0
    for rec in records(os.path.join(META, "sample_annotation.json")):
        n += 1
        blob = "\n".join(rec)
        d = dict(STR.findall(blob))
        if d.get("sample_token") not in pool or d.get("instance_token") not in keep_inst:
            continue
        tr = json.loads("{" + "".join(rec).rstrip(",") + "}")["translation"]
        out[d["sample_token"]][d["instance_token"]] = tr
    print("sample_annotation: %d ban ghi, giu %d khung bao cho %d keyframe"
          % (n, sum(len(v) for v in out.values()), len(out)), flush=True)
    return out


def near(ann, ego_xy, radius):
    """Chi giu doi tuong nam trong ban kinh quanh xe."""
    if radius is None:
        return ann
    return {k: v for k, v in ann.items() if math.dist(v[:2], ego_xy) <= radius}


def compare(a, b, ego_a=None, ego_b=None, radius=None):
    """So hai keyframe: so doi tuong them, bot, khop, va muc dich chuyen."""
    if radius is not None:
        a, b = near(a, ego_a[:2], radius), near(b, ego_b[:2], radius)
    ka, kb = set(a), set(b)
    both = ka & kb
    moves = [math.dist(a[i][:2], b[i][:2]) for i in both]
    return {"appeared": len(kb - ka), "vanished": len(ka - kb), "matched": len(both),
            "max_move_m": round(max(moves), 3) if moves else 0.0,
            "med_move_m": round(statistics.median(moves), 3) if moves else 0.0}


def main():
    with open(os.path.join(WORK, "pairs_all.csv"), encoding="utf-8", newline="") as fh:
        pairs = list(csv.DictReader(fh))
    with open(os.path.join(WORK, "ego_keyframes.json"), encoding="utf-8") as fh:
        ego = json.load(fh)
    pool = set()
    order = defaultdict(list)
    for p in pairs:
        pool.add(p["left_id"])
        pool.add(p["right_id"])
    ann = annotations(pool)
    for p in pairs:
        order[p["scene"]].append(p)

    for p in pairs:
        ea, eb = ego[p["left_id"]]["ego"], ego[p["right_id"]]["ego"]
        p.update(compare(ann[p["left_id"]], ann[p["right_id"]], ea, eb, RADIUS))
        p["max_move_all_m"] = compare(ann[p["left_id"]], ann[p["right_id"]])["max_move_m"]
    with open(os.path.join(WORK, "pairs_motion.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(pairs[0].keys()))
        w.writeheader()
        w.writerows(pairs)

    # Luat gop thu hai, van theo moc neo nhung xet them noi dung canh.
    groups_v2 = 0
    merged_v2 = set()
    for scene, ps in order.items():
        anchor = ps[0]["left_id"]
        groups_v2 += 1
        for p in ps:
            e0, e1 = ego[anchor]["ego"], ego[p["right_id"]]["ego"]
            c = compare(ann[anchor], ann[p["right_id"]], e0, e1, RADIUS)
            ok = (math.dist(e0[:2], e1[:2]) <= MOVE_M
                  and c["appeared"] + c["vanished"] <= MAX_SET_CHANGE
                  and c["max_move_m"] <= MAX_OBJ_MOVE)
            if ok:
                merged_v2.add((p["left_id"], p["right_id"]))
            else:
                groups_v2 += 1
                anchor = p["right_id"]
    n_frames = len(pool)
    v1_merged = sum(1 for p in pairs if p["grouped"] == "true")
    print("")
    print("khung hinh trong kho: %d" % n_frames)
    print("luat 1 (chi vi tri xe):      gop %d cap -> %d diem nhin" % (v1_merged, n_frames - v1_merged))
    print("luat 2 (them noi dung canh): gop %d cap -> %d diem nhin" % (len(merged_v2), groups_v2))

    # Doi chieu voi cac cap da kiem bang mat.
    with open(os.path.join(WORK, "verdicts.csv"), encoding="utf-8", newline="") as fh:
        eyes = list(csv.DictReader(fh))
    by_pair = {(p["left_id"], p["right_id"]): p for p in pairs}
    agree1 = agree2 = 0
    print("")
    print("  %-12s %-10s %7s %5s %5s %7s %8s | %-6s %-6s %-6s" % (
        "canh", "nhom", "xe(m)", "them", "bot", "xa32m", "xa_tatca", "mat", "luat1", "luat2"))
    for e in eyes:
        key = (e["left_id"], e["right_id"])
        p = by_pair[key]
        g1 = p["grouped"] == "true"
        # Mat thuong cham tung cap, nen luat 2 o bang nay cung cham tung cap
        # (khong theo chuoi moc neo) de hai ben so sanh duoc voi nhau.
        g2 = (float(p["dist_m"]) <= MOVE_M and p["appeared"] + p["vanished"] <= MAX_SET_CHANGE
              and p["max_move_m"] <= MAX_OBJ_MOVE)
        eye = e["near_duplicate"] == "true"
        agree1 += g1 == eye
        agree2 += g2 == eye
        print("  %-12s %-10s %7.3f %5d %5d %7.3f %8.3f | %-6s %-6s %-6s" % (
            e["scene"], e["kind"], float(p["dist_m"]), p["appeared"], p["vanished"],
            p["max_move_m"], p["max_move_all_m"], str(eye).lower(), str(g1).lower(), str(g2).lower()))
    print("  khop voi mat thuong: luat 1 %d/%d | luat 2 %d/%d" % (agree1, len(eyes), agree2, len(eyes)))

    with open(os.path.join(WORK, "v2.json"), "w", encoding="utf-8") as fh:
        json.dump({"frames": n_frames, "v1_merged": v1_merged, "v1_views": n_frames - v1_merged,
                   "v2_merged": len(merged_v2), "v2_views": groups_v2,
                   "agree_eye_v1": agree1, "agree_eye_v2": agree2, "eye_pairs": len(eyes),
                   "thresholds": {"ego_m": MOVE_M, "obj_move_m": MAX_OBJ_MOVE,
                                  "set_change": MAX_SET_CHANGE}}, fh, ensure_ascii=False)
    print("")
    print("da ghi work/pairs_motion.csv va work/v2.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
