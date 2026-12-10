import json, os, re, html, shutil

C = json.load(open('content.json'))
OUT = 'site'
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT, exist_ok=True)
U = 'https://rccghigherground.org/wp-content/uploads/'
LOGO = 'assets/img/logo-mark.png'        # winged HGA emblem (header)
LOGO_FULL = 'assets/img/logo-full.png'   # emblem + 'Higher Ground Assembly · Baltimore' (footer)
# --bg images are read inside assets/style.css, so local paths are relative to assets/ (img/...), not to the page
HERO = 'img/hero-worship.jpg'
ADDR = '2021 Lord Baltimore Drive, Windsor Mill, MD 21244'
PHONE = '410-944-3323'
FAX = '410-944-3324'
GIVE = 'https://higher.vomoz.net/higher/vxqgive/'
# Prayer and Contact forms are emailed through FormSubmit (formsubmit.co, no account needed).
# Set the inbox here. The first message sends a one-time activation email to it; after activating,
# FormSubmit gives a random alias (e.g. 'a1b2c3...') that can replace the address so it isn't visible in the page code.
FORM_EMAIL = 'admin@rccghigherground.org'
FORM_ENDPOINT = f'https://formsubmit.co/ajax/{FORM_EMAIL}' if FORM_EMAIL else ''
FB = 'https://www.facebook.com/HigherGroundAssemblyBaltimore/'
YT = 'https://www.youtube.com/channel/UCnZIMNOOp8fYKGvZ20CaFwA/videos'
IG = 'https://www.instagram.com/rccg_hga/'
IG_POSTS = ['Dgvk9H0SAdY','Dgn8mJXohFG','DggH3UcIj-r','DgY2EDvxzuw','DgM-3lMxV4S','DgIRa7gRBr0','DgDYswDEkrZ','DgBzYxeMbM_','Df_OHf5jDPG','Df8oALkjKIM']
def ig_handle(h, label=None):
    return f'<a class="ig-handle" href="https://www.instagram.com/{h}/" target="_blank" rel="noopener">{SVG["ig"]}<span>@{h}</span></a>'
def ig_rail(n=8, compact=False, light=True):
    tiles = ''.join(f'<div class="ig-post"><iframe src="https://www.instagram.com/p/{c}/embed/" loading="lazy" title="Instagram post from @rccg_hga" scrolling="no" allowtransparency="true"></iframe></div>' for c in IG_POSTS[:n])
    return f'''<section class="ig-sec{' compact' if compact else ''}{' light' if compact and light else ''}">
  <div class="wrap ig-head reveal">
    <div><p class="kicker">On Instagram · 1,500+ posts</p><h2>Follow along<br><em>@rccg_hga</em></h2></div>
    <div class="ig-side"><p>Sermon clips, service moments and what's coming up at Higher Ground.</p>
      <div class="cta-row"><a class="btn btn-gold" href="{IG}" target="_blank" rel="noopener">Follow on Instagram</a></div>
      <div class="rail-nav"><button class="rail-btn" data-rail="-1" aria-label="Previous posts">&larr;</button><button class="rail-btn" data-rail="1" aria-label="Next posts">&rarr;</button></div></div>
  </div>
  <div class="ig-rail" data-rail-track tabindex="0" aria-label="Latest Instagram posts">{tiles}</div>
</section>'''
# Placeholder art for the weekly gatherings until real photos are ready: dark panel, candle glow, faint HGA emblem.
# To use a photo again, swap ph('...') back for an <img src="assets/img/..." alt="" loading="lazy">.
PH_GLOW = {'study': (72, 28), 'thanks': (28, 34), 'solution': (58, 58),
           'childrens-ministry': (66, 30), 'teenagers-ministry': (30, 52), 'mens-ministry': (54, 26),
           'womens-ministry': (34, 30), 'reveille-ministry': (70, 56)}
