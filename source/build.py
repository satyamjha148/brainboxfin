"""Builds the static Brainbox site into the project root from content/*.html. Run: python3 tools/build.py"""
import os, re, shutil, html
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content'); D = os.path.abspath(ROOT)  # output straight into project root (Vercel serves root index.html)
SITE = 'https://brainboxfin.com'
EMAIL = 'contact@brainboxfin.com'
LINKEDIN = 'https://www.linkedin.com/company/brainbox-consultancy'
CITIES = 'Delhi, Bangalore, Dehradun, Bhubaneshwar'
WA_NUMBER = '91XXXXXXXXXX'   # <-- REPLACE with the real WhatsApp number: country code + number, digits only

ICONS = {
 'structure':'<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
 'wealth':'<polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/>',
 'audit':'<path d="M9 11l2 2 4-4"/><rect x="4" y="3" width="16" height="18" rx="2"/>',
 'reg':'<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
 'post':'<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18"/>',
 'ip':'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
 'start':'<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
 'kpo':'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6M16 4.5a3.5 3.5 0 0 1 0 7M18 14c2.2.6 3.5 2.4 3.5 5"/>',
 'other':'<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
}
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
def ico(k): return f'<svg viewBox="0 0 24 24">{ICONS[k]}</svg>'

# slug -> title, and groups mirror the original navigation
T = {
 'business-structuring':'Business Structuring','business-plan':'Business Plan','feasibility-assessment':'Feasibility Assessment',
 'types-of-registration':'Types of Registration','business-restructuring':'Business Restructuring',
 'portfolio-wealth-management':'Portfolio & Wealth Management',
 'audit-services':'Audit Services','gst-audit':'GST Audit','statutory-audit':'Statutory Audit','tax-audit':'Tax Audit',
 'business-registrations':'Business Registrations','company-incorporation':'Company Incorporation','limited-liability-partnership-llp-incorporation':'Limited Liability Partnership (LLP) Incorporation',
 'partnership':'Partnership','huf':'HUF','sole-proprietorship':'Sole Proprietorship','an-entity-with-foreign-shareholding':'An Entity with Foreign Shareholding',
 'nbfc-registrations':'NBFC Registrations','nidhi-company':'Nidhi Company','section-8-not-for-profit-entity':'Section 8 – Not for Profit Entity','chit-fund-company':'Chit Fund Company',
 'post-incorporation-services':'Post Incorporation Services','accounting-and-bookkeeping':'Accounting and Bookkeeping','foreign-direct-investment-compliances':'Foreign Direct Investment Compliances',
 'statutory-compliances':'Statutory Compliances','taxation':'Taxation',
 'intellectual-property-rights':'Intellectual Property Rights',
 'start-up-services':'Start-up Services','msme-registrations':'MSME Registrations','startup-india-registration':'Startup India Registration',
 'kpo-services':'KPO Services','payroll-outsourcing':'Payroll Outsourcing','virtual-cfo':'Virtual CFO',
 'other-registrations':'Other Registrations','state-licenses':'State Licenses','gst-registrations':'GST Registrations',
}
GROUPS = [  # (slug, icon, children)
 ('business-structuring','structure',['business-plan','feasibility-assessment','types-of-registration','business-restructuring']),
 ('portfolio-wealth-management','wealth',[]),
 ('audit-services','audit',['gst-audit','statutory-audit','tax-audit']),
 ('business-registrations','reg',['company-incorporation','limited-liability-partnership-llp-incorporation','partnership','huf','sole-proprietorship','an-entity-with-foreign-shareholding','nbfc-registrations','nidhi-company','section-8-not-for-profit-entity','chit-fund-company']),
 ('post-incorporation-services','post',['accounting-and-bookkeeping','foreign-direct-investment-compliances','statutory-compliances','taxation']),
 ('intellectual-property-rights','ip',[]),
 ('start-up-services','start',['msme-registrations','startup-india-registration']),
 ('kpo-services','kpo',['payroll-outsourcing','virtual-cfo']),
 ('other-registrations','other',['state-licenses','gst-registrations']),
]
PARENT = {c:g[0] for g in GROUPS for c in g[2]}
GICON = {g[0]:g[1] for g in GROUPS}
POST_SLUG = 'schemes-for-penalty-waivers-for-companies-llp'
POST_TITLE = 'Schemes for Penalty Waivers for Companies & LLP'
def norm(s): return re.sub(r'[^a-z0-9]','',html.unescape(s).lower().replace('&amp;','and'))
ALIAS = {'typeofregistration':'types-of-registration','startupindiaregistration':'startup-india-registration','section8notforprofitentity':'section-8-not-for-profit-entity'}
BYNORM = {norm(v):k for k,v in T.items()}; BYNORM.update(ALIAS)

