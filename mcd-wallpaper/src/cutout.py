"""从截图里抠出食物（GrabCut 去掉柜子背景），输出 256px 透明 PNG 和 Windows .ico。
用法: python3 cutout.py boxes.json 输出目录
boxes.json: {名字: [图片路径, [左, 上, 右, 下]]}，框要包住整个格子内壁。"""
import json, sys, os
import numpy as np, cv2
from PIL import Image

boxes = json.load(open(sys.argv[1])); out = sys.argv[2]
os.makedirs(out, exist_ok=True)
for name, (f, b) in boxes.items():
    im = Image.open(f).convert('RGB').crop(tuple(b))
    im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
    img = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    h, w = img.shape[:2]
    m = int(min(h, w) * 0.08)                       # 外圈当作确定背景（柜框、内壁）
    mask = np.zeros((h, w), np.uint8)
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(img, mask, (m, m, w - 2 * m, h - 2 * m), bgd, fgd, 8, cv2.GC_INIT_WITH_RECT)
    fg = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg)  # 去掉小碎块
    if n > 1:
        big = stats[1:, cv2.CC_STAT_AREA].max()
        fg = np.isin(lab, [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > big * 0.1]).astype(np.uint8) * 255
    fg = cv2.GaussianBlur(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), (5, 5), 0)
    rgba = im.copy(); rgba.putalpha(Image.fromarray(fg))
    rgba = rgba.crop(rgba.getchannel('A').point(lambda a: 255 if a > 20 else 0).getbbox())
    side = int(max(rgba.size) * 1.06)
    canvas = Image.new('RGBA', (side, side))
    canvas.paste(rgba, ((side - rgba.width) // 2, side - rgba.height - (side - max(rgba.size)) // 2))
    canvas = canvas.resize((256, 256), Image.LANCZOS)
    canvas.save(f'{out}/{name}.png')
    canvas.save(f'{out}/{name}.ico', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
