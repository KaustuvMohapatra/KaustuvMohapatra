"""ARRAKIS — Unified Seamless Pixel-Art Profile Generator (v6.1 — Ghost-Free).

Transforms the user's supplied cinematic Dune reference (media_1797930812207_8fbf35ab.jpg)
into a crisp, unified, continuous 2x pixel-art Arrakis landscape (416px native -> 832px):
  - Preserves the iconic pixel-art scenic anchors:
      1. Full sunrise hero: pale sun, imperial ziggurat, ornithopter & cloaked traveller
      2. Visight sunlit industrial desert fortress with parabolic dish (left ridge)
      3. Mentat glowing twilight sunset ridge & orbital arc (left horizon)
      4. Calm deep-night desert crescent moon (right sky; bottom glowing outpost removed!)
  - 100% opaque gradient-matched sky/atmosphere fills erase ALL old baked-in text,
    cards, pills, sector numbers, and "Founder of Visight" — ZERO ghosting!
  - ONE shared 64-colour hue-shifted palette with subtle 4x4 Bayer ordered dithering
    across the entire continuous vertical world (seamless edge-to-edge slices!).
"""
from pathlib import Path
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "arrakis"
REF_PATH = Path(
    r"C:\Users\kaust\.gemini\antigravity\brain\d7e72b7f-ea2d-4eae-a515-7e31b765c0ed"
    r"\.user_uploaded\media_1797930812207_8fbf35ab.jpg"
)
FONT_DIR = Path("C:/Windows/Fonts")

NW = 416
S = 2
W = NW * S

BAYER4 = np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5],
], dtype=np.float32) / 16.0 - 0.5


def hx(s, a=255):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


_FM = {
    "sans": "GOTHIC.TTF",
    "sansb": "GOTHICB.TTF",
    "mono": "consola.ttf",
    "monob": "consolab.ttf",
    "serif": "pala.ttf",
}
_FC = {}


def fnt(k, sz):
    key = (k, sz)
    if key not in _FC:
        _FC[key] = ImageFont.truetype(str(FONT_DIR / _FM[k]), sz)
    return _FC[key]


def spaced_text(draw, x, y, txt, font, fill, anchor="ls", spacing=2.0, shadow=None):
    widths = [font.getlength(ch) for ch in txt]
    total = sum(widths) + spacing * max(0, len(txt) - 1)
    cx = x - (total / 2 if anchor[0] == "m" else total if anchor[0] == "r" else 0)
    for ch, wdt in zip(txt, widths):
        if shadow:
            draw.text((cx + 2, y + 2), ch, font=font, fill=shadow, anchor="l" + anchor[1])
        draw.text((cx, y), ch, font=font, fill=fill, anchor="l" + anchor[1])
        cx += wdt + spacing
    return total


