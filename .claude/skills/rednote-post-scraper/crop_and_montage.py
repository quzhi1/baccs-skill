#!/usr/bin/env python3
"""从 rednote 组图 slide 里裁出媒体带 + 生成拼版供核对。需要 Pillow。

用法（在图片所在目录运行，或传 --dir）：

  # 1) 裁剪：传一个 JSON，key=源文件, value=[[裁名, y0, y1], ...]（全宽裁，x=0..宽）
  python crop_and_montage.py crop '{"img02.webp":[["img02_a",455,835],["img02_b",890,1180]]}'

  # 2) 拼版：把若干图缩略拼成一张 PNG，Read 它来核对裁切边界
  python crop_and_montage.py montage out.png img01.webp img02_a.webp img02_b.webp ...

  # 3) 查尺寸
  python crop_and_montage.py size img*.webp

纯图页（漫画/插画）不要裁，整张保留。裁完把整张原图 mv 到 _source_slides/ 归档。
"""
import sys, os, json, math, glob
from PIL import Image, ImageDraw


def cmd_size(files):
    for f in files:
        print(os.path.basename(f), Image.open(f).size)


def cmd_crop(spec):
    for src, bands in json.loads(spec).items():
        im = Image.open(src).convert("RGB")
        w = im.width
        for name, y0, y1 in bands:
            im.crop((0, int(y0), w, int(y1))).save(name + ".webp", "WEBP", quality=88)
            print("cropped", name + ".webp")


def cmd_montage(out, files, cols=3, thumb_w=320):
    ths = []
    for n in files:
        t = Image.open(n).convert("RGB")
        h = int(t.height * thumb_w / t.width)
        t = t.resize((thumb_w, h))
        lbl = Image.new("RGB", (thumb_w, h + 24), (255, 255, 220))
        lbl.paste(t, (0, 24))
        ImageDraw.Draw(lbl).text((5, 6), n, fill="red")
        ths.append(lbl)
    rows = math.ceil(len(ths) / cols)
    cw = thumb_w + 12
    rh = [max((t.height for t in ths[r * cols:(r + 1) * cols]), default=0) for r in range(rows)]
    M = Image.new("RGB", (cw * cols + 12, sum(rh) + 12 * (rows + 1)), "white")
    y = 12
    for r in range(rows):
        x = 12
        for t in ths[r * cols:(r + 1) * cols]:
            M.paste(t, (x, y)); x += cw
        y += rh[r] + 12
    M.save(out)
    print("saved", out, M.size)


if __name__ == "__main__":
    a = sys.argv
    if len(a) < 2:
        print(__doc__); sys.exit(1)
    if a[1] == "size":
        cmd_size(a[2:] if a[2:] else sorted(glob.glob("img*.webp")))
    elif a[1] == "crop":
        cmd_crop(a[2])
    elif a[1] == "montage":
        cmd_montage(a[2], a[3:])
    else:
        print(__doc__); sys.exit(1)