def ph(kind, r=''):
    gx, gy = PH_GLOW[kind]
    return f'<div class="ph ph-{kind}" style="--gx:{gx}%;--gy:{gy}%" aria-hidden="true"><img src="{r}assets/img/logo-mark.png" alt=""><i></i><i></i><i></i></div>'
MAP = 'https://maps.google.com/maps?q=2021%20Lord%20Baltimore%20Drive%20Windsor%20Mill%2C%20MD%2021244&t=m&z=14&output=embed'
DIRS = 'https://www.google.com/maps/dir/?api=1&destination=2021+Lord+Baltimore+Drive+Windsor+Mill+MD+21244'
e = html.escape
import re as _re
def tc(t):
    t=t.title()
    return _re.sub(r"(?<!^)\b(Of|The|And)\b", lambda m:m.group(1).lower(), t)

SVG = {
 'fb': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8h3V4h-3c-2.8 0-4 1.7-4 4.3V10H7v4h3v8h4v-8h3l1-4h-4V8.6c0-.4.3-.6.6-.6Z"/></svg>',
 'yt': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 8.2a3 3 0 0 0-2.1-2.1C18 5.6 12 5.6 12 5.6s-6 0-7.9.5A3 3 0 0 0 2 8.2 31 31 0 0 0 1.6 12 31 31 0 0 0 2 15.8a3 3 0 0 0 2.1 2.1c1.9.5 7.9.5 7.9.5s6 0 7.9-.5a3 3 0 0 0 2.1-2.1c.4-1.2.4-3.8.4-3.8s0-2.6-.4-3.8ZM10 15V9l5.2 3L10 15Z"/></svg>',
 'ig': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7.3A4.7 4.7 0 1 0 16.7 12 4.7 4.7 0 0 0 12 7.3Zm0 7.8A3.1 3.1 0 1 1 15.1 12 3.1 3.1 0 0 1 12 15.1ZM17 5.9a1.1 1.1 0 1 0 1.1 1.1A1.1 1.1 0 0 0 17 5.9ZM21.9 8a6.6 6.6 0 0 0-1.8-4.1A6.6 6.6 0 0 0 16 2.1C14.4 2 9.6 2 8 2.1a6.6 6.6 0 0 0-4.1 1.8A6.6 6.6 0 0 0 2.1 8C2 9.6 2 14.4 2.1 16a6.6 6.6 0 0 0 1.8 4.1A6.6 6.6 0 0 0 8 21.9c1.6.1 6.4.1 8 0a6.6 6.6 0 0 0 4.1-1.8 6.6 6.6 0 0 0 1.8-4.1c.1-1.6.1-6.4 0-8Zm-2.1 9.7a3.2 3.2 0 0 1-1.8 1.8c-1.3.5-4.3.4-5.9.4s-4.7.1-5.9-.4a3.2 3.2 0 0 1-1.8-1.8c-.5-1.3-.4-4.3-.4-5.7s-.1-4.5.4-5.7a3.2 3.2 0 0 1 1.8-1.8C7.3 4 10.4 4 12 4s4.7-.1 5.9.4a3.2 3.2 0 0 1 1.8 1.8c.5 1.3.4 4.3.4 5.7s.1 4.5-.4 5.8Z"/></svg>',
 'arrow': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

NAV = [
 ('About', None, [('Our Story', 'about.html'), ('Our Pastors', 'pastors.html')]),
 ('Services', 'services.html', None),
 ('Get Involved', 'get-involved.html', None),
 ('Prayer', 'prayer.html', None),
 ('Watch Live', YT, None),
 ('Contact', 'contact.html', None),
]

EXT = ' target="_blank" rel="noopener"'

def page(fn, title, content, active='', desc='RCCG Higher Ground Assembly, Baltimore — Pressing Forward, Making Potentials Real.'):
    depth = fn.count('/')
    r = '../' * depth
    items = []
    for label, href, sub in NAV:
        cls = ' class="is-active"' if label == active else ''
        if sub:
            subs = ''.join(f'<li><a href="{r}{h}">{e(t)}</a></li>' for t, h in sub)
            items.append(f'<li class="has-sub"><button class="sub-toggle" aria-expanded="false"{cls}>{label}<span class="chev"></span></button><ul class="sub">{subs}</ul></li>')
        else:
            ext = href.startswith('http')
            items.append(f'<li><a href="{href if ext else r + href}"{cls}{EXT if ext else ""}>{label}</a></li>')
    nav = ''.join(items)
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · RCCG Higher Ground Assembly</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" type="image/png" sizes="32x32" href="{r}assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,500..900&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/style.css">
</head>
<body>
<svg class="sr-only" width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute"><filter id="hga-grade" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0.88"/><feComponentTransfer><feFuncR type="table" tableValues="0.025 1"/><feFuncG type="table" tableValues="0.005 0.985"/><feFuncB type="table" tableValues="0.065 1"/></feComponentTransfer></filter></svg>
<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"></div><div class="cursor" aria-hidden="true"></div><div class="cursor-dot" aria-hidden="true"></div>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{r}index.html" aria-label="RCCG Higher Ground Assembly home">
      <img src="{r}{LOGO}" alt="" width="76" height="34">
      <span><strong>Higher Ground</strong><small>RCCG · Assembly</small></span>
    </a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span><b class="sr">Menu</b></button>
    <nav id="nav" class="nav" aria-label="Main"><ul>{nav}</ul>
      <a class="btn btn-gold nav-give" href="{r}give.html">Give</a>
    </nav>
  </div>
</header>
<main id="main">
{content}
</main>
<footer class="site-footer">
  <section class="visit foot-visit" aria-label="Visit us">
    <div class="wrap visit-grid">
      <div>
        <p class="kicker">Visit us</p>
        <h2>Come worship with us</h2>
        <p>Your race will never be a barrier here. Come and grow spiritually as we press forward together.</p>
        <dl class="facts">
          <div><dt>Address</dt><dd>{ADDR}</dd></div>
          <div><dt>Phone</dt><dd><a href="tel:{PHONE}">{PHONE}</a></dd></div>
        </dl>
        <div class="cta-row"><a class="btn btn-gold" href="{DIRS}" target="_blank" rel="noopener">Get directions</a><a class="btn btn-ghost" href="{r}contact.html">Contact us</a></div>
      </div>
      <div class="map"><iframe title="Map to RCCG Higher Ground Assembly" src="{MAP}" loading="lazy"></iframe></div>
    </div>
  </section>
  <div class="wrap foot-grid">
    <div>
      <a class="brand-full" href="{r}index.html"><img src="{r}{LOGO_FULL}" alt="Higher Ground Assembly, Baltimore — home" width="240" height="112"></a>
      <p class="foot-about">A church primarily consumed by the pursuit of God. A praying and worshipping church, where everyone feels a part of the family. A church of all nations.</p>
      <div class="socials">
        <a href="{FB}" aria-label="Facebook" target="_blank" rel="noopener">{SVG['fb']}</a>
        <a href="{YT}" aria-label="YouTube" target="_blank" rel="noopener">{SVG['yt']}</a>
        <a href="{IG}" aria-label="Instagram" target="_blank" rel="noopener">{SVG['ig']}</a>
      </div>
    </div>
    <div>
      <h4>Visit</h4>
      <p>{ADDR}</p>
      <p><a href="tel:{PHONE}">{PHONE}</a> (Office)</p>
      <p><a href="{r}contact.html">Send us a message</a></p>
    </div>
    <div>
      <h4>Gather</h4>
      <p>Sunday · 8:30 AM &amp; 10:30 AM</p>
      <p>Sunday School · 10:00 AM</p>
      <p>Bible Study · Wednesday 7 PM</p>
      <p>Thanksgiving Service · 1st Sunday, 10 AM</p>
      <p>Solution Night · 2nd Friday, 8 PM</p>
    </div>
    <div>
      <h4>Quick links</h4>
      <ul class="foot-links">
        <li><a href="{r}give.html">Online Donation</a></li>
        <li><a href="{YT}"{EXT}>Watch Live</a></li>
        <li><a href="{r}prayer.html">Prayer Request</a></li>
        <li><a href="{r}get-involved.html">Get Involved</a></li>
        <li><a href="{r}pastors.html">Our Pastors</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap foot-base">
    <span>© 2026 RCCG Higher Ground Assembly · Baltimore, MD</span>
    <span>A parish of the Redeemed Christian Church of God</span>
  </div>
</footer>
<script src="{r}assets/site.js"></script>
</body>
</html>'''
    path = os.path.join(OUT, fn)
    open(path, 'w').write(doc)

def hero(kicker, title, sub='', img=None):
    bg = f' style="--bg:url(\'{img}\')"' if img else ''
    cls = 'page-hero has-img' if img else 'page-hero'
    s = f'<p class="lede">{sub}</p>' if sub else ''
    return f'<section class="{cls}"{bg}><div class="wrap"><p class="kicker">{kicker}</p><h1>{title}</h1>{s}</div></section>'

def paras(text):
    return ''.join(f'<p>{e(p)}</p>' for p in text)

def initials(name):
    n = re.sub(r'^(Deaconess|Deacon|Pastor)\s+', '', name)
    parts = [x for x in re.split(r'[\s-]+', n) if x]
    return (parts[0][0] + parts[-1][0]).upper()

def form(fields, button, note='', subject='Website message', thanks='Thank you — we received your message.'):
    f = []
    for kind, name, label, req in fields:
        r = ' required' if req else ''
        star = ' <span aria-hidden="true">*</span>' if req else ''
        if kind == 'textarea':
            f.append(f'<label class="full"><span>{label}{star}</span><textarea name="{name}" rows="5"{r}></textarea></label>')
        else:
            f.append(f'<label><span>{label}{star}</span><input type="{kind}" name="{name}"{r}></label>')
    hidden = (f'<input type="hidden" name="_subject" value="{e(subject)} · Higher Ground website">'
              '<input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false">'
              '<input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">')
    return f'''<form class="form" data-static-form data-endpoint="{FORM_ENDPOINT}" data-thanks="{e(thanks)}">{hidden}
  {''.join(f)}
  <div class="full form-foot"><button class="btn btn-ink" type="submit">{button}</button><p class="form-status" role="status"></p></div>
  {f'<p class="full form-note">{note}</p>' if note else ''}
</form>'''

# ---------------- HOME ----------------
min_by = {m['slug']: m for m in C['ministries']}
home = f'''
<section class="home-hero" style="--bg:url('{HERO}')">
  <div class="hero-bg" aria-hidden="true"></div><div class="hero-light" aria-hidden="true"></div>
  <div class="wrap">
    <div class="next-svc" data-countdown><span class="live-pill"><i></i><b data-cd-label>Next service</b></span><span data-cd-time>Sunday · 8:30 AM</span><span class="cd" data-cd-left></span></div>
    <h1 class="split-lines" aria-label="Pressing forward. Making potentials real."><span class="ln"><span>Pressing</span></span><span class="ln"><span>forward.</span></span><span class="ln o"><span>Making</span></span><span class="ln o"><span>potentials real.</span></span></h1>
    <div class="hero-foot">
      <p class="lede hero-in">A praying, worshipping family of all nations. Come as you are and find a home for yourself and your family.</p>
      <div class="cta-row hero-in"><a class="btn btn-gold" href="services.html">Plan your visit</a><a class="btn btn-ghost" href="{YT}" target="_blank" rel="noopener">Watch live</a></div>
    </div>
  </div>
  <a class="scroll-cue" href="#intro" aria-label="Scroll down"><span></span></a>
</section>
<section class="section light" id="intro">
  <div class="wrap split reveal">
    <div class="split-media parallax"><img src="assets/img/leaders-stage.jpg" alt="Pastors and leaders on stage at Higher Ground Assembly" loading="lazy"></div>
    <div>
      <p class="kicker">Who we are</p>
      <h2>Consumed by the pursuit of God.</h2>
      <p>Higher Ground Assembly began on Sunday, October 3, 2004, in the cafeteria of Deep Creek Middle School in Essex, Maryland. Today we are a flagship parish of the Redeemed Christian Church of God in the United States, and the Lord has planted new parishes from us in Maryland and North Carolina.</p>
      <ul class="ticks">
        <li>A praying and worshipping church</li>
        <li>A church with very strong family values</li>
        <li>Identifying and releasing the gifts within each person</li>
        <li>A church of all nations where everyone belongs</li>
      </ul>
      <a class="link" href="about.html">Read our story {SVG['arrow']}</a>
    </div>
  </div>
</section>

<section class="worship-mosaic">
  <div class="wrap wm-head reveal">
    <div><p class="kicker">Sundays at Higher Ground</p><h2>Worship that <em>moves</em> us</h2></div>
    <div class="wm-side"><p>Live music, heartfelt praise and a family of all nations. Come as you are.</p>
      <a class="btn btn-gold" href="services.html">Plan your visit</a></div>
  </div>
  <div class="wm-row"><figure class="wm-tile"><img src="assets/img/praise-team-joy.jpg" alt="Praise team member smiling on stage during worship" loading="lazy"></figure><figure class="wm-tile"><img src="assets/img/saxophone.jpg" alt="Saxophonist playing during worship" loading="lazy"></figure><figure class="wm-tile"><img src="assets/img/worship-hand-raised.jpg" alt="Worshipper with her hand raised" loading="lazy"></figure><figure class="wm-tile"><img src="assets/img/worship-host.jpg" alt="Worship host smiling on stage" loading="lazy"></figure><figure class="wm-tile"><img src="assets/img/worship-leader-point.jpg" alt="Worship leader pointing upward as she sings" loading="lazy"></figure></div>
</section>

<section class="section light">
  <div class="wrap pastors-teaser reveal">
    <div class="pt-photos" data-depth>
      <img src="{U}2024/10/Pastor.jpg" alt="Pastor Ayoola Olulana" loading="lazy">
      <img src="{U}2024/10/Pastor-Remi.jpg" alt="Pastor Remi Olulana" loading="lazy">
    </div>
    <div>
      <p class="kicker">Our pastors</p>
      <h2>Pastors Ayo &amp; Remi Olulana</h2>
      <p>Pastor Ayo leads this generation with a practical message of holiness, hope, healing and forgiveness. He is the regional pastor of Region Eight of RCCG North America and Special Assistant to the Continental Overseer. Pastor Remi co-pastors Higher Ground and convenes <em>Mothers Pray</em>, an annual global prayer conference.</p>
      <a class="btn btn-ink" href="pastors.html">Meet our pastors</a>
    </div>
  </div>
</section>
{ig_rail(6, compact=True, light=False)}'''
page('index.html', 'Home', home)

# ---------------- ABOUT / STORY ----------------
s = C['story']
about = hero('About us', 'Our story', 'From a school cafeteria in 2004 to a flagship parish of RCCG in the United States.', 'img/minister-speaking.jpg') + f'''
<section class="section"><div class="wrap prose-split">
  <aside class="side-card">
    <p class="kicker">Since</p><p class="big-num">2004</p>
    <p>First service on Sunday, October 3, 2004, at Deep Creek Middle School, Essex, Maryland.</p>
    <hr><p class="kicker">Vision</p><p class="quote-sm">“Pressing Forward… Making Potentials Real”</p>
  </aside>
  <div class="prose">{paras(s[:1])}
    <h2>The church we are</h2>
    <ul class="ticks cols">
      <li>A church primarily consumed by the pursuit of God</li><li>A praying and worshipping church</li>
      <li>A church where everyone feels a part of the church</li><li>A church with very strong family values</li>
      <li>A church that identifies and releases the gifts in every person</li><li>A church of people who have discovered themselves</li>
      <li>A church of all nations</li><li>An evangelistic church</li>
      <li>A church whose men are role models — courteous, considerate, grounded, achievers</li><li>A church where women of virtue are raised</li>
      <li>A church that raises children who are grounded, confident, secure and polite</li>
    </ul>
    {paras(s[2:3])}
    <p class="invite">You are invited to worship with us!</p>
  </div>
</div></section>
<section class="section tint"><div class="wrap">
  <p class="kicker">What we believe</p>
  <h2 class="believe-h">The Bible is God's revealed will, and Jesus is the Son of God and Saviour of the world.</h2>
  <div class="vm">
    <div><p class="kicker">Vision</p><p class="statement">“Pressing Forward… Making Potentials Real”</p></div>
    <div><p class="kicker">Mission</p><p class="statement sm">{e(C['beliefs'][13])}</p></div>
  </div>
</div></section>
<section class="section"><div class="wrap cards two">
  <a class="card text" href="pastors.html"><div class="card-body"><span class="tag">Shepherds</span><h3>Our pastors</h3><p>Pastors Ayoola and Remi Olulana.</p></div></a>
  <a class="card text" href="get-involved.html"><div class="card-body"><span class="tag">Belong &amp; serve</span><h3>Get involved</h3><p>Ministries for every stage of life and departments to serve in.</p></div></a>
</div></section>'''
page('about.html', 'Our Story', about, 'About')


# ---------------- PASTORS ----------------
P = C['pastors']
pastors = hero('Our pastors', 'Shepherds of Higher Ground') + f'''
<section class="section"><div class="wrap">
  <article class="pastor">
    <img src="{U}2024/10/Pastor.jpg" alt="Pastor Ayoola Olulana" loading="lazy">
    <div class="prose"><p class="kicker">Senior &amp; Resident Pastor</p><h2>Pastor Ayoola Olulana</h2>{paras(P[:7])}{ig_handle("pastorayoolaolulana")}</div>
  </article>
  <article class="pastor rev">
    <img src="{U}2024/10/Pastor-Remi.jpg" alt="Pastor Remi Olulana" loading="lazy">
    <div class="prose"><p class="kicker">Co-Pastor</p><h2>Pastor Remi Olulana</h2>{paras(P[7:])}{ig_handle("pastoroluremiolulana")}</div>
  </article>
</div></section>'''
page('pastors.html', 'Our Pastors', pastors, 'About')


# ---------------- SERVICES ----------------
services = hero('Services', 'Join us this week', 'At one of our weekly services below — in person in Windsor Mill or online.', 'img/singer-worship.jpg') + f'''
<section class="section"><div class="wrap">
  <div class="svc-grid">
    <article class="svc feature"><p class="kicker">Every Sunday</p><h2>Sunday Services</h2>
      <ul class="sched"><li><span>First Service</span><b>8:30 AM</b></li><li><span>Sunday School</span><b>10:00 AM</b></li><li><span>Second Service</span><b>10:30 AM</b></li></ul>
      <p class="fine">The second service does not hold on the 1st Sunday of the month — join us for Thanksgiving Service instead.</p></article>
    <article class="svc"><img src="assets/img/worship-host.jpg" alt="" loading="lazy"><div><p class="kicker">Wednesdays</p><h3>Bible Study</h3><p class="when">7:00 PM</p></div></article>
    <article class="svc"><img src="assets/img/praise-team-joy.jpg" alt="" loading="lazy"><div><p class="kicker">1st Sunday of the month</p><h3>Thanksgiving Service</h3><p class="when">10:00 AM</p></div></article>
    <article class="svc"><img src="assets/img/worship-leader-point.jpg" alt="" loading="lazy"><div><p class="kicker">2nd Friday of the month</p><h3>Solution Night</h3><p class="when">8:00 – 11:00 PM</p></div></article>
  </div>
</div></section>'''
page('services.html', 'Services', services, 'Services')

# ---------------- MINISTRIES / DEPARTMENTS ----------------
def desc_html(t):
    if '•' in t:
        return '<ul class="ticks">' + ''.join(f'<li>{e(x.strip())}</li>' for x in t.split('•') if x.strip()) + '</ul>'
    return f'<p>{e(t)}</p>'

def feature_list(items, fix=None):
    out = []
    for i, m in enumerate(items):
        d = m['desc']
        if fix and m['slug'] in fix: d = fix[m['slug']]
        rev = ' rev' if i % 2 else ''
        out.append(f'''<article class="feature-row{rev}" id="{m['slug']}">{ph(m['slug'])}<div><h2>{e(m['name'])}</h2>{desc_html(d)}{ig_handle('hga_reveille') if m['slug']=='reveille-ministry' else ''}</div></article>''')
    return ''.join(out)

# Short one-line summaries (the full write-ups in content.json were long, and some were duplicated or empty)
MIN_BLURB = {
 'childrens-ministry': ('Kids', 'Raising godly, confident children who know and love God.'),
 'teenagers-ministry': ('Teens', 'Walking with teenagers as they grow in faith.'),
 'mens-ministry': ('Gideon Army', 'Helping men live out their calling as priests and kings.'),
 'womens-ministry': ('Women', 'Women growing together in faith, friendship and virtue.'),
 'reveille-ministry': ('Young adults', 'Young adults waking up and rising in wisdom and faith.'),
}
DEPT_BLURB = {
 'higher-ground-assembly-choir': 'Leads the church into God\'s presence through music.',
 'evangelism-department': 'Takes the gospel out — “Go ye” in action.',
 'men-of-david': 'The prayer group of the church.',
 'audio-visual-multimedia': 'Sound, video and livestream for every service.',
 'the-ushering-department': 'Keeps order and reverence in every service.',
 'kingdom-police-department': 'Parking, traffic and safety for our members.',
 'sunday-school-department': 'Teaches the Word in Sunday School classes.',
 'publication-department': 'Shares the gospel through print.',
 'the-finance-department': 'Budgets and stewardship with church leadership.',
 'the-protocol-department': 'Serves pastors and visiting ministers.',
 'transportation-department': 'Gets people to church to worship.',
 'the-community-outreach-department': 'Shows Christ\'s love by serving our neighbours.',
 'the-welcoming-department': 'A warm welcome for every first-time guest.',
 'childrens-church': 'Inspires young children to reach their potential.',
 'drama-department': 'Tells God\'s story on stage.',
 'higher-ground-assembly-choir-2': 'Leads worship in songs, hymns and psalms.',
}
mins = ''.join(f'''<article class="min-tile" id="{m['slug']}"><span class="min-tag">{MIN_BLURB[m['slug']][0]}</span><h3>{e(m['name'])}</h3><p>{MIN_BLURB[m['slug']][1]}</p></article>''' for m in C['ministries'])
depts = ''.join(f'''<article class="dept-tile" id="{m['slug']}"><img src="{m['img']}" alt="" loading="lazy"><div><h3>{e(m['name']).replace('/', ' / ')}</h3><p>{DEPT_BLURB[m['slug']]}</p></div></article>''' for m in C['departments'])
involved = hero('Get involved', 'Find where you belong', 'A ministry for every stage of life, and sixteen departments where you can serve with your gifts.', 'img/outreach-team.jpg') + f'''
<section class="section"><div class="wrap">
  <div class="sec-head reveal"><div><p class="kicker">Belong</p><h2>Ministries</h2></div><p class="sec-note">Every age and season has a home at Higher Ground.</p></div>
  <div class="min-grid">{mins}</div>
</div></section>
<section class="section light"><div class="wrap">
  <div class="sec-head reveal"><div><p class="kicker">Serve</p><h2>Departments</h2></div><p class="sec-note">Sixteen teams keep the house of God running.</p></div>
  <div class="dept-grid">{depts}</div>
  <div class="join-cta"><div><h3>Ready to join a ministry or department?</h3><p>Tell us where you'd like to serve and we'll connect you with the leader.</p></div><a class="btn btn-ink" href="contact.html">Get in touch</a></div>
</div></section>'''
page('get-involved.html', 'Get Involved', involved, 'Get Involved')



prayer = hero('Prayer request', 'We would be honoured to pray with you', 'Share your request and our prayer team will stand with you in faith.', 'img/prayer-hand.jpg') + f'''
<section class="section"><div class="wrap form-wrap narrow">{form([('text','name','Name',True),('email','email','Email',True),('tel','phone','Phone',False),('textarea','request','Prayer request',True)], 'Send prayer request', 'Your request is kept between you and the pastoral team.', subject='Prayer request', thanks='Thank you — we received your prayer request and will be praying with you.')}</div></section>
<section class="section tint"><div class="wrap">
  <div class="prayer-box"><p class="kicker">New to faith? A prayer to receive Christ</p><p class="prayer">Lord, thank you for loving me and coming to earth to show us the way. I believe You died to pay for my sin and you were raised from the dead to give me eternal life. I want to turn from my sin and place my faith in You right now. Please come into my life and be my Savior and Lord. Show me how to live and help me to follow You always. In Your name I pray. Amen.</p>
  <p class="fine">Prayed this for the first time? Tell us in the form above — we would love to celebrate with you and help you take your next steps.</p></div>
</div></section>'''
page('prayer.html', 'Prayer Request', prayer, 'Prayer')



give = hero('Give', 'It is more blessed to give than to receive', 'Acts 20:35', 'img/worship-leader-bw.jpg') + f'''
<section class="section"><div class="wrap give">
  <div class="give-card"><p class="kicker">Online donation</p><h2>Fast and secure online giving</h2><p>Support the work of the ministry through tithes, offerings and seeds.</p>
  <a class="btn btn-gold lg" href="{GIVE}" target="_blank" rel="noopener">Donate now</a></div>
  <div class="give-alt"><h3>Other ways to give</h3><p>Give in person during any of our services, or contact the church office at <a href="tel:{PHONE}">{PHONE}</a>.</p></div>
</div></section>'''
page('give.html', 'Give', give, '')

contact = hero('Contact', 'We would love to hear from you') + f'''
<section class="section"><div class="wrap contact-grid">
  <div class="contact-info">
    <div><p class="kicker">Address</p><p>RCCG Higher Ground Assembly<br>2021 Lord Baltimore Drive<br>Windsor Mill, MD 21244</p></div>
    <div><p class="kicker">Telephone</p><p><a href="tel:{PHONE}">{PHONE}</a> (Office)</p></div>
    <div><p class="kicker">Fax</p><p>{FAX}</p></div>
    <div><p class="kicker">Follow</p><div class="socials dark"><a href="{FB}" aria-label="Facebook" target="_blank" rel="noopener">{SVG['fb']}</a><a href="{YT}" aria-label="YouTube" target="_blank" rel="noopener">{SVG['yt']}</a><a href="{IG}" aria-label="Instagram" target="_blank" rel="noopener">{SVG['ig']}</a></div></div>
  </div>
  <div class="form-wrap">{form([('text','name','Name',True),('email','email','Email',True),('tel','phone','Phone',True),('textarea','message','Message',True)], 'Send message', subject='Contact message', thanks='Thank you — we received your message and will be in touch soon.')}</div>
</div></section>'''
page('contact.html', 'Contact', contact, 'Contact')

os.makedirs(OUT + '/assets', exist_ok=True)
shutil.copy('style.css', OUT + '/assets/style.css')
shutil.copy('site.js', OUT + '/assets/site.js')
shutil.copytree('img', OUT + '/assets/img', dirs_exist_ok=True)
print(sorted(os.listdir(OUT)))
