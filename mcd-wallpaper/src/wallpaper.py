"""生成「文件取餐柜」桌面壁纸 SVG（逻辑尺寸 1440x900，16:10）。"""
import sys

W, H = 1440, 900
COLS, ROWS = 6, 4
GX0, GX1 = 352, 1428          # 柜子网格左右边界
GY0 = 212                     # 第一排顶部
CELL_W = (GX1 - GX0) / COLS   # ≈179
CELL_H = 168                  # 每格高度（含底部标签条）
LABEL = 24                    # 标签条高度（放文件名）
FRAME = 7                     # 柜框粗细
VP = (W * 0.62, H * 0.42)     # 透视消失点
DEPTH = 0.66                  # 后墙缩放（越小越深）

def cubby(x, y, w, h):
    """返回一个黄色格子（带透视内壁）的 SVG 片段。"""
    ox, oy, ow, oh = x + FRAME, y + FRAME, w - 2 * FRAME, h - FRAME - LABEL
    cx, cy = ox + ow / 2, oy + oh / 2
    # 后墙：向消失点方向偏移并缩小
    bw, bh = ow * DEPTH, oh * DEPTH
    bcx = cx + (VP[0] - cx) * 0.09
    bcy = cy + (VP[1] - cy) * 0.09
    bcx = min(max(bcx, ox + bw / 2 + 6), ox + ow - bw / 2 - 6)
    bcy = min(max(bcy, oy + bh / 2 + 6), oy + oh - bh / 2 - 6)
    bx, by = bcx - bw / 2, bcy - bh / 2
    o = [(ox, oy), (ox + ow, oy), (ox + ow, oy + oh), (ox, oy + oh)]
    b = [(bx, by), (bx + bw, by), (bx + bw, by + bh), (bx, by + bh)]
    P = lambda pts: " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    s = []
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#frame)"/>')
    s.append(f'<polygon points="{P([o[0], o[1], b[1], b[0]])}" fill="url(#wallTop)"/>')
    s.append(f'<polygon points="{P([o[1], o[2], b[2], b[1]])}" fill="url(#wallR)"/>')
    s.append(f'<polygon points="{P([o[3], o[2], b[2], b[3]])}" fill="url(#wallBot)"/>')
    s.append(f'<polygon points="{P([o[0], o[3], b[3], b[0]])}" fill="url(#wallL)"/>')
    s.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="url(#back)"/>')
    # 内边缘高光 + 角线
    for (p, q) in zip(o, b):
        s.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#b98a00" stroke-opacity=".35" stroke-width="1"/>')
    s.append(f'<rect x="{ox}" y="{oy}" width="{ow}" height="{oh}" fill="none" stroke="#2a2a2a" stroke-width="2"/>')
    # 标签条
    s.append(f'<rect x="{x+FRAME}" y="{y+h-LABEL}" width="{w-2*FRAME}" height="{LABEL-2}" fill="#141414"/>')
    return "\n".join(s)

def arches():
    # 两个抛物线拱形组成的 M
    d = ("M 30 300 C 34 120, 70 70, 100 70 C 135 70, 152 150, 158 230 "
         "C 164 150, 181 70, 216 70 C 246 70, 282 120, 286 300")
    return f'''
    <g filter="url(#glow)">
      <path d="{d}" transform="translate(5,6)" fill="none" stroke="#8a5a00" stroke-width="40" stroke-linejoin="round"/>
      <path d="{d}" fill="none" stroke="url(#gold)" stroke-width="40" stroke-linejoin="round"/>
      <path d="{d}" fill="none" stroke="#fff3a0" stroke-opacity=".45" stroke-width="5" transform="translate(-8,-2)"/>
    </g>'''

def doors():
    s = ['<rect x="0" y="352" width="336" height="548" fill="#0b0b0b"/>']
    for x0 in (14, 176):
        s.append(f'<rect x="{x0}" y="378" width="150" height="500" fill="url(#glass)" stroke="#3a3a3a" stroke-width="8"/>')
        s.append(f'<rect x="{x0+10}" y="392" width="20" height="470" fill="#fff" opacity=".04"/>')
    # 竖拉手
    for hx in (148, 194):
        s.append(f'<rect x="{hx}" y="470" width="8" height="330" rx="4" fill="url(#steel)"/>')
        s.append(f'<rect x="{hx-6}" y="480" width="10" height="6" fill="#999"/><rect x="{hx-6}" y="784" width="10" height="6" fill="#999"/>')
    s.append('<rect x="0" y="878" width="336" height="22" fill="#1a1a1a"/>')
    return "\n".join(s)

def build():
    cells = []
    for r in range(ROWS):
        for c in range(COLS):
            x = GX0 + c * CELL_W
            y = GY0 + r * CELL_H
            cells.append(cubby(round(x, 1), y, round(CELL_W, 1), CELL_H))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" width="100%" height="100%">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141414"/><stop offset="1" stop-color="#050505"/></linearGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd23f"/><stop offset=".6" stop-color="#ffbc0d"/><stop offset="1" stop-color="#e59a00"/></linearGradient>
  <linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff3b30"/><stop offset=".5" stop-color="#db0007"/><stop offset="1" stop-color="#8f0005"/></linearGradient>
  <linearGradient id="back" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd84a"/><stop offset="1" stop-color="#f6c21c"/></linearGradient>
  <linearGradient id="wallTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c79400"/><stop offset="1" stop-color="#e8b30f"/></linearGradient>
  <linearGradient id="wallBot" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#f0c020"/><stop offset="1" stop-color="#ffe066"/></linearGradient>
  <linearGradient id="wallL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#d9a40a"/><stop offset="1" stop-color="#f2c21f"/></linearGradient>
  <linearGradient id="wallR" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#cf9a05"/><stop offset="1" stop-color="#eebd1b"/></linearGradient>
  <linearGradient id="frame" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2e2e2e"/><stop offset="1" stop-color="#121212"/></linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1e1a16"/><stop offset=".5" stop-color="#0d0c0b"/><stop offset="1" stop-color="#2a2016"/></linearGradient>
  <linearGradient id="steel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#777"/><stop offset=".5" stop-color="#eee"/><stop offset="1" stop-color="#666"/></linearGradient>
  <radialGradient id="spot" cx=".62" cy=".55" r=".6"><stop offset="0" stop-color="#ffcc33" stop-opacity=".10"/><stop offset="1" stop-color="#ffcc33" stop-opacity="0"/></radialGradient>
  <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="10" result="b"/><feFlood flood-color="#ffbc0d" flood-opacity=".25"/><feComposite in2="b" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#spot)"/>
{doors()}
<rect x="0" y="318" width="340" height="30" fill="url(#red)"/>
<rect x="0" y="346" width="340" height="6" fill="#3a0002"/>
{arches()}
<g font-family="Inter, 'Inter Display', sans-serif" text-anchor="end">
  <text x="1402" y="128" font-size="66" font-weight="900" fill="#fff" letter-spacing="-3.5">McDonald’s</text>
  <text x="1400" y="186" font-size="44" font-family="'WenQuanYi Zen Hei', sans-serif" fill="#fff" stroke="#fff" stroke-width="1.6" letter-spacing="2">文件取餐柜</text>
</g>
<rect x="{GX0-6}" y="{GY0-6}" width="{GX1-GX0+12}" height="{ROWS*CELL_H+12}" fill="#0a0a0a"/>
{chr(10).join(cells)}
</svg>'''

if __name__ == "__main__":
    sys.stdout.write(build())
