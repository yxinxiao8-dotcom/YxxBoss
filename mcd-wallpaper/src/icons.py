"""原创食物插画图标（512x512 透明底），用作文件夹图标。"""
import os
PAPER = '<path d="M70 360 L256 300 L442 360 L256 440 Z" fill="#fff" stroke="#ddd" stroke-width="3"/><path d="M110 372 L256 326 L402 372" fill="none" stroke="#ffc72c" stroke-width="10" opacity=".7"/>'
SH = '<ellipse cx="256" cy="420" rx="170" ry="26" fill="#000" opacity=".18"/>'
def bun_top(y, h=90, w=150):
    return (f'<path d="M{256-w} {y} C{256-w} {y-h*1.3},{256+w} {y-h*1.3},{256+w} {y} Z" fill="url(#bun)"/>'
            + "".join(f'<ellipse cx="{256+dx}" cy="{y-h*0.55+dy}" rx="7" ry="4" fill="#fff6d8"/>' for dx,dy in [(-60,0),(-20,-18),(30,-8),(70,4),(0,10),(-90,22),(100,24),(45,-30)]))
def layer(y, color, h=18, w=160, wavy=False):
    if wavy:
        pts=" ".join(f"{256-w+i*20},{y+(10 if i%2 else -4)}" for i in range(int(w*2/20)+1))
        return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{h}" stroke-linejoin="round" stroke-linecap="round"/>'
    return f'<rect x="{256-w}" y="{y-h/2}" width="{2*w}" height="{h}" rx="{h/2}" fill="{color}"/>'
def bun_bot(y, w=148): return f'<path d="M{256-w} {y} L{256+w} {y} C{256+w} {y+40},{256-w} {y+40},{256-w} {y} Z" fill="url(#bun2)"/>'
PATTY='#5a2e14'; CHEESE='#ffcf33'; LETTUCE='#62b83a'
DEFS='''<defs><linearGradient id="bun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2a447"/><stop offset="1" stop-color="#c46a1c"/></linearGradient>
<linearGradient id="bun2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9a456"/><stop offset="1" stop-color="#b8681f"/></linearGradient>
<linearGradient id="fry" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffd84d"/><stop offset="1" stop-color="#f0b21c"/></linearGradient>
<linearGradient id="crisp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3b860"/><stop offset="1" stop-color="#b8661c"/></linearGradient>
<linearGradient id="box" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e8261c"/><stop offset="1" stop-color="#a50d08"/></linearGradient>
<linearGradient id="kraft" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#c79a63"/><stop offset="1" stop-color="#9c7444"/></linearGradient></defs>'''
icons = {
 "double-burger": SH+PAPER+bun_bot(345)+layer(335,PATTY,26)+layer(318,CHEESE,10,165)+layer(300,LETTUCE,12,158,True)+layer(285,PATTY,26)+layer(268,CHEESE,10,165)+layer(252,LETTUCE,12,158,True)+bun_top(245),
 "cheeseburger": SH+PAPER+bun_bot(340)+layer(325,PATTY,30)+'<path d="M96 300 L416 300 L380 330 L320 312 L250 338 L170 312 L120 326 Z" fill="#ffcf33"/>'+bun_top(298,85),
 "chicken-burger": SH+PAPER+bun_bot(345)+'<rect x="92" y="300" width="328" height="40" rx="18" fill="url(#crisp)"/>'+layer(292,"#fff6e0",10,150)+layer(280,LETTUCE,12,156,True)+bun_top(272,85),
 "fries": SH+"".join(f'<rect x="{x}" y="{y}" width="26" height="220" rx="5" fill="url(#fry)" transform="rotate({r} {x+13} {y+110})"/>' for x,y,r in [(170,90,-10),(205,70,-4),(240,60,2),(275,72,7),(310,95,12),(190,110,-1),(258,100,4)])+'<path d="M150 230 L362 230 L340 420 L172 420 Z" fill="url(#box)"/><path d="M150 230 Q256 290 362 230" fill="#c51a12"/><path d="M215 300 L297 300" stroke="#ffc72c" stroke-width="10" stroke-linecap="round"/>',
 "cone": '<ellipse cx="256" cy="470" rx="60" ry="12" fill="#000" opacity=".15"/><path d="M196 250 L316 250 L262 465 L250 465 Z" fill="#e9b46a"/>'+"".join(f'<line x1="{196+i*24}" y1="250" x2="{256+i*1}" y2="460" stroke="#c48a3c" stroke-width="3"/>' for i in range(6))+'<path d="M180 255 C170 200 210 190 220 185 C200 150 240 120 256 118 C250 90 265 70 262 50 C300 80 300 110 290 125 C320 135 330 170 300 190 C335 200 345 240 330 258 Z" fill="#fbf8f0" stroke="#e5ded0" stroke-width="4"/>',
 "nuggets": SH+PAPER+"".join(f'<path d="M{x-50} {y} C{x-55} {y-40},{x-10} {y-50},{x+20} {y-40} C{x+60} {y-30},{x+55} {y+20},{x+20} {y+25} C{x-20} {y+35},{x-45} {y+25},{x-50} {y} Z" fill="url(#crisp)"/>' for x,y in [(170,330),(260,315),(345,335),(215,365),(305,370)])+'<rect x="370" y="270" width="80" height="50" rx="8" fill="#b3261e"/>',
 "drumstick": SH+PAPER+'<path d="M140 250 C120 330 230 380 290 330 L360 300 L330 250 L290 250 C260 170 160 180 140 250 Z" fill="url(#crisp)"/><rect x="330" y="265" width="70" height="22" rx="10" fill="#f4ead8" transform="rotate(-20 365 276)"/><circle cx="402" cy="252" r="16" fill="#f4ead8"/><circle cx="410" cy="275" r="16" fill="#f4ead8"/>',
 "wings": SH+PAPER+'<path d="M120 300 C110 240 200 220 240 260 C260 290 230 330 190 335 C160 340 125 330 120 300 Z" fill="url(#crisp)"/><path d="M250 280 C260 200 380 200 390 260 C400 320 330 345 290 335 C260 328 248 305 250 280 Z" fill="url(#crisp)"/>',
 "pie": SH+PAPER+'<rect x="130" y="250" width="250" height="95" rx="22" fill="#e3a14a" transform="rotate(-8 255 297)"/>'+"".join(f'<line x1="{x}" y1="270" x2="{x+14}" y2="330" stroke="#b86a1e" stroke-width="7" stroke-linecap="round" transform="rotate(-8 255 297)"/>' for x in (180,230,280,330)),
 "bag": '<ellipse cx="256" cy="472" rx="140" ry="18" fill="#000" opacity=".2"/><path d="M130 130 L382 130 L396 470 L116 470 Z" fill="url(#kraft)"/><path d="M130 130 L150 100 L170 130 L190 100 L210 130 L230 100 L250 130 L270 100 L290 130 L310 100 L330 130 L350 100 L370 130 L382 130" fill="#b4895a"/><rect x="116" y="430" width="280" height="40" fill="#d1271c"/><circle cx="256" cy="290" r="62" fill="#ffc72c"/><path d="M226 290 l20 20 l40 -44" fill="none" stroke="#7a5a2e" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>',
}
os.makedirs("src/icons", exist_ok=True)
for k,v in icons.items():
    open(f"src/icons/{k}.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">{DEFS}{v}</svg>')
print(" ".join(icons))
