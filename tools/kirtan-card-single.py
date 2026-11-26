"""The kirtan & langar invitation on one picture (1080 x 1920), for sending as a single WhatsApp image.
    python3 tools/kirtan-card-single.py OUT_DIR [en|hi]     -> OUT_DIR/kirtan-langar-invite-single-<lang>.jpg
Same look as the /kirtan page, no mention of the wedding. Hindi is set in Tiro Devanagari Hindi (tools/fonts/, OFL).
Run from the repository root; needs playwright, Pillow, numpy, fontTools."""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import patchlib as L
from PIL import Image
from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else 'kirtan/card'
LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
W, H = 1080, 1920
INK, GOLD, RUST, BODY, TIME = '#6a1e14', '#a8682e', '#8a4a3a', '#4a2216', '#a8551c'
os.makedirs(OUT, exist_ok=True)
work = os.path.join(OUT, '_work'); os.makedirs(work, exist_ok=True)

# Background: the paper and garland of the kirtan opening picture, the paper continued below the garland
src = Image.open('assets/kirtan/ganesha.jpg').convert('RGB').resize((W, H), Image.LANCZOS)   # 900x1600 -> 1080x1920
paper = src.crop((0, 24, W, 348))                                                            # plain paper above the garland
bg = Image.new('RGB', (W, H)); y, flip = 0, False
while y < H:
    bg.paste(paper.transpose(Image.FLIP_TOP_BOTTOM) if flip else paper, (0, y)); y += paper.height; flip = not flip
band = src.crop((0, 300, W, 835))                                                            # the garland (stops short of the halo's rays), feathered in
fade, fade2 = 60, 25; m = np.full((band.height, W), 255, dtype=np.uint8)
m[:fade, :] = np.linspace(0, 255, fade).astype(np.uint8)[:, None]; m[-fade2:, :] = np.linspace(255, 0, fade2).astype(np.uint8)[:, None]
bg.paste(band, (0, 300), Image.fromarray(m))
bg.save(os.path.join(work, 'single-bg.jpg'), quality=94)

fonts = open('tools/wall-fonts.css').read()
fonts_dir = os.path.abspath('tools/fonts')
fonts += ("@font-face{font-family:'Tiro Devanagari Hindi';font-style:normal;font-weight:400;src:url(file://%s/TiroDevanagariHindi-Regular.ttf)}"
          "@font-face{font-family:'Tiro Devanagari Hindi';font-style:italic;font-weight:400;src:url(file://%s/TiroDevanagariHindi-Italic.ttf)}" % (fonts_dir, fonts_dir))
ik = L.ik_onkar_svg('84px', GOLD)

T = {
    'en': dict(
        label="The Pahuja family invites you to", heading="Kirtan &amp; Langar",
        para="With the blessings of our elders and of our beloved mother Chanchal Pahuja, who is always with us, the Pahuja family warmly invites you to join us for a kirtan and langar at",
        venue="Gurudwara Nanak Piao Sahib", address="G.T. Karnal Road, Rana Pratap Bagh, Delhi 110033",
        date="Sunday 6 December 2026", kirtan="Kirtan 11:30 am to 1:30 pm", langar="Langar from 1:30 pm",
        note="Please cover your head inside the gurudwara and leave your shoes at the entrance. Scarves are available there."),
    'hi': dict(
        label="पाहुजा परिवार की ओर से सादर निमंत्रण", heading="कीर्तन एवं लंगर",
        para="अपने बड़ों और अपनी प्रिय माँ चंचल पाहुजा, जो सदा हमारे साथ हैं, के आशीर्वाद से पाहुजा परिवार आपको कीर्तन एवं लंगर में सादर आमंत्रित करता है।",
        venue="गुरुद्वारा नानक प्याऊ साहिब", address="जी.टी. करनाल रोड, राणा प्रताप बाग, दिल्ली 110033",
        date="रविवार, 6 दिसंबर 2026", kirtan="कीर्तन: सुबह 11:30 से दोपहर 1:30 बजे तक", langar="लंगर: दोपहर 1:30 बजे से",
        note="कृपया गुरुद्वारे के अंदर सिर ढककर रखें और जूते प्रवेश द्वार पर उतारें। सिर ढकने के लिए रुमाल वहाँ उपलब्ध हैं।"),
}[LANG]

