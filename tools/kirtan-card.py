"""A shareable kirtan & langar invitation (long image + PDF) in the look of the /kirtan page, with no mention
of the wedding: for people who are invited to the gurudwara only.
    python3 tools/kirtan-card.py OUT_DIR
writes OUT_DIR/kirtan-langar-invite.jpg (1080 px wide, six screens stacked), OUT_DIR/kirtan-langar-invite.pdf
(one screen per page) and OUT_DIR/screens/01..06.jpg (each screen on its own, for WhatsApp as separate pictures).
Run from the repository root; needs playwright, Pillow, qrcode, fontTools."""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patchlib as L
import qrcode, qrcode.image.svg
from PIL import Image
from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else 'kirtan/card'
W, H = 1080, 1920
VENUE = 'Gurudwara Nanak Piao Sahib'
ADDRESS = 'G.T. Karnal Road, Rana Pratap Bagh, Delhi 110033'
MAPS = 'https://maps.google.com/?q=Gurudwara+Nanak+Piao+Sahib+Delhi'  # short on purpose: a sparser code scans more easily
INK, GOLD, RUST, CREAM = '#6a1e14', '#a8682e', '#8a4a3a', '#fbefd9'
os.makedirs(os.path.join(OUT, 'screens'), exist_ok=True)
work = os.path.join(OUT, '_work'); os.makedirs(work, exist_ok=True)

# pictures: the invitation picture is 9:19 (its lower part is plain marble for the text), the others 9:16
H2 = int(W * 19 / 9)
for n in ('invite', 'ganesha', 'kirtan', 'langar', 'venue', 'closing'):
    Image.open('assets/kirtan/%s.jpg' % n).save(os.path.join(work, n + '.jpg'), quality=92)

q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); q.add_data(MAPS); q.make(fit=True)
qr = q.make_image(image_factory=qrcode.image.svg.SvgPathImage).to_string(encoding='unicode')
qr = qr.split('?>', 1)[-1].replace('<svg ', '<svg style="width:100%;height:100%;display:block" ', 1).replace('fill="#000000"', 'fill="%s"' % INK).replace('fill="black"', 'fill="%s"' % INK)
fonts = open('tools/wall-fonts.css').read()
ik = L.ik_onkar_svg('66px', GOLD)

def label(text, size=26, color=GOLD, extra=''):
    return '<div style="font-family:\'Jost\',sans-serif;font-weight:500;font-size:%dpx;line-height:1.6;letter-spacing:.3em;text-transform:uppercase;color:%s;%s">%s</div>' % (size, color, extra, text)

def card(pic, top, title, time, line):
    """The event card of the site (title, time between rules, one italic line) at 1080 px."""
    return '''<section style="background-image:url(_work/%s.jpg)">
  <div class="block" style="top:%s;left:8%%;right:8%%;padding:22px 4%%;gap:26px;background:radial-gradient(ellipse 62%% 58%% at 50%% 50%%,rgba(246,239,226,.82) 0%%,rgba(246,239,226,.5) 45%%,rgba(246,239,226,0) 72%%)">
    <div class="block" style="position:static;gap:0">
      <div class="script" style="font-size:227px;line-height:.95;color:#7a2a14;text-shadow:0 2px 14px rgba(0,0,0,.08)">%s</div>
      <div style="display:flex;align-items:center;gap:14px;margin-top:2px">
        <div style="width:65px;height:1px;background:#a8551c"></div>
        <div style="font-family:'Jost',sans-serif;font-weight:500;font-size:29px;letter-spacing:.32em;color:#a8551c">%s</div>
        <div style="width:65px;height:1px;background:#a8551c"></div>
      </div>
    </div>
    <div class="serif" style="font-style:italic;font-size:47px;line-height:1.5;color:#5a2410;text-wrap:balance">%s</div>
  </div>
</section>''' % (pic, top, title, time, line)