def bayer_pixelate(pil_rgb, nw, nh, palette_colors=64, dither_strength=12.0):
    small = pil_rgb.resize((nw, nh), Image.LANCZOS).convert("RGB")
    arr = np.array(small, dtype=np.float32)
    b = np.tile(BAYER4, (math.ceil(nh / 4), math.ceil(nw / 4)))[:nh, :nw, None]
    arr = np.clip(arr + b * dither_strength, 0, 255).astype(np.uint8)
    q = Image.fromarray(arr, mode="RGB").quantize(
        colors=palette_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    return q.convert("RGB")


def upscale_2x(pil_im):
    return pil_im.resize((pil_im.width * S, pil_im.height * S), Image.NEAREST)


def fill_vertical_gradient(arr, y0, y1, x0, x1, top_rgb, bot_rgb):
    bh = y1 - y0
    t = np.linspace(0, 1, bh, dtype=np.float32)[:, None, None]
    c0 = np.array(top_rgb, dtype=np.float32)[None, None, :]
    c1 = np.array(bot_rgb, dtype=np.float32)[None, None, :]
    arr[y0:y1, x0:x1] = c0 * (1 - t) + c1 * t


def add_dune_wave(arr, y0, y1, x0, x1, base_y_frac, amp, freq, phase, color_rgb, rim_rgb=None):
    """Paint a clean sweeping dune silhouette into the continuous canvas."""
    bw = x1 - x0
    xs = np.linspace(0, 1, bw, dtype=np.float32)
    ys = np.clip((base_y_frac + amp * np.sin(xs * freq * 2 * math.pi + phase)) * (y1 - y0) + y0, y0, y1 - 1).astype(int)
    col = np.array(color_rgb, dtype=np.float32)
    rim = np.array(rim_rgb, dtype=np.float32) if rim_rgb else None
    for i, y_crest in enumerate(ys):
        arr[y_crest:y1, x0 + i] = col
        if rim is not None and y_crest > y0:
            arr[y_crest, x0 + i] = rim


def blend_edge_mask(dst, src, mask_2d):
    m = mask_2d[:, :, None]
    return dst * (1 - m) + src * m


def build_master_pixel_canvas():
    """Build a 100% ghost-free continuous pixel-art Arrakis world (416 x 612 native)
    keeping ONLY clean scenic anchors from the user's reference JPG."""
    H = 612
    with Image.open(REF_PATH) as ref:
        ref = ImageEnhance.Color(ref.convert("RGB")).enhance(1.06)
        raw = np.array(ref.resize((NW, 624), Image.LANCZOS), dtype=np.float32)

    # Start with a clean, silky continuous One-Day-on-Arrakis atmospheric gradient
    # matching the EXACT color script of the user's reference JPG!
    canvas = np.zeros((H, NW, 3), dtype=np.float32)
    stops = [
        (0,   (218, 198, 174)),   # dawn pale sand
        (95,  (210, 172, 134)),   # sunrise warm cream-ochre
        (118, (48,  34,  26)),    # foreground dark ridge band (seamless behind nav!)
        (196, (66,  44,  30)),    # morning dossier desert
        (286, (94,  58,  36)),    # sunlit Visight copper-amber
        (366, (68,  38,  26)),    # warm burnt afternoon archives
        (444, (44,  28,  34)),    # approaching sunset dusk plum
        (532, (20,  22,  36)),    # twilight blue-hour
        (612, (9,   13,  22)),    # serene midnight desert
    ]
    for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
        fill_vertical_gradient(canvas, y0, y1, 0, NW, c0, c1)

    # --- ANCHOR 1: Hero sunrise sky, pale sun, ornithopter, ziggurat citadel & cloaked traveller ---
    # Extract ONLY clean right-half + lower dunes of the reference hero (rows 0..108).
    # Mask out the left text region (x: 0..172, y: 0..84) and top-right "SECTOR 00" strip (x: 295..416, y: 0..20)
    # smoothly into clean dawn sky colour!
    hero_src = raw[0:110, 0:NW].copy()
    # Sample clean pale sky color from x=165..185 (between old title and ornithopter)
    clean_sky_col = np.median(hero_src[10:45, 148:165], axis=(0, 1))
    clean_mid_col = np.median(hero_src[45:72, 150:170], axis=(0, 1))

    # Build clean sky gradient for erasing left baked-in text (includes trailing 'A' cleanly)
    fill_left = np.zeros((88, 178, 3), dtype=np.float32)
    t_l = np.linspace(0, 1, 88, dtype=np.float32)[:, None, None]
    fill_left[:] = clean_sky_col * (1 - t_l) + clean_mid_col * t_l
    fx = np.clip((178 - np.arange(178)) / 20.0, 0, 1)[None, :]
    fy = np.clip((88 - np.arange(88)) / 14.0, 0, 1)[:, None]
    m_left = np.minimum(fx, fy)
    hero_src[0:88, 0:178] = blend_edge_mask(hero_src[0:88, 0:178], fill_left, m_left)

    # Clean top-right "SECTOR 00 // AWAKENING" strip cleanly with sky matched from right edge
    clean_tr = np.median(hero_src[18:30, 310:390], axis=(0, 1))
    m_tr = np.clip((20 - np.arange(20)) / 6.0, 0, 1)[:, None] * np.clip((np.arange(136)) / 18.0, 0, 1)[None, :]
    hero_src[0:20, 280:416] = blend_edge_mask(hero_src[0:20, 280:416], clean_tr, m_tr)

    # Clean tiny "LAT 38.8..." strip right above the foreground ridge (y:78..94, x:0..160)
    clean_low = np.median(hero_src[76:84, 155:195], axis=(0, 1))
    m_low = np.clip((155 - np.arange(155)) / 18.0, 0, 1)[None, :] * np.clip(1 - np.abs(np.arange(18) - 9) / 9.0, 0, 1)[:, None]
    hero_src[78:96, 0:155] = blend_edge_mask(hero_src[78:96, 0:155], clean_low, m_low)

    # Feather hero bottom ridge cleanly into the continuous morning canvas (rows 96..110)
    m_hero = np.ones((110, NW), dtype=np.float32)
    m_hero[98:110, :] = np.linspace(1, 0, 12)[:, None]
    canvas[0:110, :] = blend_edge_mask(canvas[0:110, :], hero_src, m_hero)

    # Subtle continuous sweeping dunes across Dossier & Archives so it feels alive & unified (ZERO flat emptiness!)
    add_dune_wave(canvas, 118, 198, 0, NW, 0.72, 0.14, 1.3, 0.8, (54, 38, 28), (104, 74, 48))
    add_dune_wave(canvas, 118, 198, 0, NW, 0.88, 0.08, 1.8, 2.2, (38, 26, 20), None)

    # --- ANCHOR 2: Visight sunlit industrial desert outpost (below baked-in label!) ---
    vis_src = raw[234:286, 0:152].copy()
    vy = np.minimum(np.clip(np.arange(52) / 10.0, 0, 1), np.clip((51 - np.arange(52)) / 10.0, 0, 1))[:, None]
    vx = np.clip((152 - np.arange(152)) / 28.0, 0, 1)[None, :]
    canvas[232:284, 0:152] = blend_edge_mask(canvas[232:284, 0:152], vis_src, np.minimum(vy, vx))
    # Subtle matching sunlit dune ridge extending rightward from the outpost!
    add_dune_wave(canvas, 214, 294, 0, NW, 0.82, 0.08, 1.1, 1.4, (44, 28, 20), (118, 76, 46))

    # --- Continuous warm burnt-copper desert ridges behind The Archives (rows 294..444) ---
    add_dune_wave(canvas, 294, 444, 0, NW, 0.42, 0.06, 1.2, 0.3, (56, 32, 22), (106, 62, 38))
    add_dune_wave(canvas, 294, 444, 0, NW, 0.78, 0.08, 1.4, 2.0, (38, 22, 18), (82, 46, 30))

    # --- ANCHOR 3: Mentat glowing twilight sunset ridge & orbital arc (below baked-in label!) ---
    men_src = raw[472:534, 0:146].copy()
    my = np.minimum(np.clip(np.arange(62) / 10.0, 0, 1), np.clip((61 - np.arange(62)) / 10.0, 0, 1))[:, None]
    mx = np.clip((146 - np.arange(146)) / 26.0, 0, 1)[None, :]
    canvas[466:528, 0:146] = blend_edge_mask(canvas[466:528, 0:146], men_src, np.minimum(my, mx))
    add_dune_wave(canvas, 448, 534, 0, NW, 0.84, 0.09, 1.3, 1.9, (18, 18, 30), (62, 46, 56))

    # --- ANCHOR 4: Transmission serene starry night & crescent moon (right sky ONLY, NO bottom light!) ---
    moon_src = raw[548:612, 328:NW].copy()
    ny = np.clip(np.arange(64) / 10.0, 0, 1)[:, None]
    nx = np.clip(np.arange(88) / 22.0, 0, 1)[None, :]
    canvas[540:604, 328:NW] = blend_edge_mask(canvas[540:604, 328:NW], moon_src, np.minimum(ny, nx))
    add_dune_wave(canvas, 532, 612, 0, NW, 0.78, 0.10, 1.1, 0.5, (10, 14, 24), (36, 48, 66))

    # Convert ENTIRE continuous world through ONE shared 64-colour Bayer ordered-dither pass!
    return bayer_pixelate(
        Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB"),
        NW, H, palette_colors=64, dither_strength=11.0,
    )


def pixelate_project_art(path_str, nw, nh, palette_colors=32, centering=(0.5, 0.55)):
    with Image.open(path_str) as src:
        fitted = ImageOps.fit(src.convert("RGB"), (nw, nh), Image.LANCZOS, centering=centering)
    fitted = ImageEnhance.Contrast(fitted).enhance(1.08)
    warm = Image.new("RGB", (nw, nh), (190, 132, 88))
    return bayer_pixelate(Image.blend(fitted, warm, 0.08), nw, nh, palette_colors=palette_colors, dither_strength=8.0)


def build_nav_strip(master):
    """Crisp, minimal etched pixel-art navigation buttons seamlessly embedded in the ridge band."""
    nav_dir = OUT / "nav"
    nav_dir.mkdir(parents=True, exist_ok=True)
    glyphs = {
        "visight":  ["#.....#", "#.....#", ".#...#.", ".#...#.", "..#.#..", "..#.#..", "...#..."],
        "portfolio":["#######", "#.....#", "#.###.#", "#.....#", "#.###.#", "#.....#", "#######"],
        "play":     ["#......", "###....", "#####..", "#######", "#####..", "###....", "#......"],
        "github":   [".#####.", "#.#.#.#", "#.....#", "#.#.#.#", ".##.##.", "..#.#..", ".#####."],
        "linkedin": ["#..##..", "...#.#.", "#..#.#.", "#..#.#.", "#..#.#.", "#..#.#.", "#..#.#."],
        "signal":   ["...#...", ".#.#.#.", "#..#..#", "#..#..#", "#..#..#", ".#.#.#.", "...#..."],
    }
    buttons = [
        ("visight", "VISIGHT", True),
        ("portfolio", "PORTFOLIO", False),
        ("play", "PLAY", False),
        ("github", "GITHUB", False),
        ("linkedin", "LINKEDIN", False),
        ("signal", "SIGNAL", True),
    ]
    for slug, label, is_blue in buttons:
        nw, nh = 66, 17
        cv = Image.new("RGBA", (nw, nh), hx("#17120F", 240))
        px = cv.load()
        edge = hx("#64B7D5") if is_blue else hx("#C6A46C")
        dim = hx("#2D5F74") if is_blue else hx("#6E583C")
        # crisp chamfered pixel outline
        for x in range(2, nw - 2):
            px[x, 0] = dim
            px[x, nh - 1] = dim
        for y in range(2, nh - 2):
            px[0, y] = dim
            px[nw - 1, y] = dim
        px[1, 1] = edge; px[nw - 2, 1] = edge; px[1, nh - 2] = edge; px[nw - 2, nh - 2] = edge
        for x in range(4, 15):
            px[x, 0] = edge
        for gy, row in enumerate(glyphs[slug]):
            for gx, ch in enumerate(row):
                if ch == "#":
                    px[6 + gx, 5 + gy] = edge
        up = upscale_2x(cv)
        dr = ImageDraw.Draw(up)
        spaced_text(dr, 34, 21, label, fnt("monob", 13), hx("#F2E8D8"), anchor="ls", spacing=1.1)
        up.save(nav_dir / f"{slug}.png", optimize=True)


def build_hero(master):
    hero_dir = OUT / "hero"
    hero_dir.mkdir(parents=True, exist_ok=True)
    nh = 112
    base_nat = master.crop((0, 0, NW, nh))
    frames = []
    for f in range(8):
        nat = base_nat.copy().convert("RGBA")
        px = nat.load()
        # Calm windblown pixel sand streaks
        for i in range(6):
            sx = (i * 71 + f * 6) % (NW - 14)
            sy = 72 + (i * 7) % 30
            for dx in range(6):
                if sx + dx < NW:
                    px[sx + dx, sy] = hx("#E8D2B0", 110)
        up = upscale_2x(nat).convert("RGBA")
        dr = ImageDraw.Draw(up, "RGBA")
        # Clean Dune typography — NO Sector 00, NO Founder of Visight!
        spaced_text(dr, 30, 32, "ARRAKIS  //  PERSONAL DOSSIER", fnt("mono", 12), hx("#3A2616"), spacing=2.3)
        spaced_text(dr, 28, 94, "KAUSTUV", fnt("sansb", 60), hx("#140E0A"), spacing=9.0)
        spaced_text(dr, 28, 144, "MOHAPATRA", fnt("sansb", 40), hx("#140E0A"), spacing=6.5)
        dr.line([(30, 160), (340, 160)], fill=hx("#3A2616", 190), width=2)
        spaced_text(dr, 30, 182, "GAME DEVELOPER  /  AI ENGINEER", fnt("sansb", 13), hx("#24160E"), spacing=2.3)
        frames.append(up.convert("RGB"))

    frames[0].save(hero_dir / "hero-static.png", optimize=True)
    frames[0].save(hero_dir / "hero-animated.gif", save_all=True, append_images=frames[1:],
                   duration=220, loop=0, optimize=True)


def build_dossier(master):
    nat = master.crop((0, 112, NW, 198))
    up = upscale_2x(nat).convert("RGBA")
    dr = ImageDraw.Draw(up, "RGBA")
    spaced_text(dr, 32, 32, "//  THE DOSSIER", fnt("sansb", 15), hx("#EEE5D3"), spacing=3.5)
    dr.line([(32, 40), (122, 40)], fill=hx("#C6A46C"), width=2)

    dr.text((32, 68), "Building interactive worlds, autonomous simulations,", font=fnt("serif", 18), fill=hx("#EEE5D3"))
    dr.text((32, 94), "and applied AI systems across games and web platforms.", font=fnt("serif", 18), fill=hx("#DBC5A1"))

    dr.line([(496, 54), (496, 134)], fill=hx("#C6A46C", 130), width=1)
    spaced_text(dr, 518, 70, "ACADEMIC ORIGIN", fnt("mono", 11), hx("#C6A46C"), spacing=1.8)
    dr.text((518, 78), "VIT Vellore · Computer Science (2023–2027)", font=fnt("sans", 13), fill=hx("#EEE5D3"))
    spaced_text(dr, 518, 114, "CERTIFICATIONS", fnt("mono", 11), hx("#C6A46C"), spacing=1.8)
    dr.text((518, 122), "NUS Applied ML & Gen AI · IBM Data Science", font=fnt("sans", 12), fill=hx("#EEE5D3"))
    up.convert("RGB").save(OUT / "dossier.png", optimize=True)


def build_visight(master):
    nat = master.crop((0, 198, NW, 290))
    frames = []
    for f in range(8):
        up = upscale_2x(nat).convert("RGBA")
        dr = ImageDraw.Draw(up, "RGBA")
        spaced_text(dr, 32, 26, "//  VISIGHT", fnt("sansb", 15), hx("#EEE5D3"), spacing=3.5)
        dr.line([(32, 34), (104, 34)], fill=hx("#64B7D5"), width=2)

        # Clean open Visight identity directly integrated onto the unified desert sky!
        spaced_text(dr, 318, 82, "VISIGHT", fnt("sansb", 46), hx("#F4ECE0"), spacing=12.0, shadow=hx("#100B08", 160))
        dr.line([(318, 94), (568, 94)], fill=hx("#64B7D5", 220), width=2)
        dr.text((318, 102), "Where technology comes to play.", font=fnt("serif", 17), fill=hx("#64B7D5"))
        dr.text((318, 130), "Multiplayer games, simulations & browser-ready experiments.", font=fnt("sans", 13), fill=hx("#E6D6BC"))
        cta = hx("#A8E2FF") if f % 4 < 2 else hx("#64B7D5")
        spaced_text(dr, 318, 160, "VISIGHT.VERCEL.APP  >", fnt("monob", 12), cta, spacing=2.0)

        # Minimal crisp radar reticle right side
        cx, cy = 748, 88
        dr.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), outline=hx("#64B7D5", 130), width=1)
        dr.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), outline=hx("#64B7D5", 95), width=1)
        dr.line([(cx - 48, cy), (cx + 48, cy)], fill=hx("#C6A46C", 85), width=1)
        dr.line([(cx, cy - 48), (cx, cy + 48)], fill=hx("#C6A46C", 85), width=1)
        ang = f * (2 * math.pi / 8)
        bx, by = int(cx + 38 * math.cos(ang)), int(cy + 38 * math.sin(ang))
        dr.line([(cx, cy), (bx, by)], fill=hx("#64B7D5", 215), width=2)
        dr.rectangle((bx - 3, by - 3, bx + 3, by + 3), fill=hx("#EEE5D3"))
        dr.rectangle((cx - 3, cy - 3, cx + 3, cy + 3), fill=hx("#64B7D5"))
        frames.append(up.convert("RGB"))

    frames[0].save(OUT / "visight-static.png", optimize=True)
    frames[0].save(OUT / "visight-animated.gif", save_all=True, append_images=frames[1:],
                   duration=220, loop=0, optimize=True)


