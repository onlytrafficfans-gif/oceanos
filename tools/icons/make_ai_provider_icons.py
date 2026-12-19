"""Draw the Claude / ChatGPT / Ollama button icons for the Ocean AI widget."""
import json, io, re, sys
import cairosvg
from PIL import Image, ImageDraw
OUT='/home/claude/work/sim/img/a/'
S=256
def iconify(pack, name):
    d=json.load(open(f'/tmp/ij/{pack}/package/icons.json'))
    ic=d['icons'][name]; w=ic.get('width',d.get('width',16)); h=ic.get('height',d.get('height',16))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{ic["body"]}</svg>'
LOGOS='iconify-json-logos-1.2.21'; DEV='iconify-json-devicon-1.2.94'
def slug(t): 
    import unicodedata
    return re.sub(r'[^a-z0-9]','',t.lower().replace('+','plus').replace('.','dot'))
def svgpng(svg,size):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=size,output_height=size))).convert('RGBA')
def recolor(svg,col):
    svg=re.sub(r'fill="[^"]*"','',svg)
    return svg.replace('<svg ',f'<svg fill="{col}" ',1)
def tile(bg, glyph, pad=0.22, border=None):
    im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([4,4,S-5,S-5],radius=58,fill=bg,outline=border,width=3 if border else 0)
    g=int(S*(1-2*pad)); gi=glyph(g); im.alpha_composite(gi,((S-gi.width)//2,(S-gi.height)//2)); return im
def fit(svg):  # keep aspect ratio inside a square
    def f(g):
        png=cairosvg.svg2png(bytestring=svg.encode(),output_width=g)
        im=Image.open(io.BytesIO(png)).convert('RGBA')
        if im.height>g: im=im.resize((int(im.width*g/im.height),g),Image.LANCZOS)
        return im
    return f
lobe=lambda n: open(f'/tmp/lobe/package/icons/{n}.svg').read()
sif=lambda n: open(f'/tmp/si/package/icons/{n}.svg').read()
WHITE=(255,255,255,255); BLACK=(12,12,14,255)
def hx(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,)

# Official logos for the Ocean AI provider buttons. Sources (npm pack):
#   @lobehub/icons-static-svg 1.107.0 (MIT) unpacked in /tmp/lobe
OUTDIR=sys.argv[1] if len(sys.argv)>1 else 'profile/airootfs/usr/share/icons/hicolor'
plan={
 'ocean-ai-chatgpt': lambda: tile(BLACK, fit(recolor(lobe('openai'),'#fff'))),
 'ocean-ai-claude':  lambda: tile((245,240,232,255), fit(lobe('claude-color'))),
 'ocean-ai-local':   lambda: tile(WHITE, fit(recolor(lobe('ollama'),'#111'))),
}
import os
for k,f in plan.items():
    im=f()
    for sz in (16,22,24,32,48,64,128,256):
        d=f'{OUTDIR}/{sz}x{sz}/apps'; os.makedirs(d,exist_ok=True)
        im.resize((sz,sz),Image.LANCZOS).save(f'{d}/{k}.png')
print('ok')
