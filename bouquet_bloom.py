# pip install numpy pillow   (+ ffmpeg installed)
import math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, FRAMES = 720, 1280, 30, 450
random.seed(7); rng = np.random.default_rng(7)

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return x*x*(3-2*x)
def mix(a, b, t): return tuple(int(p+(q-p)*t) for p, q in zip(a, b))

def make_rose(S=240):
    im = Image.new('RGBA', (S, S))
    c = S/2
    layers = 7
    for i in range(layers):
        f = i/(layers-1)
        R = S*.47*(1-.82*f)
        n = 5 if i < 4 else 3
        base = random.uniform(0, 6.3) + i*1.1
        for k in range(n):
            a = base + k*2*math.pi/n + random.uniform(-.15, .15)
            span = 2*math.pi/n*1.35
            pts = [(c, c)]
            for j in range(25):
                u = j/24
                th = a - span/2 + span*u
                r = R*(.72 + .28*math.sin(math.pi*u)**.5 + .025*math.sin(u*14))
                pts.append((c + r*math.cos(th), c + r*math.sin(th)))
            shadow = Image.new('RGBA', (S, S))
            ImageDraw.Draw(shadow).polygon(pts, fill=(60, 0, 30, 150))
            im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(5)))
            light = .5 + .5*math.cos(a + 2.2)
            edge = mix((208, 62, 118), (255, 180, 205), light)
            deep = mix((112, 14, 62), (196, 52, 108), light)
            petal = Image.new('RGBA', (S, S))
            d = ImageDraw.Draw(petal)
            for s in range(10):
                q = 1 - s*.085
                d.polygon([(c+(x-c)*q, c+(y-c)*q) for x, y in pts],
                          fill=mix(edge, deep, s/9) + (255,))
            d.line(pts[1:], fill=(255, 216, 229, 235), width=3, joint='curve')
            im.alpha_composite(petal)
    d = ImageDraw.Draw(im)
    spiral = []
    for j in range(90):
        u = j/89
        r, th = S*(.012 + .13*u), u*5.2*math.pi
        spiral.append((c + r*math.cos(th), c + r*math.sin(th)))
    d.line(spiral, fill=(128, 18, 70, 255), width=6, joint='curve')
    d.line([(x-3, y-3) for x, y in spiral], fill=(255, 190, 212, 255), width=2)
    return im

roses = [make_rose() for _ in range(6)]

def leaf(im, x, y, ang, L):
    d = ImageDraw.Draw(im)
    ux, uy = math.cos(ang), math.sin(ang)
    top, bottom = [], []
    for j in range(13):
        u = j/12
        w = math.sin(math.pi*u)*L*.27
        top.append((x+ux*L*u - uy*w, y+uy*L*u + ux*w))
        bottom.append((x+ux*L*u + uy*w, y+uy*L*u - ux*w))
    d.polygon(top + bottom[::-1], fill=(30, 104, 48, 255))
    d.line((x, y, x+ux*L*.9, y+uy*L*.9), fill=(98, 170, 96, 255), width=2)

def zigzag(d, x0, x1, y, depth, amp, n=11):
    pts = []
    for i in range(n*2+1):
        u = i/(n*2)
        pts.append((x0+(x1-x0)*u, y + depth*math.sin(math.pi*u) - (amp if i % 2 else 0)))
    return pts

def make_parts():
    im = Image.new('RGBA', (W, H))
    blooms = []
    d = ImageDraw.Draw(im)
    gold, paper = (240, 198, 92, 255), (24, 21, 28, 255)
    back = zigzag(d, 70, 650, 420, -200, 62)
    d.polygon(back + [(420, 800), (300, 800)], fill=paper)
    d.line(back, fill=gold, width=8, joint='curve')
    back_layer = im
    im = Image.new('RGBA', (W, H))
    spots = []
    for i in range(50):
        r = math.sqrt((i+.5)/50); th = i*2.39996
        spots.append((360 + 232*r*math.cos(th), 420 + 150*r*math.sin(th) - 52*(1-r*r), r))
    for i in range(16):
        a = -math.pi + i*2*math.pi/16
        leaf(im, 360+205*math.cos(a), 410+125*math.sin(a), a + random.uniform(-.3, .3), 95)
    for x, y, r in sorted(spots, key=lambda p: p[1]):
        size = int(random.uniform(116, 130)*(1.04 - .1*r))
        rose = random.choice(roses).rotate(random.uniform(0, 360), Image.BICUBIC)
        rose = rose.resize((size, size), Image.LANCZOS)
        shade = Image.new('RGBA', (size+40, size+40), (40, 0, 20, 0))
        mask = Image.new('L', shade.size)
        mask.paste(rose.getchannel('A').point(lambda a: int(a*.85)), (20, 20))
        shade.putalpha(mask.filter(ImageFilter.GaussianBlur(7)))
        shade.alpha_composite(rose, (20, 12))
        blooms.append((x, y, r, shade))
    leaves, im = im, Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(im)
    front = zigzag(d, 82, 638, 430, 172, 66)
    cone = front + [(425, 805), (295, 805)]
    d.polygon(cone, fill=paper)
    for i in range(0, 23):
        x, y = front[i]
        d.line((x, y, 305 + i*5, 800), fill=(56, 50, 66, 255), width=4 if i % 2 else 2)
    d.line(front, fill=gold, width=9, joint='curve')
    d.line([(x, y+22) for x, y in front], fill=(176, 134, 52, 255), width=3, joint='curve')
    d.polygon([(312, 800), (408, 800), (470, 900), (250, 900)], fill=paper)
    front_layer, im = im, Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(im)
    for sign in (-1, 1):
        for k, col in enumerate([(110, 0, 24), (190, 14, 45), (232, 40, 66)]):
            loop = []
            for j in range(60):
                t = j/59*2*math.pi
                px = 58*(1-math.cos(t)); py = 40*math.sin(t)*math.sin(t/2)
                loop.append((360+sign*px, 795 + py - px*.12))
            d.line(loop, fill=col+(255,), width=28-k*9, joint='curve')
        tail = [(360, 800), (360+sign*42, 850), (360+sign*84, 912)]
        d.line(tail, fill=(190, 14, 45, 255), width=26, joint='curve')
        d.line(tail, fill=(232, 40, 66, 255), width=10, joint='curve')
    d.ellipse((334, 772, 386, 822), fill=(214, 24, 55, 255), outline=gold, width=4)
    return back_layer, leaves, blooms, front_layer, im