if LANG == 'en':
    S = dict(label="font-family:'Jost',sans-serif;font-weight:500;font-size:24px;line-height:1.6;letter-spacing:.3em;text-transform:uppercase",
             heading="font-family:'Imperial Script',cursive;font-weight:400;font-size:150px;line-height:1",
             para="font-family:'Cormorant Garamond',serif;font-size:37px;line-height:1.5",
             venue="font-family:'Imperial Script',cursive;font-weight:400;font-size:88px;line-height:1.1",
             address="font-family:'Cormorant Garamond',serif;font-size:35px;line-height:1.4;font-style:italic",
             date="font-family:'Cormorant Garamond',serif;font-size:48px;line-height:1.3;font-weight:500",
             time="font-family:'Jost',sans-serif;font-weight:500;font-size:26px;line-height:1.6;letter-spacing:.3em;text-transform:uppercase",
             note="font-family:'Cormorant Garamond',serif;font-size:31px;line-height:1.5;font-style:italic")
else:
    D = "font-family:'Tiro Devanagari Hindi',serif;font-weight:400;"
    S = dict(label=D + "font-size:27px;line-height:1.7;letter-spacing:.06em",
             heading=D + "font-size:118px;line-height:1.35",
             para=D + "font-size:35px;line-height:1.75",
             venue=D + "font-size:70px;line-height:1.5",
             address=D + "font-size:33px;line-height:1.6",
             date=D + "font-size:46px;line-height:1.5",
             time=D + "font-size:30px;line-height:1.7;letter-spacing:.04em",
             note=D + "font-size:29px;line-height:1.75")

html = '''<!doctype html><html lang="%s"><head><meta charset="utf-8"><style>
%s
html, body { margin: 0; padding: 0 }
body { width: %dpx; height: %dpx; background: url(_work/single-bg.jpg) center / cover; position: relative; overflow: hidden }
.block { position: absolute; left: 7%%; right: 7%%; text-align: center; display: flex; flex-direction: column; align-items: center }
.rule { width: 70px; height: 1px; background: %s }
</style></head><body>
<div class="block" style="top:905px;bottom:60px;justify-content:space-between;color:%s">
  <div class="block" style="position:static;gap:8px">
    %s
    <div style="height:10px"></div>
    <div style="%s;color:%s">%s</div>
    <div style="%s;color:%s">%s</div>
  </div>
  <p style="margin:0;%s;text-wrap:balance;max-width:900px">%s</p>
  <div class="block" style="position:static;gap:10px">
    <div style="%s;color:%s">%s</div>
    <div style="%s;color:%s">%s</div>
  </div>
  <div class="block" style="position:static;gap:14px">
    <div style="%s">%s</div>
    <div style="display:flex;align-items:center;gap:16px"><div class="rule"></div><div style="%s;color:%s">%s</div><div class="rule"></div></div>
    <div style="%s;color:%s">%s</div>
  </div>
  <div style="%s;text-wrap:balance;max-width:860px;color:%s">%s</div>
</div>
</body></html>''' % (LANG, fonts, W, H, GOLD, BODY,
                     ik, S['label'], GOLD, T['label'], S['heading'], INK, T['heading'],
                     S['para'], T['para'],
                     S['venue'], INK, T['venue'], S['address'], RUST, T['address'],
                     S['date'], T['date'], S['time'], TIME, T['kirtan'], S['time'], TIME, T['langar'],
                     S['note'], RUST, T['note'])
page_path = os.path.join(OUT, 'single-%s.html' % LANG); open(page_path, 'w').write(html)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
    pg.goto('file://' + os.path.abspath(page_path)); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(900)
    loaded = pg.evaluate("[...document.fonts].filter(f => f.status === 'loaded').map(f => f.family)")
    shot = Image.open(io.BytesIO(pg.screenshot()))
    b.close()
out = os.path.join(OUT, 'kirtan-langar-invite-single-%s.jpg' % LANG)
shot.resize((W, H), Image.LANCZOS).save(out, quality=92)
print(out, shot.size, 'fonts loaded:', sorted(set(loaded)))