def read(slug):
    p = os.path.join(C, slug.replace('/','_')+'.html')
    return wrap_bare(open(p).read()) if os.path.exists(p) else ''
BLOCK = re.compile(r'^</?(p|h\d|ul|ol|li|table|tbody|tr|td|th|div)\b')
def wrap_bare(t):
    out, buf = [], []
    def fl():
        if buf: out.append('<p>' + '<br>'.join(buf) + '</p>'); buf.clear()
    for l in t.split('\n'):
        l = l.strip()
        if not l: continue
        if BLOCK.match(l): fl(); out.append(l)
        else: buf.append(l)
    fl()
    return '\n'.join(out)
def esc(s): return html.escape(s, quote=True)

# ---------- content transforms ----------
BUL = re.compile(r'^(?:&#8211;|&ndash;|–|-)\s*')
NUM = re.compile(r'^(\d+)\.\s+')
def lists_from_br(body):
    def conv(m):
        inner = m.group(1)
        if '<br>' not in inner: return m.group(0)
        lines = [l.strip() for l in re.split(r'<br\s*/?>', inner)]
        out, buf, kind = [], [], None
        def flush():
            nonlocal buf, kind
            if not buf: return
            if kind in ('ul','ol') and len(buf) >= 2:
                if kind == 'ul': out.append('<ul>'+''.join(f'<li>{BUL.sub("",l)}</li>' for l in buf)+'</ul>')
                else:
                    start = int(NUM.match(buf[0]).group(1)) - 1
                    out.append(f'<ol style="--start:{start}">'+''.join(f'<li>{NUM.sub("",l)}</li>' for l in buf)+'</ol>')
            else:
                out.append('<p>'+'<br>'.join(buf)+'</p>')
            buf, kind = [], None
        for l in lines:
            if not l: continue
            k = 'ul' if BUL.match(l) else 'ol' if NUM.match(l) else 'p'
            if k != kind: flush(); kind = k
            buf.append(l)
        flush()
        return ''.join(out)
    return re.sub(r'<p>([\s\S]*?)</p>', conv, body)
def tables(body):
    def conv(m):
        t = m.group(0)
        t = re.sub(r'<tr>([\s\S]*?)</tr>', lambda r: '<tr>'+r.group(1).replace('<td>','<th>').replace('</td>','</th>')+'</tr>', t, count=1)
        return f'<div class="tw">{t}</div>'
    return re.sub(r'<table>[\s\S]*?</table>', conv, body)
def clean_prose(body):
    body = lists_from_br(body); body = tables(body)
    body = re.sub(r'<h3>\s*(?:<em>\s*<br>\s*</em>\s*)?', '<h3>', body)
    body = re.sub(r'<h[23]>(?:\s|<br>|<strong>|</strong>|<em>|</em>)*</h[23]>', '', body)
    body = re.sub(r'<a href="https?://brainboxfin.com/([^"]*)">', lambda m: f'<a href="@@{m.group(1).strip("/")}">', body)
    return body
def first_p(body, n=118):
    t = ''
    for m in re.finditer(r'<p>([\s\S]*?)</p>', body):
        t = html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))); t = re.sub(r'\s+', ' ', t).strip()
        t = re.sub(r'^Background:\s*', '', t)
        if len(t) > 40: break
    if len(t) <= n: return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:.') + '…'

# ---------- layout ----------
MARK = ('<svg viewBox="0 0 940 1280" class="mark" aria-hidden="true"><rect x="0" y="0" width="258" height="1280" fill="#333"/>'
        '<rect x="0" y="1146" width="940" height="134" fill="#333"/><rect x="382" y="0" width="558" height="1086" fill="#0f938b"/>'
        '<path d="M382 447a288 288 0 0 1 0 577z" fill="#fff"/><path d="M382 447v577" stroke="#fff" stroke-width="2"/></svg>')
# simpler faithful logo: half-disc cut-out in the teal block
MARK = ('<svg viewBox="0 0 940 1280" class="mark" aria-hidden="true"><path fill="#333" d="M0 0h258v1146h682v134H0z"/>'
        '<path fill="#0f938b" d="M382 0h558v1086H382V1024a288.5 288.5 0 0 0 0-577z"/></svg>')
WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16.01 3C8.83 3 3 8.83 3 16c0 2.29.6 4.52 1.74 6.49L3 29l6.68-1.75A12.97 12.97 0 0 0 16.01 29C23.18 29 29 23.17 29 16S23.18 3 16.01 3zm0 23.8c-1.94 0-3.84-.52-5.5-1.5l-.4-.23-3.97 1.04 1.06-3.87-.26-.4A10.77 10.77 0 0 1 5.2 16c0-5.95 4.86-10.8 10.81-10.8S26.8 10.05 26.8 16s-4.85 10.8-10.79 10.8zm5.93-8.08c-.33-.16-1.92-.95-2.22-1.05-.3-.11-.51-.16-.73.16-.22.33-.84 1.05-1.03 1.27-.19.22-.38.24-.7.08-.33-.16-1.37-.5-2.6-1.6-.96-.86-1.6-1.91-1.8-2.24-.19-.33-.02-.5.14-.66.15-.15.33-.38.49-.57.16-.19.22-.33.33-.54.11-.22.05-.41-.03-.57-.08-.16-.73-1.76-1-2.4-.26-.63-.53-.54-.73-.55h-.62c-.22 0-.57.08-.87.41-.3.33-1.14 1.11-1.14 2.7s1.17 3.13 1.33 3.35c.16.22 2.3 3.5 5.57 4.92.78.34 1.38.54 1.86.69.78.25 1.49.21 2.05.13.63-.09 1.92-.78 2.19-1.54.27-.76.27-1.4.19-1.54-.08-.14-.3-.22-.62-.38z"/></svg>'

def head(title, desc, depth, path):
    R = '../'*depth
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0f938b"><link rel="canonical" href="{SITE}/{path}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,{esc(MARK.replace('#','%23').replace('<','%3C').replace('>','%3E').replace('"',"'"))}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}assets/style.css">
<script>document.documentElement.classList.add('js')</script></head>'''

def L(R, slug):
    if not slug: return R + 'index.html'
    return ('pages/' if R == '' else '') + slug + '.html'

def shell(title, desc, depth, path, body, topic=''):
    R = '../'*depth
    mega = ''.join(f'<div><h5><a href="{L(R,g[0])}">{esc(T[g[0]])}</a></h5><ul>' + ''.join(f'<li><a href="{L(R,c)}">{esc(T[c])}</a></li>' for c in g[2]) + '</ul></div>' for g in GROUPS)
    drawer_sv = ''.join((f'<details><summary>{esc(T[g[0]])}</summary>' + f'<a href="{L(R,g[0])}">Overview</a>' + ''.join(f'<a href="{L(R,c)}">{esc(T[c])}</a>' for c in g[2]) + '</details>') if g[2] else f'<a href="{L(R,g[0])}">{esc(T[g[0]])}</a>' for g in GROUPS)
    def on(p): return ' class="on"' if path.startswith(p) and p else ''
    nav = f'''<body data-topic="{esc(topic)}"><div class="ambient" aria-hidden="true"><svg class="shape rings r1" viewBox="0 0 600 600" aria-hidden="true" data-par="-.05"><g fill="none" stroke="currentColor"><circle cx="300" cy="300" r="70"/><circle cx="300" cy="300" r="130"/><circle cx="300" cy="300" r="190"/><circle cx="300" cy="300" r="250"/><circle cx="300" cy="300" r="295" stroke-dasharray="2 8"/></g><g class="orb-spin"><circle cx="300" cy="50" r="9" class="planet"/></g><g class="orb-spin s2"><circle cx="300" cy="170" r="5" fill="currentColor"/></g></svg><i class="shape hd a" data-par=".04"></i><svg class="shape dots d1" viewBox="0 0 200 200" aria-hidden="true" data-par=".03"><defs><pattern id="dp1" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="2" fill="currentColor"/></pattern></defs><rect width="200" height="200" fill="url(#dp1)"/></svg><i class="shape hd gold b" data-par="-.03"></i><svg class="shape rings r2" viewBox="0 0 600 600" aria-hidden="true" data-par=".05"><g fill="none" stroke="currentColor"><circle cx="300" cy="300" r="70"/><circle cx="300" cy="300" r="130"/><circle cx="300" cy="300" r="190"/><circle cx="300" cy="300" r="250"/><circle cx="300" cy="300" r="295" stroke-dasharray="2 8"/></g><g class="orb-spin"><circle cx="300" cy="50" r="9" class="planet"/></g><g class="orb-spin s2"><circle cx="300" cy="170" r="5" fill="currentColor"/></g></svg><i class="shape hd c" data-par="-.04"></i><svg class="shape dots d2" viewBox="0 0 200 200" aria-hidden="true" data-par="-.03"><defs><pattern id="dp2" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="2" fill="currentColor"/></pattern></defs><rect width="200" height="200" fill="url(#dp2)"/></svg><i class="shape qc d" data-par=".03"></i></div>
