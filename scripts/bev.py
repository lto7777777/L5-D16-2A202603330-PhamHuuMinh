"""Ve hai keyframe canh nhau theo goc nhin tu tren xuong de kiem cap gan trung bang mat.

    python -I -X utf8 bev.py <danh_sach_cap.csv> <thu_muc_ra>

Danh sach cap can cac cot: scene, left_id, right_id, dist_m, dyaw_deg, grouped,
class_l1, kind. Moi cap ra mot tep PNG gom ba o: khung trai, khung phai, va o
chong hai bo khung bao (trai do, phai xanh). O chong chi dung duoc khi xe gan nhu
khong di chuyen, vi hai khung do trong he toa do rieng cua tung cam bien.

Chi doc du lieu, khong ghi gi vao bo du lieu goc.
"""
import csv
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Chi mot duong dan can doi khi chay may khac: bien moi truong NUSCENES_DIR.
NUSC = os.environ.get("NUSCENES_DIR", "D:/AIA/nuscenes/trainval")
INDEX = os.path.join(NUSC, "index_keyframes.json")
SIZE = 460
RNG = 32.0
SCALE = SIZE / (2 * RNG)
BAR = 54
VEHICLE = ("car", "truck", "bus", "trailer", "construction_vehicle")
TWO_WHEEL = ("bicycle", "motorcycle")
PERSON = ("pedestrian",)


def color_of(cls):
    if cls in VEHICLE:
        return (24, 95, 165)
    if cls in PERSON:
        return (226, 75, 74)
    if cls in TWO_WHEEL:
        return (186, 117, 23)
    return (59, 109, 17)


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def read_bin(rel):
    pts = np.fromfile(os.path.join(NUSC, rel.replace("/", os.sep)), dtype=np.float32)
    return pts.reshape(-1, 5)[:, :3]


def to_px(x, y):
    return (SIZE / 2 - y * SCALE, SIZE / 2 - x * SCALE)


def corners(b):
    _, x, y, _, length, width, _, yaw = b[:8]
    c, s = math.cos(yaw), math.sin(yaw)
    out = []
    for dx, dy in ((length / 2, width / 2), (length / 2, -width / 2),
                   (-length / 2, -width / 2), (-length / 2, width / 2)):
        out.append(to_px(x + dx * c - dy * s, y + dx * s + dy * c))
    return out


def panel(pts, boxes, classes, title, both=None):
    img = Image.new("RGB", (SIZE, SIZE), "white")
    d = ImageDraw.Draw(img)
    for r in (10, 20, 30):
        rp = r * SCALE
        d.ellipse([SIZE / 2 - rp, SIZE / 2 - rp, SIZE / 2 + rp, SIZE / 2 + rp], outline=(224, 224, 220))
    if pts is not None:
        keep = pts[(np.abs(pts[:, 0]) < RNG) & (np.abs(pts[:, 1]) < RNG) & (pts[:, 2] > -3.0)]
        xs = (SIZE / 2 - keep[:, 1] * SCALE).astype(np.int32)
        ys = (SIZE / 2 - keep[:, 0] * SCALE).astype(np.int32)
        arr = np.array(img)
        ok = (xs >= 0) & (xs < SIZE) & (ys >= 0) & (ys < SIZE)
        arr[ys[ok], xs[ok]] = (128, 128, 124)
        img = Image.fromarray(arr)
        d = ImageDraw.Draw(img)
    if both is None:
        for b in boxes:
            d.polygon(corners(b), outline=color_of(classes[b[0]]))
    else:
        for b in both[0]:
            d.polygon(corners(b), outline=(226, 75, 74))
        for b in both[1]:
            d.polygon(corners(b), outline=(24, 95, 165))
    d.polygon([to_px(1.2, 0), to_px(-0.8, 0.8), to_px(-0.8, -0.8)], outline=(0, 0, 0), fill=(0, 0, 0))
    d.text((8, 8), title, fill=(40, 40, 38), font=font(15))
    d.rectangle([0, 0, SIZE - 1, SIZE - 1], outline=(180, 180, 176))
    return img


def sheet(row, left, right, classes):
    a = panel(read_bin(left["lidar"]), left["boxes"], classes,
              "khung trai: %d khung bao" % len(left["boxes"]))
    b = panel(read_bin(right["lidar"]), right["boxes"], classes,
              "khung phai: %d khung bao" % len(right["boxes"]))
    c = panel(None, None, classes, "chong khung bao: trai do, phai xanh",
              both=(left["boxes"], right["boxes"]))
    out = Image.new("RGB", (SIZE * 3 + 24, SIZE + BAR), "white")
    for i, im in enumerate((a, b, c)):
        out.paste(im, (i * (SIZE + 12), 0))
    d = ImageDraw.Draw(out)
    line1 = "%s | ego di chuyen %.3f m, lech huong %.2f do | thuat toan gop: %s | lech so luong lop: %s" % (
        row["scene"], float(row["dist_m"]), float(row["dyaw_deg"]), row["grouped"], row["class_l1"])
    line2 = "trai %s... phai %s... | nguon nuScenes v1.0-trainval, CC BY-NC-SA 4.0" % (
        row["left_id"][:12], row["right_id"][:12])
    d.text((8, SIZE + 8), line1, fill=(40, 40, 38), font=font(15))
    d.text((8, SIZE + 30), line2, fill=(96, 96, 92), font=font(14))
    return out


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    with open(INDEX, encoding="utf-8") as fh:
        idx = json.load(fh)
    classes = idx["classes"]
    with open(sys.argv[1], encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    want = set()
    for r in rows:
        want.add(r["left_id"])
        want.add(r["right_id"])
    by_tok = {s["token"]: s for s in idx["samples"] if s["token"] in want}
    del idx
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    for i, r in enumerate(rows, 1):
        img = sheet(r, by_tok[r["left_id"]], by_tok[r["right_id"]], classes)
        name = "%02d_%s_%s.png" % (i, r.get("kind", "cap"), r["scene"])
        img.save(os.path.join(outdir, name))
        print("%s  (gop=%s, %.3f m, l1=%s)" % (name, r["grouped"], float(r["dist_m"]), r["class_l1"]), flush=True)
    print("da ve %d cap vao %s" % (len(rows), outdir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