html = '''<!doctype html><html><head><meta charset="utf-8"><title>Kirtan &amp; Langar</title>
<style>
%s
@page { size: %dpx %dpx; margin: 0 }
@page tall { size: %dpx %dpx; margin: 0 }
html, body { margin: 0; padding: 0; background: #f6efe2 }
body { width: %dpx }
section { position: relative; width: %dpx; height: %dpx; overflow: hidden; background-size: cover; background-position: center; break-after: page; page-break-after: always }
section.tall { page: tall; height: %dpx }
section:last-child { break-after: auto; page-break-after: auto }
.block { position: absolute; text-align: center; display: flex; flex-direction: column; align-items: center }
.script { font-family: 'Imperial Script', cursive; font-weight: 400 }
.serif { font-family: 'Cormorant Garamond', serif; font-weight: 400 }
</style></head><body>

<section style="background-image:url(_work/ganesha.jpg)">
  <div class="block" style="top:92px;left:6%%;right:6%%;gap:6px">
    %s
    <div class="script" style="font-size:150px;line-height:1.05;color:%s">Kirtan &amp; Langar</div>
  </div>
  <div class="block" style="bottom:74px;left:6%%;right:6%%;gap:0">
    %s
    %s
  </div>
</section>

<section class="tall" style="background-image:url(_work/invite.jpg)">
  <div class="block" style="top:67%%;bottom:2.5%%;left:9%%;right:9%%;justify-content:center;gap:22px;color:#4a2216">
    %s
    <p class="serif" style="margin:0;font-size:38px;line-height:1.5;text-wrap:balance">With the blessings of our elders and of our beloved mother Chanchal Pahuja, who is always with us, the Pahuja family invites you to a kirtan and langar at</p>
    <div class="script" style="font-size:92px;line-height:1.15;color:%s;text-wrap:balance">%s</div>
    <div class="block" style="position:static;gap:12px">
      <div class="serif" style="font-size:44px;line-height:1.45">Sunday 6 December 2026</div>
      <div class="serif" style="font-size:38px;line-height:1.45;font-style:italic;color:%s">Kirtan 11:30 am to 1:30 pm &nbsp;&middot;&nbsp; Langar from 1:30 pm</div>
    </div>
  </div>
</section>

%s

%s

<section style="background-image:url(_work/venue.jpg)">
  <div class="block" style="top:80.5%%;bottom:2.5%%;left:8%%;right:8%%;justify-content:center;gap:18px;color:#4a2216">
    <div class="script" style="font-size:92px;line-height:1.15;color:%s;text-wrap:balance">%s</div>
    <div class="serif" style="font-size:40px;line-height:1.45;font-style:italic;text-wrap:balance;color:%s">%s</div>
  </div>
</section>

<section style="background-image:url(_work/closing.jpg)">
  <div class="block" style="top:70px;left:8%%;right:8%%;gap:10px">
    <div class="serif" style="font-style:italic;font-size:46px;line-height:1.45;color:%s">We look forward to seeing you.</div>
    <div class="script" style="font-size:120px;line-height:1;color:%s">The Pahuja family</div>
  </div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:46%%;background:linear-gradient(180deg,rgba(30,10,6,0) 0%%,rgba(30,10,6,.55) 40%%,rgba(30,10,6,.94) 100%%)"></div>
  <div class="block" style="bottom:70px;left:9%%;right:9%%;gap:18px;color:%s">
    <div class="serif" style="font-style:italic;font-size:40px;line-height:1.5;text-wrap:balance">Please cover your head inside the gurudwara and leave your shoes at the entrance. Scarves are available there.</div>
    <div style="width:216px;height:216px;padding:18px;background:rgba(255,251,243,.97);border-radius:16px;margin-top:10px">%s</div>
    %s
  </div>
</section>
</body></html>''' % (
    fonts, W, H, W, H2, W, W, H, H2,
    label('The Pahuja family invites you to'), INK,
    label('Sunday, 6 December 2026', 24), label(VENUE + ' &middot; Delhi', 24),
    ik, INK, VENUE, RUST,
    card('kirtan', '21.5%', 'Kirtan', '11:30 AM TO 1:30 PM', 'Shabad kirtan in the Darbar Sahib.'),
    card('langar', '8%', 'Langar', '1:30 PM ONWARDS', 'Lunch from the Guru&rsquo;s kitchen, served to everyone seated together.'),
    INK, VENUE, RUST, ADDRESS,
    RUST, INK, CREAM, qr, label('Scan for directions', 22, '#e3c79a'))

page_path = os.path.join(OUT, 'invite.html')
open(page_path, 'w').write(html)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
    pg.goto('file://' + os.path.abspath(page_path))
    pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(800)
    n = pg.locator('section').count()
    shots = [Image.open(io.BytesIO(pg.locator('section').nth(i).screenshot())) for i in range(n)]
    pg.pdf(path=os.path.join(OUT, 'kirtan-langar-invite.pdf'), width='%dpx' % W, height='%dpx' % H, print_background=True, prefer_css_page_size=True)
    b.close()
long = Image.new('RGB', (W, sum(s.height // 2 for s in shots)), (246, 239, 226)); y = 0
for i, s in enumerate(shots):
    s = s.resize((W, s.height // 2), Image.LANCZOS); s.save(os.path.join(OUT, 'screens', '%02d.jpg' % (i + 1)), quality=90)
    long.paste(s, (0, y)); y += s.height
long.save(os.path.join(OUT, 'kirtan-langar-invite.jpg'), quality=88)
print(OUT, 'screens:', n, 'long image:', long.size, 'pdf pages:', n)
