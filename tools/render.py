"""숏츠 렌더러 / Shorts renderer
사용법: python3 tools/render.py config.json out.mp4
가로 영상(16:9) 하나를 1080x1920 세로 숏츠로 만들어요:
제목 · 부제 · 영어+한글 자막 · 단어 카드 · 엔딩 카드 · 출처 표기."""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H = 1080, 1920
D = "build"; os.makedirs(D, exist_ok=True)
def _find_font_dir():
    """Noto Sans CJK 폰트 폴더 찾기 (환경변수 SHORTS_FONT_DIR 로 직접 지정 가능)"""
    cands = [os.environ.get("SHORTS_FONT_DIR", ""), "/usr/share/fonts/opentype/noto/",
             "/usr/share/fonts/noto-cjk/", os.path.expanduser("~/Library/Fonts/"),
             "/Library/Fonts/", "/opt/homebrew/share/fonts/", "C:/Windows/Fonts/"]
    for c in cands:
        if c and os.path.exists(os.path.join(c, "NotoSansCJK-Black.ttc")): return c
    sys.exit("Noto Sans CJK 폰트를 찾지 못했어요. README의 '설치' 부분을 보세요. "
             "(Font not found: install Noto Sans CJK or set SHORTS_FONT_DIR)")
FD = _find_font_dir()
def F(w, s): return ImageFont.truetype(os.path.join(FD, f"NotoSansCJK-{w}.ttc"), s, index=1)

BG = (11, 11, 15); PUR = (190, 150, 255); PINK = (255, 170, 210)
GRAY = (150, 150, 165); WHITE = (245, 245, 250); CARD = (26, 24, 36)
VID_Y = cfg.get('vid_y', 560); VID_H = cfg.get('vid_h', 581)
SUB_Y = VID_Y + VID_H + 24
HAS_EN = any(x.get('en') for x in cfg.get('subs', []))
CARD_Y = SUB_Y + (225 if HAS_EN else 160)
CX1 = W - 150  # 오른쪽 좋아요·댓글 버튼 자리 비우기

def ctext(d, y, txt, font, fill, x0=0, x1=W):
    w = d.textlength(txt, font=font); d.text(((x0 + x1 - w) / 2, y), txt, font=font, fill=fill)

def fit(d, txt, w, size, wt="Black"):
    while d.textlength(txt, font=F(wt, size)) > w and size > 20: size -= 2
    return F(wt, size)

# ---- base ----
base = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(base)
tag = cfg["tag"]; tf = F("Bold", 34); tw = d.textlength(tag, font=tf)
d.rounded_rectangle(((W - tw) / 2 - 28, 100, (W + tw) / 2 + 28, 158), 29, fill=PUR)
ctext(d, 105, tag, tf, BG)
for i, line in enumerate(cfg["title"]):
    ctext(d, 180 + i * 84, line, fit(d, line, W - 120, 70), WHITE)
ctext(d, 352, cfg["subtitle"], F("Medium", 30), GRAY)
pass
base.save(f"{D}/base.png")

LABEL = cfg.get("label", "IT 영어")
terms = [t for t in cfg["terms"] if not t.get("recap")]
N = len(terms)

def card(t, idx):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 50, CX1, CARD_Y, CARD_Y + 340
    d.rounded_rectangle((x0, y0, x1, y1), 32, fill=CARD + (255,), outline=(70, 60, 100), width=3)
    d.text((x0 + 36, y0 + 26), f"오늘의 {LABEL}  {idx + 1}/{N}", font=F("Bold", 28), fill=PINK)
    sp = min(24, int(300 / max(N, 1)))
    for k in range(N):
        cx = x1 - 36 - (N - 1 - k) * sp
        d.ellipse((cx - 6, y0 + 38, cx + 6, y0 + 50), fill=PUR if k <= idx else (60, 58, 75))
    d.text((x0 + 36, y0 + 70), t["en"], font=fit(d, t["en"], x1 - x0 - 72, 76), fill=PUR)
    d.text((x0 + 36, y0 + 168), f"[{t['pr']}]", font=F("Medium", 28), fill=GRAY)
    d.text((x0 + 36, y0 + 210), t["ko"], font=fit(d, t["ko"], x1 - x0 - 72, 44), fill=WHITE)
    ex = "→ " + t["ex"]
    d.text((x0 + 36, y0 + 276), ex, font=fit(d, ex, x1 - x0 - 72, 30, "Regular"), fill=(200, 200, 215))
    return im