<div class="topbar"><div class="wrap"><div class="l"><span><a href="mailto:{EMAIL}">{EMAIL}</a></span><span>{CITIES}</span></div><span><i class="dot"></i>24 / 7 · 365 days</span></div></div>
<header class="nav"><div class="wrap"><div class="nav-in">
<a class="brand" href="{R}index.html" aria-label="Brainbox home">{MARK}<span>Brainbox<small>Consultancy</small></span></a>
<ul class="menu">
<li><a href="{R}index.html"{' class="on"' if path=='' else ''}>Home</a></li>
<li><a href="{L(R,'about')}"{on('about')}>About</a></li>
<li class="has-mega"><button type="button" aria-haspopup="true">Services <svg width="10" height="10" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 3.5l3 3 3-3"/></svg></button><div class="mega">{mega}</div></li>
<li><a href="{L(R,'blog')}"{on('blog')}>Blog</a></li>
<li><a href="{L(R,'testimonials-from-our-valued-clients')}"{on('testimonials')}>Testimonials</a></li>
<li><a href="{L(R,'contact')}"{on('contact')}>Contact</a></li>
</ul>
<a class="btn btn-p btn-s" href="{L(R,'contact')}">Hire us {ARROW}</a>
<button class="burger" aria-label="Menu" aria-expanded="false"><i></i><i></i></button>
</div></div></header>
<nav class="drawer" aria-label="Mobile"><a href="{R}index.html">Home</a><a href="{L(R,'about')}">About Us</a><details><summary>Our Services</summary>{drawer_sv}</details><a href="{L(R,'blog')}">Blog</a><a href="{L(R,'testimonials-from-our-valued-clients')}">Testimonials</a><a href="{L(R,'contact')}">Contact Us</a><a class="btn btn-p" href="{L(R,'contact')}">Hire us {ARROW}</a></nav>
<main>{body}</main>'''
    foot = f'''<footer><div class="wrap"><div class="fgrid">
<div><a class="brand" href="{R}index.html">{MARK}<span>Brainbox<small>Consultancy</small></span></a><p>Integrated service consultancy firm focussed on Financial and Accountancy Services, Corporate Laws, Securities Laws and more. Since 2010.</p></div>
<div><h5>Menu</h5><ul><li><a href="{R}index.html">Home</a></li><li><a href="{L(R,'about')}">About Us</a></li><li><a href="{L(R,'blog')}">Blog</a></li><li><a href="{L(R,'testimonials-from-our-valued-clients')}">Testimonials</a></li><li><a href="{L(R,'contact')}">Contact Us</a></li></ul></div>
<div><h5>Services</h5><ul>{''.join(f'<li><a href="{L(R,g[0])}">{esc(T[g[0]])}</a></li>' for g in GROUPS[:6])}</ul></div>
<div><h5>Reach us</h5><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></li><li><span style="font-size:14.5px">{CITIES}</span></li></ul></div>
</div><div class="fbot"><span>© 2026 Brainbox Consultancy. All rights reserved.</span><span>Established 2010 · Bangalore HQ</span></div></div></footer>
<div class="wa" data-number="{WA_NUMBER}"><a class="wa-btn" href="https://wa.me/{WA_NUMBER}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">{WA_SVG}</a><div class="wa-tip">Chat with us on WhatsApp<small>We reply quickly, 24 / 7</small></div></div>
<script src="{R}assets/main.js"></script></body></html>'''
    return head(title, desc, depth, path) + nav + foot

def write(path, content):
    out = os.path.join(D, 'pages', path + '.html') if path else os.path.join(D, 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w').write(content)

def fix_links(s, R): return re.sub(r'href="@@([^"]*)"', lambda m: f'href="{L(R, m.group(1))}"', s)
def rv(i=0): return f' rv" style="--d:{i*0.08:.2f}s'

def svc_card(slug, R, i=0, cls='', desc=None):
    g = GICON.get(slug, GICON.get(PARENT.get(slug,''),'reg'))
    d = desc if desc is not None else first_p(read(slug))
    return f'<a class="card rv {cls}" style="--d:{i*0.07:.2f}s" href="{L(R,slug)}"><span class="wm" aria-hidden="true">{ico(g)}</span><div class="top"><div class="ico">{ico(g)}</div><span class="num">{i+1:02d}</span></div><h3>{esc(T[slug])}</h3><p>{esc(d)}</p><span class="more">Explore {ARROW}</span></a>'

def phero(title, crumbs, lead=''):
    cr = '<a href="@@">Home</a>' + ''.join(f'<span>{c}</span>' for c in crumbs)
    return f'<section class="phero"><div class="wrap"><div class="pbanner"><div class="phero-art" aria-hidden="true">{MARK}</div><i class="orb o1"></i><i class="orb o2"></i><nav class="crumbs">{cr}</nav><h1>{title}</h1>{f"<p class=lead>{lead}</p>" if lead else ""}</div></div></section>'

# ---------- pages ----------
def home():
    R = ''
    names = [T[g[0]] for g in GROUPS] + [T[c] for g in GROUPS for c in g[2]]
    marquee = ''.join(f'<span>{esc(n)}</span>' for n in names[:22])
    cards = ''
    for i, g in enumerate(GROUPS):
        cards += svc_card(g[0], R, i, 'wide' if i == 0 else '')
    tests = parse_tests()
    tc = ''.join(f'<div class="tcard rv" style="--d:{i*.1:.1f}s"><div class="q">“</div><div class="stars">★★★★★</div><h3>{esc(t[0])}</h3><p>{esc(t[2])}</p><div class="who"><i>{esc(t[3][0])}</i><div>{esc(t[3])}<small>{esc(t[1])}</small></div></div></div>' for i, t in enumerate(tests))
    body = f'''