def _draw_dune_emblem(cv, ox, oy, kind, acc_hex):
    """Draw a crisp original 18x18 Dune-inspired geometric pixel emblem (no anti-aliasing)."""
    g = hx("#C6A46C")
    gd = hx("#6E583C")
    b = hx("#EEE5D3")
    a = hx(acc_hex)
    px = cv.load()

    def dot(x, y, c):
        if 0 <= ox + x < cv.width and 0 <= oy + y < cv.height:
            px[ox + x, oy + y] = c

    # Outer etched diamond-cornered frame shared across all 6 emblems
    for i in range(4, 14):
        dot(i, 0, gd); dot(i, 17, gd)
        dot(0, i, gd); dot(17, i, gd)
    for d in range(4):
        dot(3 - d, d, g); dot(14 + d, d, g)
        dot(3 - d, 17 - d, g); dot(14 + d, 17 - d, g)

    if kind == "patch-notes":
        # Interlocking update chevrons / imperial rule-change glyph
        for i in range(5):
            dot(5 + i, 5 + i, a); dot(5 + i, 12 - i, a)
            dot(9 + i, 5 + i, b); dot(9 + i, 12 - i, g)
        dot(8, 8, a); dot(8, 9, a)
    elif kind == "arena-survivor":
        # Orbital survival ring with core & crossed blade tips
        for deg in range(0, 360, 20):
            r = math.radians(deg)
            dot(round(8.5 + 5.2 * math.cos(r)), round(8.5 + 5.2 * math.sin(r)), g)
        for i in range(-3, 4):
            dot(8 + i, 8 + i, b); dot(9 + i, 8 - i, b)
        dot(8, 8, a); dot(9, 8, a); dot(8, 9, a); dot(9, 9, a)
    elif kind == "cybercitysim":
        # Stepped brutalist citadel / city grid blocks + hazard ring
        for x in range(4, 14):
            dot(x, 13, gd)
        for y in range(9, 13):
            dot(5, y, g); dot(6, y, g)
            dot(11, y, g); dot(12, y, g)
        for y in range(5, 13):
            dot(8, y, b); dot(9, y, b)
        dot(8, 4, a); dot(9, 4, a)
        dot(5, 8, a); dot(12, 8, a)
    elif kind == "moon-garden":
        # Arrakis crescent moon over stepped desert bloom diamond
        for y in range(3, 12):
            for x in range(4, 14):
                d1 = math.hypot(x - 8.5, y - 7.5)
                d2 = math.hypot(x - 10.5, y - 6.8)
                if d1 <= 4.3 and d2 >= 3.6:
                    dot(x, y, b)
        for i in range(-2, 3):
            dot(8 + i, 13, a)
        dot(8, 12, a); dot(9, 12, a); dot(8, 14, g); dot(9, 14, g)
    elif kind == "are-you-human":
        # Stylized verification eye diamond with Fremen-blue iris
        for i in range(6):
            dot(3 + i, 8 - i // 2, g); dot(14 - i, 8 - i // 2, g)
            dot(3 + i, 9 + i // 2, g); dot(14 - i, 9 + i // 2, g)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                dot(8 + dx, 8 + dy, a)
        dot(8, 8, b)
    elif kind == "ai-asset-maker":
        # Twin-ring forge crystal / synthesis diamond
        for i in range(5):
            dot(8 - i, 4 + i, g); dot(9 + i, 4 + i, g)
            dot(8 - i, 13 - i, g); dot(9 + i, 13 - i, g)
        for i in range(3):
            dot(8 - i, 6 + i, a); dot(9 + i, 6 + i, a)
            dot(8 - i, 11 - i, a); dot(9 + i, 11 - i, a)
        dot(8, 8, b); dot(9, 8, b); dot(8, 9, b); dot(9, 9, b)


def build_archives(master):
    h_nat = master.crop((0, 290, NW, 314))
    h_up = upscale_2x(h_nat).convert("RGBA")
    hd = ImageDraw.Draw(h_up, "RGBA")
    spaced_text(hd, 32, 30, "//  THE ARCHIVES", fnt("sansb", 15), hx("#EEE5D3"), spacing=3.5)
    hd.line([(32, 38), (146, 38)], fill=hx("#C6A46C"), width=2)
    spaced_text(hd, W - 32, 28, "SELECTED PROJECTS", fnt("mono", 11), hx("#DBC5A1"), anchor="rs", spacing=2.0)
    h_up.convert("RGB").save(OUT / "archives-header.png", optimize=True)

    xs = [(0, 139), (139, 277), (277, 416)]
    row1 = [
        ("patch-notes", "@patch-notes", "Platformer where updates change rules", "ITCH.IO  >", True),
        ("arena-survivor", "@arena-survivor", "Unity WebGL wave survival arena", "ITCH.IO  >", True),
        ("cybercitysim", "@cybercitysim", "Agent-based urban evacuation sim", "RESEARCH", False),
    ]
    row2 = [
        ("moon-garden", "@moon-garden", "Defend the Moonwell after dusk", "ITCH.IO  >", True),
        ("are-you-human", "@are-you-human", "Comedy CAPTCHA verification game", "ITCH.IO  >", True),
        ("ai-asset-maker", "@ai-asset-maker", "Prompt to playable Pygame loop", "GITHUB  >", True),
    ]

    for y0, y1, items in [(314, 379, row1), (379, 444, row2)]:
        for (x0, x1), (slug, handle, oneline, badge, is_live) in zip(xs, items):
            slice_nat = master.crop((x0, y0, x1, y1)).convert("RGBA")
            nw_c = x1 - x0
            nh_c = y1 - y0
            acc_hex = "#64B7D5" if is_live else "#C6A46C"

            # Draw crisp native-pixel Dune emblem directly onto the translucent card zone
            emblem_layer = Image.new("RGBA", (nw_c, nh_c), (0, 0, 0, 0))
            _draw_dune_emblem(emblem_layer, nw_c // 2 - 9, 10, slug, acc_hex)

            up = upscale_2x(slice_nat).convert("RGBA")
            dr = ImageDraw.Draw(up, "RGBA")
            pw, ph = nw_c * S, nh_c * S
            fx0, fy0, fx1, fy1 = 10, 6, pw - 10, ph - 6
            acc = hx(acc_hex)
            dr.rectangle((fx0, fy0, fx1, fy1), fill=hx("#140F0C", 184), outline=hx("#6E5C48", 190), width=1)
            dr.line([(fx0, fy0), (fx0 + 40, fy0)], fill=acc, width=2)

            # Composite crisp 2x Dune-themed emblem
            up.alpha_composite(upscale_2x(emblem_layer))

            # Clean centered @project handle + concise one-line description + link tag
            spaced_text(dr, pw // 2, 74, handle, fnt("monob", 13), hx("#EEE5D3"), anchor="ms", spacing=0.6)
            dr.text((pw // 2, 94), oneline, font=fnt("sans", 10), fill=hx("#DBC5A1"), anchor="ms")
            dr.line([(fx0 + 18, 106), (fx1 - 18, 106)], fill=hx("#6E5C48", 110), width=1)
            spaced_text(dr, pw // 2, 118, badge, fnt("monob", 9), acc, anchor="ms", spacing=1.6)
            up.convert("RGB").save(OUT / f"project-{slug}.png", optimize=True)


def build_mentat(master):
    nat = master.crop((0, 444, NW, 532))
    skills = [
        ("GAMEPLAY", ["Unity · C#", "Phaser 4 · Babylon.js", "Godot · WebGL"], "#64B7D5"),
        ("AI / ML", ["Python · PyTorch", "Generative AI · OpenCV", "GOAP · Utility AI"], "#C6A46C"),
        ("SYSTEMS", ["TypeScript · React", "FastAPI · Node.js", "PostgreSQL · Docker"], "#B96B36"),
    ]
    frames = []
    for f in range(8):
        up = upscale_2x(nat).convert("RGBA")
        dr = ImageDraw.Draw(up, "RGBA")
        spaced_text(dr, 32, 26, "//  MENTAT CHAMBER", fnt("sansb", 15), hx("#EEE5D3"), spacing=3.5)
        dr.line([(32, 34), (168, 34)], fill=hx("#C6A46C"), width=2)

        # Clean orbital accent on left twilight glow
        cx, cy = 132, 102
        for rr in (52, 34):
            dr.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=hx("#C6A46C", 115), width=1)
        ang = f * (2 * math.pi / 8)
        dr.rectangle((int(cx + 52 * math.cos(ang)) - 2, int(cy + 52 * math.sin(ang)) - 2,
                      int(cx + 52 * math.cos(ang)) + 2, int(cy + 52 * math.sin(ang)) + 2), fill=hx("#64B7D5"))
        dr.rectangle((cx - 3, cy - 3, cx + 3, cy + 3), fill=hx("#EEE5D3"))

        sx0, cw = 290, 170
        for i, (head, lines, acc) in enumerate(skills):
            bx = sx0 + i * (cw + 14)
            dr.line([(bx, 58), (bx + cw - 12, 58)], fill=hx(acc), width=2)
            spaced_text(dr, bx, 50, head, fnt("monob", 13), hx(acc), spacing=2.0)
            for j, ln in enumerate(lines):
                dr.text((bx, 74 + j * 24), ln, font=fnt("sans", 13), fill=hx("#EEE5D3") if j == 0 else hx("#DBC5A1"))
        frames.append(up.convert("RGB"))

    frames[0].save(OUT / "mentat-static.png", optimize=True)
    frames[0].save(OUT / "mentat-animated.gif", save_all=True, append_images=frames[1:],
                   duration=260, loop=0, optimize=True)


def build_transmission(master):
    nat = master.crop((0, 532, NW, 612))
    rng = random.Random(2026)
    stars = [(rng.randrange(14, NW - 96), rng.randrange(6, 52)) for _ in range(30)]
    frames = []
    for f in range(8):
        nf = nat.copy().convert("RGBA")
        px = nf.load()
        for i, (sx, sy) in enumerate(stars):
            if (i + f) % 5 == 0:
                continue
            px[sx, sy] = hx("#DCEBF7") if i % 3 == 0 else hx("#8EA5BC")
        up = upscale_2x(nf).convert("RGBA")
        dr = ImageDraw.Draw(up, "RGBA")
        spaced_text(dr, W // 2, 46, "OPEN FOR GAMES, AI SYSTEMS & COLLABORATIONS", fnt("mono", 11), hx("#A8BCCF"), anchor="ms", spacing=2.2)
        spaced_text(dr, W // 2, 92, "SEND A SIGNAL.", fnt("sansb", 38), hx("#EEE5D3"), anchor="ms", spacing=7.0)
        spaced_text(dr, W // 2, 126, "kaustuv4@outlook.com", fnt("monob", 15), hx("#64B7D5"), anchor="ms", spacing=2.0)
        frames.append(up.convert("RGB"))

    frames[0].save(OUT / "transmission-static.png", optimize=True)
    frames[0].save(OUT / "transmission-animated.gif", save_all=True, append_images=frames[1:],
                   duration=260, loop=0, optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    master = build_master_pixel_canvas()
    upscale_2x(master).save(OUT / "master-qa.png", optimize=True)
    build_nav_strip(master)
    build_hero(master)
    build_dossier(master)
    build_visight(master)
    build_archives(master)
    build_mentat(master)
    build_transmission(master)
    print("Built v6.1 ghost-free unified pixel-art Arrakis profile!")


if __name__ == "__main__":
    main()