def recap():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, x1, y0 = 60, W - 60, CARD_Y
    d.rounded_rectangle((x0, y0, x1, y0 + 400), 36, fill=CARD + (255,), outline=(70, 60, 100), width=3)
    d.text((x0 + 44, y0 + 34), "한 줄 정리", font=F("Bold", 30), fill=PINK)
    rows = [("Prototype", "바이브 코딩으로 빠르게 OK", (140, 230, 170)),
            ("Production", "Review + Understanding 필수", (255, 190, 120))]
    for i, (a, b, c) in enumerate(rows):
        y = y0 + 100 + i * 140
        d.rounded_rectangle((x0 + 44, y, x0 + 380, y + 100), 22, fill=c)
        ctext(d, y + 18, a, F("Black", 44), BG, x0 + 44, x0 + 380)
        d.text((x0 + 410, y + 24), b, font=fit(d, b, x1 - x0 - 450, 42, "Bold"), fill=WHITE)
    return im

def credit_layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((56, CARD_Y + 352), cfg["credit"], font=fit(d, cfg["credit"], CX1 - 60, 22, "Regular"), fill=(110, 110, 125))
    return im

def hook_layer():
    h = cfg["hook"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, VID_Y, W, VID_Y + VID_H), fill=(8, 8, 12, 200))
    lines = h["lines"]; top = h.get("top", "")
    y = VID_Y + VID_H / 2 - (len(lines) * 96 + (60 if top else 0)) / 2
    if top:
        ctext(d, y, top, F("Bold", 40), PINK); y += 64
    for i, l in enumerate(lines):
        col = (255, 226, 92) if i == len(lines) - 1 else WHITE
        f = fit(d, l, W - 100, 84)
        for dx in (-4, 0, 4):
            for dy in (-4, 0, 4):
                ctext(d, y + dy, l, f, (0, 0, 0), dx * 2, W + dx * 2)
        ctext(d, y, l, f, col); y += 96
    return im

