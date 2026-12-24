# kook kook card template v4 (12/23): same 8-slide structure, AI-default looks removed.
# White ground, big flat zipper-yellow fields, Korean display type (Black Han Sans), no mono labels,
# no STEP tags, no thick boxes/shadows, no single-word highlights, no emoji bullets.
# Photo: d['photo'] (path) + d['photo_at'] = 'cover' or 'literal' (default 'literal'); d['photo_credit'] optional.
import subprocess, os, re
from PIL import Image
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts')
Y='#FFC629'; INK='#141414'; GRAY='#6E6E6E'; RULE='#DADADA'
CSS = f"""
@font-face{{font-family:Disp;src:url(file://{FD}/BlackHanSans-Regular.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px}}
body{{background:#fff;color:{INK};font-family:'Noto Sans CJK KR','Noto Sans',sans-serif;position:relative;overflow:hidden;word-break:keep-all}}
body.yel{{background:{Y}}}
.zip{{position:absolute;left:0;top:0;bottom:0;width:46px;background:{Y};z-index:3}}
.yel .zip{{background:{INK}}}
.zip:after{{content:'';position:absolute;left:14px;top:0;bottom:0;width:18px;background:repeating-linear-gradient(180deg,{INK} 0 10px,transparent 10px 20px)}}
.yel .zip:after{{background:repeating-linear-gradient(180deg,{Y} 0 10px,transparent 10px 20px)}}
.wrap{{position:absolute;left:104px;right:72px;top:64px;bottom:60px;z-index:2}}
.pg{{position:absolute;right:72px;top:52px;font-size:26px;color:{GRAY};z-index:4}}
.ph .pg{{color:#fff;background:rgba(0,0,0,.5);padding:2px 14px}}
.disp{{font-family:Disp,'Noto Sans CJK KR',sans-serif;font-weight:400;letter-spacing:-1px}}
.ko{{letter-spacing:-1px}}
.rom{{color:{GRAY};letter-spacing:0;font-weight:400}}
.yel .rom{{color:#4a3a00}}
.hl{{background:none;padding:0}}
h2{{font-size:34px;font-weight:800;letter-spacing:-.5px}}
.scene{{border-top:2px solid {RULE};padding:26px 0 28px}}
.scene .s{{font-size:27px;color:{GRAY};margin-bottom:8px;font-weight:500}}
.scene .k{{font-size:54px;line-height:1.22}}
.scene .r{{font-size:27px;margin-top:4px;line-height:1.3}}
.scene .e{{font-size:35px;line-height:1.4;margin-top:12px;font-weight:500}}
.scene .w{{font-size:31px;line-height:1.45;margin-top:10px;color:#333}}
.dot{{width:22px;height:22px;border-radius:50%;display:inline-block;flex:none}}
.d-ok{{background:#1E8E3E}}.d-mid{{background:#F2B400;box-shadow:inset 0 0 0 3px #B57A00}}.d-no{{background:#D93025}}
.band{{position:absolute;left:-104px;right:-72px;background:{Y};padding:34px 72px 34px 104px}}
"""
from tpl_icons import icon, KEYS  # unchanged icon set
EMO=re.compile(r'[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d]+\s*')
def noemo(s): return EMO.sub('',s).strip()
def label(s):
    s=re.sub(r'^\s*(\d+\s*·\s*|✕\s*)','',s).strip()
    return s[:1].upper()+s[1:].lower() if s.isupper() else s
def _blk(ko,rom,bold):
    k=f'<b class=ko>{ko}</b>' if bold else f'<span class=ko style="font-weight:700">{ko}</span>'
    return f'<span style="display:block;margin-top:8px;line-height:1.3">{k}<span class="rom" style="display:block;font-size:23px;font-weight:400;margin-top:2px">[{rom}]</span></span>'
def rubify(h):
    KO=r'([가-힣][가-힣 ?!.,~]*[가-힣?!.~]|[가-힣])'
    pats=[(r'<b class=ko>([^<]+)</b>\s*<span class=rom[^>]*>\[([^\]]+)\]</span>',True),
          (KO+r'\s*<span class=rom[^>]*>\[([^\]]+)\]</span>',False),
          (KO+r'\s*\[([a-z][a-z\- ,.?!\']*)\]',False)]
    for p,bold in pats:
        while True:
            m=re.search(p,h)
            if not m: break
            after=h[m.end():]
            if after.lstrip().startswith('</div>'):
                h=h[:m.start()]+_blk(m[1],m[2],bold)+after
            else:
                kin=f'<b class=ko>{m[1]}</b>' if bold else f'<b class=ko style="font-weight:700">{m[1]}</b>'
                j=after.find('</div>')
                h=h[:m.start()]+kin+after[:j]+_blk(m[1],m[2],bold)+after[j:]
    return h
