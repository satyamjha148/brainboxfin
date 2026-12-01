"""One-off: pull body content of each live brainboxfin.com page into content/<slug>.html (cleaned)."""
import re, html, sys, os, urllib.request
SRC = sys.argv[1]  # dir containing downloaded pages/*.html
OUT = os.path.join(os.path.dirname(__file__), '..', 'content')
ALLOWED = {'h2','h3','h4','p','ul','ol','li','strong','em','table','tbody','tr','td','th','br','a'}
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.html'): continue
    s = open(os.path.join(SRC, f), errors='ignore').read()
    m = re.search(r'<main id="content">([\s\S]*?)</main>', s)
    if not m: continue
    m = m.group(1)
    i = m.find('col-md-9'); j = m.find('<aside', i)
    b = m[m.find('>', i)+1:j]
    b = re.sub(r'<!--[\s\S]*?-->', '', b)
    b = re.sub(r'<(form|script|style|noscript|figure(?=[^>]*wp-block-image))[\s\S]*?</\1>', '', b)
    b = re.sub(r'<div class="wpforms[\s\S]*', '', b)
    b = re.sub(r'<figure[^>]*>|</figure>|</?div[^>]*>|</?span[^>]*>|</?img[^>]*>|</?i[^>]*>|</?small[^>]*>|</?article[^>]*>', '', b)
    b = re.sub(r'<h1[^>]*>', '<h2>', b); b = b.replace('</h1>', '</h2>')
    b = re.sub(r'<h([56])[^>]*>', '<h4>', b); b = re.sub(r'</h[56]>', '</h4>', b)
    def clean(mo):
        tag = mo.group(2).lower()
        if tag not in ALLOWED: return ''
        if mo.group(1): return f'</{tag}>'
        if tag == 'a':
            h = re.search(r'href="([^"]*)"', mo.group(0)); return f'<a href="{h.group(1)}">' if h else '<a>'
        return f'<{tag}>'
    b = re.sub(r'<(/?)(\w+)[^>]*>', clean, b)
    b = re.sub(r'<(p|h\d)>\s*(<br>|\s)*</\1>', '', b)
    b = re.sub(r'\n\s*\n+', '\n', b).strip()
    open(os.path.join(OUT, f), 'w').write(b)
    print(f, len(b))