<section class="hcar" aria-roledescription="carousel" aria-label="Brainbox highlights"><div class="hc-view"><div class="hc-track">
<article class="hc on"><div class="hc-photo"><img src="assets/img/slider1.jpg" alt="Team of trusted and experienced professionals" style="object-position:46% 18%"></div><div class="hc-copy"><span class="eyebrow">Since 2010</span><h1>Team of <em>trusted</em> and experienced professionals</h1><p class="lead">We bring the proper people along to challenge established thinking and drive transformation.</p><div class="cta-row"><a class="btn btn-gold" href="pages/contact.html">Hire us {ARROW}</a><a class="btn btn-ol" href="pages/testimonials-from-our-valued-clients.html">Read More</a></div></div></article>
<article class="hc warm"><div class="hc-photo hc-brand"><i></i><i></i><i></i>{MARK}</div><div class="hc-copy"><span class="eyebrow">Customer first</span><h1>We build <em>customer centric</em> culture</h1><p class="lead">Start creating your own reality today with startup and you'll see the results shortly! Make your dreams come true and be successful!</p><div class="cta-row"><a class="btn btn-dark" href="pages/contact.html">Hire us {ARROW}</a><a class="btn btn-ol2" href="pages/start-up-services.html">Read More</a></div></div></article>
<article class="hc"><div class="hc-photo"><img src="assets/img/slider3.jpg" alt="Client confidentiality" style="object-position:86% 18%" loading="lazy"></div><div class="hc-copy"><span class="eyebrow">Confidential</span><h1>We take client <em>confidentiality</em> very seriously</h1><p class="lead">We bring the right people together to challenge established thinking and drive transformation.</p><div class="cta-row"><a class="btn btn-gold" href="pages/contact.html">Hire us {ARROW}</a><a class="btn btn-ol" href="pages/about.html">Read More</a></div></div></article>
</div></div>
<div class="wrap hc-ctrl"><div class="hc-dots" role="tablist"><button class="on" aria-label="Slide 1"><i></i></button><button aria-label="Slide 2"><i></i></button><button aria-label="Slide 3"><i></i></button></div>
<div class="hc-facts"><span><b>2010</b> Established</span><span><b>4</b> Cities</span><span><b>24/7</b> 365 days</span></div>
<div class="hc-arrows"><button class="prev" aria-label="Previous slide">{ARROW}</button><button class="next" aria-label="Next slide">{ARROW}</button></div></div></section>
<section class="pillars"><div class="wrap"><div class="vals">
<div class="val rv"><span class="vi">{ico("structure")}</span><h3>Team of trusted and experienced professionals</h3><p>We bring the proper people along to challenge established thinking and drive transformation.</p><a href="pages/about.html">Read More {ARROW}</a></div>
<div class="val rv" style="--d:.1s"><span class="vi">{ico("start")}</span><h3>We build customer centric culture</h3><p>Start creating your own reality today with startup and you'll see the results shortly! Make your dreams come true and be successful!</p><a href="pages/start-up-services.html">Read More {ARROW}</a></div>
<div class="val rv" style="--d:.2s"><span class="vi">{ico("ip")}</span><h3>We take client confidentiality very seriously</h3><p>We bring the right people together to challenge established thinking and drive transformation.</p><a href="pages/about.html">Read More {ARROW}</a></div>
</div></div></section>
<div class="marquee" aria-hidden="true"><div>{marquee}</div></div>
<section><div class="wrap"><div class="sec-h"><div><span class="eyebrow rv">What we offer</span><h2 class="rv">Everything your business needs, <em>in one place</em></h2></div><a class="btn btn-g rv" href="pages/our-services.html">All services {ARROW}</a></div>
<div class="grid bento">{cards}</div></div></section>
<section class="dark-sec"><div class="wrap"><i class="orb o1"></i><i class="orb o2"></i><div class="stats">
<div class="stat rv"><b data-count="2010" data-from="1990">2010</b><span>Year established</span></div>
<div class="stat rv" style="--d:.1s"><b data-count="4">4</b><span>Offices across India</span></div>
<div class="stat rv" style="--d:.2s"><b data-count="9">9</b><span>Service areas</span></div>
<div class="stat rv" style="--d:.3s"><b>24/7</b><span>365 days of support</span></div></div></div></section>
<section><div class="wrap split"><div><span class="eyebrow rv">About</span><h2 class="rv" style="margin-top:18px">Brainebox Consultancy, <em>established in 2010</em></h2>
<p class="rv">Brainebox Consultancy, established in 2010, is an integrated service consultancy firm focussed on Financial and Accountancy Services, Corporate Laws, Securities Laws, Inbound and Outbound Investment, Legal Due Diligence, Transaction documents, Joint Ventures, Foreign Collaborations, Technology Transfers, Mergers and Acquisitions, Listings and Capital Market Transactions.</p>
<a class="btn btn-p rv" style="margin-top:28px" href="pages/about.html">More about us {ARROW}</a></div>
<div class="duo rv"><div class="about-art"><img src="assets/img/slider1.jpg" alt="Brainbox team" loading="lazy" style="object-position:46% 20%"></div><div class="about-art b2"><img src="assets/img/slider3.jpg" alt="Brainbox professional" loading="lazy" style="object-position:84% 20%"></div><div class="badge">{MARK}<span>Headquartered in Bangalore<small>Delhi · Dehradun · Bhubaneshwar</small></span></div></div></div></section>
<section class="mint-sec"><div class="wrap"><div class="sec-h"><div><span class="eyebrow rv">Clients</span><h2 class="rv">Testimonials from our <em>valued clients</em></h2></div><a class="btn btn-g rv" href="pages/testimonials-from-our-valued-clients.html">See all {ARROW}</a></div><div class="tests">{tc}</div></div></section>
<section style="padding-bottom:0"><div class="wrap"><div class="band rv"><img class="bandbg" src="assets/img/slider3.jpg" alt="" loading="lazy"><div class="bt"><h2>Let’s deliver the <em>right solution</em> for your business.</h2><div class="cta-row"><a class="btn btn-gold" href="pages/contact.html">Contact us {ARROW}</a><a class="btn btn-ol" href="mailto:{EMAIL}">Call us / Email</a></div></div></div></div></section>
<section><div class="wrap"><div class="sec-h"><div><span class="eyebrow rv">Latest news</span><h2 class="rv">From the <em>blog</em></h2></div><a class="btn btn-g rv" href="pages/blog.html">All posts {ARROW}</a></div>{post_card(R)}</div></section>'''
    write('', shell('Brainbox Consultancy — Financial, Corporate & Compliance Services', 'Brainbox Consultancy, established in 2010, is an integrated service consultancy firm focussed on Financial and Accountancy Services, Corporate Laws and Securities Laws.', 0, '', body))

def post_card(R):
    desc = first_p(read(POST_SLUG), 200)
    return f'<a class="post rv" href="{L(R,POST_SLUG)}"><div class="pic">{MARK.replace("#333","#fff").replace("#0f938b","rgba(255,255,255,.55)")}</div><div class="txt"><div class="meta"><span>Aug 24, 2020</span><span>Companies Act and SEBI</span></div><h3>{esc(POST_TITLE)}</h3><p>{esc(desc)}</p><span class="more">Read More {ARROW}</span></div></a>'

def parse_tests():
    t = read('testimonials-from-our-valued-clients')
    t = re.sub(r'<[^>]+>', '\n', t); t = html.unescape(t)
    lines = [l.strip() for l in t.split('\n') if l.strip()]
    out = []; i = 0
    while i < len(lines):
        if re.match(r'^[A-Z][a-z]+ \d+, \d{4}$', lines[i]) and i >= 1 and i+2 < len(lines):
            out.append((lines[i-1], lines[i], lines[i+1], lines[i+2])); i += 3
        else: i += 1
    return out

def about():
    R = '../'; b = clean_prose(read('about'))
    cards = ''.join(f'<div class="crow rv" style="--d:{i*.08:.2f}s"><div class="ico">{ico("structure")}</div><div><h4>{h}</h4><p>{c}</p></div></div>' for i, (h, c) in enumerate([('Headquarters','Bangalore'),('Branches','Delhi, Dehradun and Bhubaneshwar'),('Associates','Representing us in all the major cities of India'),('Leadership','Management with previous experience in Big 4 consultancy firms')]))
    body = phero('About <em>Us</em>', ['About Us'], '') + f'''<div class="wrap layout"><div class="prose rv">{b}</div><aside class="aside"><div class="photo rv"><img src="../assets/img/slider3.jpg" alt="Brainbox professional" style="object-position:84% 20%"></div>{cta_box('Brainbox Consultancy', R)}<div class="cinfo">{cards}</div></aside></div>'''
    write('about', shell('About Us — Brainbox Consultancy', first_p(read('about'), 155), 1, 'about/', fix_links(body, R)))

def cta_box(topic, R):
    return f'''<div class="box dark"><h4>Need help with {esc(topic)}?</h4><p>Talk to our team — we reply quickly, 24 / 7.</p><a class="btn btn-p" href="{L(R,'contact')}">Contact us {ARROW}</a><a class="btn btn-g" href="mailto:{EMAIL}">{EMAIL}</a></div>'''

def service(slug):
    R = '../'; title = T[slug]; body = clean_prose(read(slug)).replace('ASSET/', R + 'assets/')
    par = PARENT.get(slug); kids = next((g[2] for g in GROUPS if g[0] == slug), [])
    crumbs = []
    if par: crumbs.append(f'<a href="@@{par}">{esc(T[par])}</a>')
    crumbs.append(esc(title))
    extra = ''
    if kids or slug == 'business-registrations':
        # trailing short <p> lines that name sub-services -> cards / chips
        ps = re.findall(r'<p>([^<]{2,80})</p>', body); items = []
        for p in ps:
            if '.' in p[-3:] or ':' in p[-2:]: continue
            items.append(p)
        pat = re.compile(r'<p>(?:' + '|'.join(re.escape(x) for x in items) + r')</p>') if items else None
        linked, chips, seen = [], [], set()
        for x in items:
            k = BYNORM.get(norm(x))
            if k and k not in seen: seen.add(k); linked.append(k)
            elif not k: chips.append(x)
        for k in kids:
            if k not in seen: linked.append(k)
        if pat: body = pat.sub('', body)
        cs = ''.join(svc_card(k, R, i) for i, k in enumerate(linked))
        extra = f'<div class="sub"><h3>Explore {esc(title)}</h3><div class="grid">{cs}</div>'
        if chips:
            extra += '<h3 style="margin-top:34px">Also available on request</h3><div class="chips">' + ''.join(f'<a href="{L(R,'contact')}">{esc(c)}</a>' for c in chips) + '</div>'
        extra += '</div>'
    sib = [c for c in (next((g[2] for g in GROUPS if g[0] == par), []) if par else []) ]
    side = ''
    if sib:
        side = f'<div class="box"><h5>More in {esc(T[par])}</h5><ul>' + ''.join(f'<li><a class="{"on" if s == slug else ""}" href="{L(R,s)}">{esc(T[s])}{ARROW.replace("<svg","<svg width=14 height=14")}</a></li>' for s in sib) + '</ul></div>'
    else:
        side = f'<div class="box"><h5>Our services</h5><ul>' + ''.join(f'<li><a class="{"on" if g[0] == slug else ""}" href="{L(R,g[0])}">{esc(T[g[0]])}</a></li>' for g in GROUPS) + '</ul></div>'
    page = phero(esc(title), crumbs) + f'<div class="wrap layout"><div><div class="prose rv">{body}</div>{extra}</div><aside class="aside">{cta_box(title, R)}{side}</aside></div>'
    write(slug, shell(f'{title} — Brainbox Consultancy', first_p(read(slug), 155), 1, f'{slug}/', fix_links(page, R), topic=title))

def services_hub():
    R = '../'
    cards = ''.join(svc_card(g[0], R, i, 'wide' if i == 0 else '') for i, g in enumerate(GROUPS))
    body = phero('Our <em>Services</em>', ['Our Services']) + f'<div class="wrap" style="padding-bottom:100px"><div class="grid">{cards}</div></div>'
    write('our-services', shell('Our Services — Brainbox Consultancy', 'Business structuring, registrations, audit, post incorporation, IPR, start-up, KPO and other services.', 1, 'our-services/', fix_links(body, R)))

def blog():
    R = '../'
    body = phero('The <em>Blog</em>', ['Blog']) + f'<div class="wrap" style="padding-bottom:100px">{post_card(R)}</div>'
    write('blog', shell('Blog — Brainbox Consultancy', 'News and updates from Brainbox Consultancy.', 1, 'blog/', fix_links(body, R)))
    R = '../'; b = clean_prose(read(POST_SLUG))
    page = phero(esc(POST_TITLE), [f'<a href="@@blog">Blog</a>', 'Aug 24, 2020']) + f'<div class="wrap layout"><div class="prose rv"><div class="meta" style="margin-bottom:6px"><span>Aug 24, 2020</span><span>Companies Act and SEBI</span></div>{b}</div><aside class="aside">{cta_box("compliance", R)}</aside></div>'
    write(POST_SLUG, shell(f'{POST_TITLE} — Brainbox Consultancy', first_p(read(POST_SLUG), 155), 1, POST_SLUG+'/', fix_links(page, R), topic=POST_TITLE))

def testimonials():
    R = '../'
    tc = ''.join(f'<div class="tcard rv" style="--d:{i*.1:.1f}s"><div class="q">“</div><div class="stars">★★★★★</div><h3>{esc(t[0])}</h3><p>{esc(t[2])}</p><div class="who"><i>{esc(t[3][0])}</i><div>{esc(t[3])}<small>{esc(t[1])}</small></div></div></div>' for i, t in enumerate(parse_tests()))
    body = phero('Testimonials from our <em>valued clients</em>', ['Testimonials']) + f'<div class="wrap" style="padding-bottom:100px"><div class="tests">{tc}</div><div style="margin-top:40px"><a class="btn btn-p" href="mailto:{EMAIL}?subject=My%20testimonial">Submit Your Testimonial {ARROW}</a></div></div>'
    write('testimonials-from-our-valued-clients', shell('Testimonials — Brainbox Consultancy', 'Testimonials from our valued clients.', 1, 'testimonials-from-our-valued-clients/', fix_links(body, R)))

def contact():
    R = '../'
    def row(i, k, h, c): return f'<div class="crow rv" style="--d:{i*.08:.2f}s"><div class="ico">{ico(k)}</div><div><h4>{h}</h4>{c}</div></div>'
    info = (row(0,'structure','Our presence','<p>Bangalore | Delhi | Dehradun | Bhubneshwar</p>') +
            row(1,'reg','Email',f'<a href="mailto:{EMAIL}">{EMAIL}</a>') +
            row(2,'kpo','LinkedIn',f'<a href="{LINKEDIN}" target="_blank" rel="noopener">Brainbox Consultancy</a>') +
            row(3,'start','Availability','<p>24 / 7 · 365 days</p>'))
    form = f'''<form class="form rv" id="cform"><h3>Contact Form</h3>