def endcard():
    im = Image.new("RGBA", (W, H), (11, 11, 15, 255)); d = ImageDraw.Draw(im)
    ctext(d, 140, f"오늘 배운 {LABEL}", F("Black", 68), WHITE)
    ctext(d, 236, "저장해두고 복습하세요 📌".replace(" 📌", ""), F("Medium", 36), GRAY)
    one = len(terms) <= 9
    for i, t in enumerate(terms):
        col, row = (0, i) if one else (i // 9, i % 9)
        cw = (CX1 - 60) if one else 430
        x = (60 if one else 50 + col * 450); y = 330 + row * 118
        d.rounded_rectangle((x, y, x + cw, y + 106), 22, fill=CARD)
        d.text((x + 24, y + 10), t["en"], font=fit(d, t["en"], cw - 48, 38), fill=PUR)
        d.text((x + 24, y + 62), t["ko"], font=fit(d, t["ko"], cw - 48, 26, "Medium"), fill=WHITE)
    ctext(d, 330 + 9 * 118 + 20, cfg.get("next", ""), F("Bold", 36), PINK)
    return im

def sub(s):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if s.get("en"): ctext(d, SUB_Y, s["en"], fit(d, s["en"], W - 100, 34, "Medium"), GRAY)
    kf = F("Black", 56); txt = s["ko"]; lines = [txt]
    if "\n" in txt:
        lines = txt.split("\n")
        kf = F("Black", min(56, max(40, int(56 * (W - 110) / max(d.textlength(l, font=kf) for l in lines)))))
    elif d.textlength(txt, font=kf) > W - 110:
        mid = len(txt) // 2; sp = [i for i, ch in enumerate(txt) if ch == " "]
        cut = min(sp, key=lambda i: abs(i - mid)) if sp else mid
        lines = [txt[:cut].strip(), txt[cut:].strip()]
        kf = F("Black", min(56, max(40, int(56 * (W - 110) / max(d.textlength(l, font=kf) for l in lines)))))
    y0 = SUB_Y + (56 if s.get("en") else 30) + (0 if len(lines) == 2 else 30)
    for j, l in enumerate(lines):
        y = y0 + j * 74
        for dx in (-4, 0, 4):
            for dy in (-4, 0, 4):
                ctext(d, y + dy, l, kf, (0, 0, 0), dx * 2, W + dx * 2)
        ctext(d, y, l, kf, WHITE)
    return im

segs = cfg.get("segments") or [[cfg["start"], cfg["end"]]]
def tmap(x):  # source time -> output time
    acc = 0
    for a, b in segs:
        if a - 0.01 <= x <= b + 0.01: return acc + max(0, x - a)
        acc += b - a
    return None
if cfg.get("segments"):
    for k in ("terms", "subs"):
        for it in cfg[k]:
            for f in ("t", "s", "e"):
                if f in it: it[f] = round(tmap(it[f]), 3)
clip = sum(b - a for a, b in segs); total = clip + cfg["endcard"]
# pre-cut source into one clip
parts = []
for i, (a, b) in enumerate(segs):
    parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st={b-a-0.12:.3f}:d=0.12[a{i}]")
cat = "".join(f"[v{i}][a{i}]" for i in range(len(segs)))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cfg["src"], "-filter_complex",
    ";".join(parts) + f";{cat}concat=n={len(segs)}:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", f"{D}/cut.mp4"], check=True)
layers = []  # (png, start, end, fade)
starts = [t["t"] for t in cfg["terms"]] + [clip]
for i, t in enumerate(cfg["terms"]):
    p = f"{D}/term{i}.png"
    (recap() if t.get("recap") else card(t, i)).save(p)
    layers.append((p, t["t"], starts[i + 1], True))
for i, s in enumerate(cfg["subs"]):
    p = f"{D}/sub{i}.png"; sub(s).save(p); layers.append((p, s["s"], s["e"], False))
credit_layer().save(f"{D}/credit.png"); layers.insert(0, (f"{D}/credit.png", 0, clip, False))
endcard().save(f"{D}/end.png")
if cfg.get("hook"):
    hook_layer().save(f"{D}/hook.png"); layers.append((f"{D}/hook.png", 0, cfg["hook"].get("dur", 2.5), False))
layers.append((f"{D}/end.png", clip, total, True))

inputs = ["-loop", "1", "-framerate", "30", "-t", f"{total}", "-i", f"{D}/base.png", "-i", f"{D}/cut.mp4"]
vf = cfg.get("vf", "")
fc = [f"[1:v]{vf}scale=1080:-2,setsar=1,tpad=stop_mode=clone:stop_duration={cfg['endcard']}[v]",
      f"[0:v][v]overlay=0:{VID_Y}[c0]"]
cur = "c0"
for k, (p, a, b, fade) in enumerate(layers):
    n = k + 2; inputs += ["-loop", "1", "-framerate", "30", "-t", f"{b - a:.3f}", "-i", p]
    f = f"fade=t=in:st=0:d=0.25:alpha=1," if fade else ""
    fc.append(f"[{n}:v]format=rgba,{f}setpts=PTS+{a:.3f}/TB[l{k}]")
    fc.append(f"[{cur}][l{k}]overlay=0:0:eof_action=pass[c{k + 1}]"); cur = f"c{k + 1}"
fc.append(f"[{cur}]format=yuv420p[vo]")
fc.append(f"[1:a]apad=pad_dur={cfg['endcard']},afade=t=out:st={clip}:d={cfg['endcard']}[ao]")
cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(fc),
       "-map", "[vo]", "-map", "[ao]", "-t", f"{total}", "-r", "30",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
       "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True); print("ok", OUT, total)