def make_background():
    y, x = np.mgrid[0:H, 0:W]
    bg = np.zeros((H, W, 3)) + [8, 5, 14]
    dist = np.hypot(x-150, y-150)
    bg += np.exp(-np.maximum(dist-95, 0)/45)[..., None]*[90, 90, 110]
    moon = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(moon)
    d.ellipse((55, 55, 245, 245), fill=(232, 232, 238))
    for _ in range(45):
        a, r, s = random.uniform(0, 6.3), random.uniform(0, 75), random.uniform(4, 17)
        px, py = 150+r*math.cos(a), 150+r*math.sin(a)
        d.ellipse((px-s, py-s, px+s, py+s), fill=mix((232, 232, 238), (190, 190, 205), random.random()))
    return moon.filter(ImageFilter.GaussianBlur(1.2)).convert('RGBA')

background = make_background()
back, leaves, blooms, front, bow = make_parts()

petals = [(random.uniform(0, W), random.uniform(0, 1000), random.uniform(40, 100),
           random.uniform(5, 11), random.uniform(0, 6.3)) for _ in range(55)]

def find_font(size):
    for name in ('consola.ttf', 'Menlo.ttc', 'DejaVuSansMono.ttf'):
        try: return ImageFont.truetype(name, size)
        except OSError: pass
    return ImageFont.load_default()

mono = find_font(16)
code = open(__file__, encoding='utf-8').read().split('\\n')
total = sum(len(l)+1 for l in code)

def frame(n):
    t = n/FPS
    img = background.copy()
    scene = Image.new('RGBA', (W, H))
    def unfold(layer, p):
        if p <= 0: return
        if p < 1:
            k = ease(p)
            small = layer.resize((max(1, int(W*k)), max(1, int(H*(.4+.6*k)))), Image.BICUBIC)
            layer = Image.new('RGBA', (W, H))
            layer.paste(small, (int(360-360*k), int(800-800*(.4+.6*k))))
        scene.alpha_composite(layer)
    unfold(back, (t-.3)/1.8)
    unfold(leaves, (t-2.0)/1.2)
    for x, y, r, sprite in blooms:
        p = clamp((t - 2.8 - r*4.6)/1.3)
        if p <= 0: continue
        if p < 1:
            k = 1 + 2.2*(p-1)**3 + 1.2*(p-1)**2
            size = max(2, int(sprite.width*k))
            sprite = sprite.rotate(160*(1-ease(p)), Image.BICUBIC).resize((size, size), Image.BICUBIC)
        scene.alpha_composite(sprite, (int(x-sprite.width/2), int(y-sprite.height/2)))
    unfold(front, (t-1.0)/1.8)
    tie = ease((t-8.6)/1.4)
    if tie > 0:
        half = int(20 + 340*tie)
        part = bow.crop((360-half, 740, 360+half, 940))
        scene.alpha_composite(part, (360-half, 740))
    sway = 3.5*math.sin((t-10)*1.6)*ease((t-10)/1.5)
    img.alpha_composite(scene.rotate(sway, Image.BICUBIC, center=(360, 800)))
    d = ImageDraw.Draw(img, 'RGBA')
    for k in range(40):
        sx, sy = (k*197) % 620 + 50, (k*331) % 560 + 150
        glow = max(0, math.sin(t*4 + k*1.7))**8 * ease((t-9)/1)
        if glow > .05:
            s = 10*glow
            d.line((sx-s, sy, sx+s, sy), fill=(255, 240, 200, int(255*glow)), width=2)
            d.line((sx, sy-s, sx, sy+s), fill=(255, 240, 200, int(255*glow)), width=2)
    d = ImageDraw.Draw(img, 'RGBA')
    for x, y, speed, s, ph in petals:
        px = x + 30*math.sin(t*1.7+ph)
        py = (y + speed*t) % 1000 - 30
        w = s*(.35 + .65*abs(math.sin(t*3+ph)))
        d.ellipse((px-w, py-s*.7, px+w, py+s*.7), fill=(246, 124, 170, int(230*ease((t-2)/2))))
    d.rectangle((0, 950, W, H), fill=(5, 4, 9, 255))
    left, typed = int(total*clamp(t/14)), []
    for i, line in enumerate(code, 1):
        if left <= 0: break
        typed.append((i, line[:left])); left -= len(line)+1
    for row, (i, line) in enumerate(typed[-15:]):
        d.text((12, 965+row*20), f'{i:3}', font=mono, fill=(110, 100, 120))
        d.text((55, 965+row*20), line, font=mono, fill=(255, 196, 218))
    return img.convert('RGB')

if __name__ == '__main__':
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18',
        '-pix_fmt', 'yuv420p', 'bouquet_bloom.mp4'], stdin=subprocess.PIPE)
    for n in range(FRAMES):
        ff.stdin.write(frame(n).tobytes())
        if n % 30 == 0: print(f'{n}/{FRAMES}')
    ff.stdin.close(); ff.wait()
    print('done: bouquet_bloom.mp4')