<div class="f2"><div class="fld"><label for="first">Name — First *</label><input id="first" name="first" required autocomplete="given-name"></div><div class="fld"><label for="last">Last *</label><input id="last" name="last" required autocomplete="family-name"></div></div>
<div class="f2"><div class="fld"><label for="email">Email *</label><input id="email" name="email" type="email" required autocomplete="email"></div><div class="fld"><label for="phone">Phone Number</label><input id="phone" name="phone" type="tel" autocomplete="tel"></div></div>
<div class="fld"><label for="company">Company Name</label><input id="company" name="company" autocomplete="organization"></div>
<div class="fld"><label for="message">Comment or Message *</label><textarea id="message" name="message" required></textarea></div>
<div class="acts"><button class="btn btn-p" type="submit">Submit {ARROW}</button><button class="btn btn-g" id="cwa" type="button">Send on WhatsApp</button></div>
<p class="note">Submit opens a ready-to-send email to {EMAIL}.</p></form>'''
    body = phero('Contact <em>Us</em>', ['Contact Us'], 'Let’s deliver the right solution for your business.') + f'<div class="wrap" style="padding-bottom:100px"><div class="cgrid"><div class="cinfo">{info}</div>{form}</div></div>'
    write('contact', shell('Contact Us — Brainbox Consultancy', 'Bangalore, Delhi, Dehradun, Bhubaneshwar. contact@brainboxfin.com', 1, 'contact/', fix_links(body, R)))

if __name__ == '__main__':
    assert os.path.isdir(C) and os.listdir(C), 'content folder missing: ' + C
    home(); about(); services_hub(); blog(); testimonials(); contact()
    for slug in T: service(slug)
    print('built 43 pages into', D)