def build(d, outdir):
    os.makedirs(outdir, exist_ok=True)
    N=d['no']; T=8; disp=d.get('disp',N)
    photo=d.get('photo')
    if photo and not photo.startswith(('file:','http')):
        photo='file://'+os.path.join(os.path.dirname(FD),'..',photo) if not photo.startswith('/') else 'file://'+photo
    at=(d.get('photo_at','literal') if photo else None)
    credit=d.get('photo_credit','')
    def page(n, body, cls='', top=''):
        return f"""<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body class="{cls}">
<div class=zip></div>{top}<div class=pg>{n}/{T}</div><div class=wrap>{body}</div></body></html>"""
    def photo_top(h):
        cr=f'<div style="position:absolute;right:16px;bottom:10px;font-size:20px;color:#fff;background:rgba(0,0,0,.5);padding:2px 10px">{credit}</div>' if credit else ''
        return f'<div style="position:absolute;left:0;right:0;top:0;height:{h}px;background:url({photo}) center/cover;z-index:1">{cr}</div>'
    safe=d['safe']
    def cell(ic,lab,key):
        dot=safe[key][0]
        return f'''<div style="display:flex;flex-direction:column;align-items:center;gap:6px;width:146px">
<div style="position:relative">{icon(ic,50)}<span class="dot d-{dot}" style="position:absolute;right:-14px;top:-6px"></span></div>
<span style="font-size:24px;font-weight:700">{lab.capitalize()}</span></div>'''
    rows=''
    for i,(grp,items) in enumerate(KEYS):
        rows+=f'<div style="display:flex;align-items:center;margin-top:{0 if i==0 else 14}px"><span style="width:150px;font-size:27px;font-weight:800">{"Who" if grp=="WHO" else grp.capitalize()}</span>{"".join(cell(*c) for c in items)}</div>'
    legend=f'<span style="font-size:24px;display:flex;gap:14px;align-items:center;font-weight:500"><span class="dot d-ok"></span>go <span class="dot d-mid"></span>careful <span class="dot d-no"></span>no</span>'
    def safeband(bottom=-60,pad=34):
        return f'<div class=band style="bottom:{bottom}px;padding-top:{pad}px;padding-bottom:{pad+30}px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px"><h2>Safe to say?</h2>{legend}</div>{rows}</div>'
    S=[]
    tp=d['title_px']
    # 1 cover
    if at=='cover':
        S.append(page(1,f'''
<div style="position:absolute;top:372px;left:0;right:0">
<div style="font-size:26px;font-weight:700">kook kook {disp}</div>
<h1 class="disp" style="font-size:{int(tp*.72)}px;line-height:1.05;margin-top:6px">{d['ko_html']}</h1>
<div class=rom style="font-size:28px;margin-top:4px">[{d['rom']}]</div>
<div style="font-size:{int(d['lit_px']*.8)}px;font-weight:900;margin-top:10px;line-height:1.12;letter-spacing:-1.5px">{d['lit_cover']}</div></div>
{safeband(-60,20)}''','ph',photo_top(430)))
    else:
        S.append(page(1,f'''
<div style="margin-top:46px;font-size:28px;font-weight:700">kook kook {disp}</div>
<h1 class="disp" style="font-size:{int(tp*1.1)}px;line-height:1.02;margin-top:24px">{d['ko_html']}</h1>
<div class=rom style="font-size:32px;margin-top:10px">[{d['rom']}]</div>
<div style="font-size:{d['lit_px']+8}px;font-weight:900;margin-top:30px;line-height:1.1;letter-spacing:-2px">{d['lit_cover']}</div>
{safeband()}'''))
    # 2 literal
    words=''.join(f'<div style="display:flex;align-items:baseline;gap:28px;border-top:2px solid {RULE};padding:18px 0"><span class="disp" style="font-size:{d.get("blk_px",60)+14}px;white-space:nowrap">{k}</span><span><span class=rom style="font-size:26px;display:block">{r}</span><span style="font-size:32px;font-weight:700">{e}</span></span></div>' for k,r,e in d['words'])
    if at=='literal':
        S.append(page(2,f'''
<div style="position:absolute;top:600px;left:0;right:0">
<div style="font-size:30px;color:{GRAY};font-weight:500">Word for word</div>
<h1 style="font-size:{min(d['lit2_px'],88)}px;line-height:1.08;margin-top:6px;letter-spacing:-3px;font-weight:900">{d.get('lit_cap',d['lit_big'])}</h1>
<div style="margin-top:22px">{words}</div></div>''','ph',photo_top(560)))
    else:
        S.append(page(2,f'''
<div style="margin-top:56px;font-size:30px;color:{GRAY};font-weight:500">Word for word</div>
<div style="margin-top:14px">{words}</div>
<h1 style="font-size:{d['lit2_px']}px;line-height:1.06;margin-top:56px;letter-spacing:-3px;font-weight:900">{d['lit_big']}</h1>
<div style="font-size:40px;margin-top:44px;line-height:1.5;font-weight:500">{d['lit_joke']}</div>'''))
    # 3 meaning
    S.append(page(3,f'''
<div style="margin-top:56px;font-size:30px;color:{GRAY};font-weight:500">What it really means</div>
<h1 style="font-size:84px;line-height:1.12;margin-top:14px;letter-spacing:-2.5px;font-weight:900">{d['meaning']}</h1>
<div style="margin-top:48px;font-size:38px;line-height:1.35;font-weight:500">{''.join(f'<div style="padding:14px 0;border-top:2px solid {RULE}">{noemo(b)}</div>' for b in d['bullets'])}</div>
<div class=band style="bottom:-60px;padding-bottom:90px;font-size:38px;line-height:1.45;font-weight:700">{d['vibe']}</div>'''))
    def scene(tag,k,r,e,w=''):
        return f'<div class=scene><div class=s>{label(tag)}</div><div class="k disp">{k}</div><div class="r rom">[{r}]</div><div class=e>{e}</div>{f"<div class=w><b>Why not:</b> {w}</div>" if w else ""}</div>'
    # 4 use
    S.append(page(4,f'''
<div style="margin-top:56px;font-size:30px;color:{GRAY};font-weight:500">When Koreans say it</div>
<div style="margin-top:16px">{''.join(scene(*s) for s in d['use'])}</div>
<div class=band style="bottom:-60px;padding-bottom:90px"><div style="font-size:28px;font-weight:800;margin-bottom:10px">{label(d['ctx_title'])}</div><div class=ctx style="font-size:31px;line-height:1.5">{d['ctx']}</div></div>'''))
    # 5 don't
    S.append(page(5,f'''
<div style="margin-top:56px;display:flex;align-items:center;gap:14px"><span class="dot d-no" style="width:30px;height:30px"></span><span style="font-size:44px;font-weight:900;letter-spacing:-1px">Don't say it like this</span></div>
<div style="margin-top:26px">{''.join(scene(*s) for s in d['dont'])}</div>'''))
    # 6 cheat sheet
    def srow(ic,key):
        dot,note=safe[key]
        return f'''<div style="display:flex;align-items:center;gap:20px;padding:13px 0;border-top:2px solid {RULE}">
<div style="width:52px;flex:none">{icon(ic,44)}</div><div style="width:170px;flex:none;font-size:32px;font-weight:800">{key}</div>
<span class="dot d-{dot}"></span><div style="font-size:29px;line-height:1.3;color:#222">{note}</div></div>'''
    body=''
    for grp,items in KEYS:
        body+=f'<div style="font-size:28px;margin-top:26px;font-weight:800;color:{GRAY}">{"Relationship" if grp=="WHO" else grp.capitalize()}</div>'
        body+=''.join(srow(ic,key) for ic,lab,key in items)
    S.append(page(6,f'<div style="margin-top:50px;font-size:44px;font-weight:900;letter-spacing:-1px">Who can you say it to?</div>{body}'))
    # 7 origin (full yellow)
    o=d['origin']
    era=label(o['era'].replace(' · ',', '))
    S.append(page(7,f'''
<div style="margin-top:56px;font-size:30px;font-weight:700">Where it comes from · {era}</div>
<h1 style="font-size:84px;line-height:1.1;margin-top:18px;letter-spacing:-2.5px;font-weight:900">{o['title']}</h1>
<div style="font-size:35px;line-height:1.55;margin-top:36px">{o['body']}</div>
{f'<div style="border-top:3px solid {INK};padding-top:20px;margin-top:40px"><div style="font-size:28px;font-weight:800;margin-bottom:8px">{label(o["box_t"])}</div><div style="font-size:31px;line-height:1.45">{o["box"]}</div></div>' if o.get('box') else ''}
<div style="font-size:25px;color:#4a3a00;margin-top:26px">{o.get('note','')}</div>''','yel'))
    # 8 CTA
    S.append(page(8,f'''
<h1 style="font-size:{d.get('cta_px',96)}px;line-height:1.08;margin-top:110px;letter-spacing:-3px;font-weight:900">{d['cta']}</h1>
<div style="position:absolute;left:0;right:0;bottom:0">
<div class=disp style="font-size:76px;line-height:1.1">{d['ko']}</div>
<div class=rom style="font-size:30px;margin-top:4px">[{d['rom']}]</div>
<div style="font-size:38px;margin-top:8px;font-weight:500">= {d['short']}</div>
<div style="margin-top:56px;border-top:2px solid {RULE};padding-top:26px;font-size:36px;line-height:1.4;font-weight:800">Follow for more Korean.<br><span style="font-weight:500">Netflix won't teach you.</span></div>
<div style="margin-top:22px;font-size:28px;color:{GRAY}">Next: kook kook {int(disp)+1:03d}</div></div>'''))
    tmp=f"/tmp/kook_html/{N}"; os.makedirs(tmp,exist_ok=True)
    for i,h in enumerate(S,1):
        h=rubify(h)
        p=f"{tmp}/s{i}.html"; open(p,'w').write(h)
        subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars","--allow-file-access-from-files","--force-device-scale-factor=2","--window-size=1080,1350",f"--screenshot={outdir}/slide-{i:02d}.png",p],capture_output=True)
    w,h=600,750
    W=Image.new('RGB',(w*4+50,h*2+30),'white')
    for k in range(8):
        W.paste(Image.open(f'{outdir}/slide-{k+1:02d}.png').resize((w,h)),(10+(k%4)*(w+10),10+(k//4)*(h+10)))
    W.save(f'{outdir}/overview.png')
