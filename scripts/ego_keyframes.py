"""Lay vi tri ego cua moi keyframe LIDAR_TOP tu bang goc nuScenes.

    python -I -X utf8 ego_keyframes.py

Doc sample_data.json (1,3 GB) va ego_pose.json (645 MB) theo tung dong, khong nap
ca tep vao bo nho. Ket qua: work/ego_keyframes.json
    {sample_token: {"ego": [x, y, z], "yaw": rad, "ts": micro, "file": duong dan}}

Kiem tra ngay trong script: tap sample_token phai trung khop voi index_keyframes.json.
"""
import json
import math
import os
import re
import sys

# Chi mot duong dan can doi khi chay may khac: bien moi truong NUSCENES_DIR.
NUSC = os.environ.get("NUSCENES_DIR", "D:/AIA/nuscenes/trainval")
META = os.path.join(NUSC, "v1.0-trainval")
INDEX = os.path.join(NUSC, "index_keyframes.json")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "work", "ego_keyframes.json")
STR = re.compile(r'"(\w+)":\s*"([^"]*)"')
NUM = re.compile(r'"(\w+)":\s*(-?[\d.eE+]+),?\s*$')


def records(path):
    """Sinh tung ban ghi (danh sach dong) cua mot bang nuScenes in dep."""
    with open(path, encoding="utf-8") as fh:
        buf = None
        for line in fh:
            s = line.strip()
            if s in ("{", "{,"):
                buf = []
            elif s.startswith("}"):
                if buf is not None:
                    yield buf
                buf = None
            elif buf is not None:
                buf.append(s)


def lidar_keyframes():
    """sample_token -> (ego_pose_token, timestamp, filename) cho LIDAR_TOP keyframe."""
    out = {}
    n = 0
    for rec in records(os.path.join(META, "sample_data.json")):
        n += 1
        blob = "\n".join(rec)
        if "samples/LIDAR_TOP/" not in blob or '"is_key_frame": true' not in blob:
            continue
        d = dict(STR.findall(blob))
        ts = None
        for line in rec:
            m = NUM.match(line)
            if m and m.group(1) == "timestamp":
                ts = int(float(m.group(2)))
        out[d["sample_token"]] = (d["ego_pose_token"], ts, d["filename"])
    print("sample_data: %d ban ghi, %d keyframe LIDAR_TOP" % (n, len(out)), flush=True)
    return out


def poses(wanted):
    """ego_pose_token -> (translation, yaw) chi cho cac token can dung."""
    out = {}
    for rec in records(os.path.join(META, "ego_pose.json")):
        tok = None
        for line in rec:
            m = STR.search(line)
            if m and m.group(1) == "token":
                tok = m.group(2)
                break
        if tok is None or tok not in wanted:
            continue
        d = json.loads("{" + "".join(rec).rstrip(",") + "}")
        w, x, y, z = d["rotation"]
        yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
        out[tok] = (d["translation"], yaw)
    print("ego_pose: %d/%d token can tim da co" % (len(out), len(wanted)), flush=True)
    return out


def main():
    key = lidar_keyframes()
    ego = poses({v[0] for v in key.values()})
    rows = {}
    for sample, (etok, ts, fname) in key.items():
        if etok not in ego:
            continue
        trans, yaw = ego[etok]
        rows[sample] = {"ego": trans, "yaw": yaw, "ts": ts, "file": fname}
    with open(INDEX, encoding="utf-8") as fh:
        want = {s["token"] for s in json.load(fh)["samples"]}
    missing = want - set(rows)
    extra = set(rows) - want
    print("index: %d keyframe | thieu %d | thua %d" % (len(want), len(missing), len(extra)), flush=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(rows, fh)
    print("da ghi %s (%d dong)" % (OUT, len(rows)), flush=True)
    return 0 if not missing and not extra else 1


if __name__ == "__main__":
    sys.exit(main())
