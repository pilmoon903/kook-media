# 실압글 템플릿 v3 (8장: 표지·직역·풀이·상황·DON'T·정리·유래·CTA). 모바일 기준 최소 26px.
import subprocess, os
from PIL import Image
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px}
body{background:#F3EFE6;color:#141414;font-family:'Noto Sans CJK KR','Noto Sans',sans-serif;position:relative;overflow:hidden;word-break:keep-all}
body.dark{background:#141414;color:#F3EFE6}
.zip{position:absolute;left:0;top:0;bottom:0;width:46px;background:#FFC629}
.zip:after{content:'';position:absolute;left:14px;top:0;bottom:0;width:18px;background:repeating-linear-gradient(180deg,#141414 0 10px,transparent 10px 20px)}
.wrap{position:absolute;left:104px;right:72px;top:64px;bottom:60px}
.mono{font-family:'DejaVu Sans Mono',monospace}
.top{display:flex;justify-content:space-between;font-size:26px}
.tag{display:inline-block;background:#141414;color:#FFC629;padding:10px 20px;font-size:28px;letter-spacing:1px;font-weight:700}
.dark .tag{background:#FFC629;color:#141414}
.foot{position:absolute;bottom:0;left:0;right:0;display:flex;justify-content:space-between;font-size:26px;color:#666}
.dark .foot{color:#999}
.ko{letter-spacing:-1px}
.rom{font-family:'DejaVu Sans Mono',monospace;color:#5a5a5a;letter-spacing:0}

.dark .rom,.ctx .rom{color:#aaa}
.hl{background:linear-gradient(transparent 24%,#FFC629 24%,#FFC629 88%,transparent 88%);padding:0 8px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.scene{border-top:4px solid #141414;padding:28px 0 30px}
.scene .s{font-size:26px;letter-spacing:1px;color:#777;margin-bottom:10px}
.scene .k{font-size:50px;font-weight:900;line-height:1.25}
.scene .r{font-size:27px;margin-top:6px;line-height:1.3}
.scene .e{font-size:35px;line-height:1.4;margin-top:12px;font-weight:500}
.scene .w{font-size:31px;line-height:1.45;margin-top:10px;color:#333}
.dot{width:22px;height:22px;border-radius:50%;display:inline-block;flex:none}
.d-ok{background:#1E8E3E}.d-mid{background:#FFC629;border:3px solid #B57A00}.d-no{background:#D93025}
.pill{display:inline-flex;align-items:center;gap:10px;border:3px solid #141414;border-radius:50px;padding:12px 26px;font-size:32px;font-weight:700;background:#fff}
"""
def icon(name,size=56,color="#141414"):
    s=f'width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
    d={'up':'<path d="M12 19V5M5 12l7-7 7 7"/>','eq':'<path d="M5 9h14M5 15h14"/>','down':'<path d="M12 5v14M5 12l7 7 7-7"/>',
    'all':'<circle cx="8" cy="7" r="3"/><circle cx="16" cy="7" r="3"/><path d="M3 20c0-3 2-6 5-6s5 3 5 6M11 20c0-3 2-6 5-6s5 3 5 6"/>',
    'home':'<path d="M3 11l9-7 9 7v9H3z"/><path d="M10 20v-5h4v5"/>',
    'friend':'<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6"/><path d="M16 4.5a3 3 0 010 7M18 14c2 .8 3 3 3 6"/>',
    'boss':'<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M9 8V5h6v3M3 13h18"/>',
    'stranger':'<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 114 2c-1 .6-1.5 1.2-1.5 2.5M12 17h.01"/>'}[name]
    return f'<svg {s}>{d}</svg>'
KEYS=[('AGE',[('up','OLDER','Older'),('eq','SAME','Same'),('down','YOUNGER','Younger')]),
      ('GENDER',[('all','ANYONE','Anyone')]),
      ('WHO',[('home','FAMILY','Family'),('friend','FRIEND','Friends'),('boss','BOSS','Boss'),('stranger','STRANGER','Stranger')])]

import re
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
    N=d['no']; TOTAL=8
    def page(n, body, dark=False, bg=None):
        bgd=f'<div style="position:fixed;inset:0;background:url({bg}) {d.get('photo_pos','center')}/cover;opacity:.7;z-index:0"></div><style>.zip,.wrap{{z-index:1}}</style>' if bg else ''
        return f"""<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body class="{'dark' if dark else ''}">
{bgd}<div class=zip></div><div class=wrap>
<div class="top mono"><span></span><span>{n:02d}/{TOTAL:02d}</span></div>
{body}
<div class="foot mono"><span></span><span>{'swipe →' if n<TOTAL else 'save ↓'}</span></div>
</div></body></html>"""
    safe=d['safe']  # dict label->(dot,note)
    def cell(ic,lab,key):
        dot=safe[key][0]
        return f'''<div style="display:flex;flex-direction:column;align-items:center;gap:8px;width:150px">
<div style="position:relative">{icon(ic,54)}<span class="dot d-{dot}" style="position:absolute;right:-14px;top:-6px"></span></div>
<span style="font-size:24px;font-weight:800">{lab}</span></div>'''
    rows=''
    for i,(grp,items) in enumerate(KEYS):
        cells=''.join(cell(ic,lab,key) for ic,lab,key in items)
        rows+=f'<div style="display:flex;align-items:center;margin-bottom:{0 if i==2 else 18}px"><span class=mono style="width:150px;font-size:26px;font-weight:700">{grp}</span>{cells}</div>'
    S=[]
    # 1 cover
    S.append(page(1,f'''
<div style="margin-top:50px"><span class="tag mono">SLANG.ZIP / {d.get('disp',N)}</span></div>
<h1 class=ko style="font-size:{d['title_px']}px;font-weight:900;line-height:1.12;margin-top:30px;letter-spacing:-4px">{d['ko_html']}</h1>
<div class=rom style="font-size:32px;margin-top:8px">[{d['rom']}]</div>
<div style="font-size:{d['lit_px']}px;font-weight:900;margin-top:24px;line-height:1.14;letter-spacing:-2px">{d['lit_cover']}</div>
<div style="position:absolute;left:0;right:0;bottom:70px;background:#fff;border:4px solid #141414;padding:24px 30px 20px">
 <div class=mono style="font-size:26px;margin-bottom:18px;display:flex;justify-content:space-between;align-items:center"><b>SAFE TO SAY?</b>
 <span style="color:#444;display:flex;gap:16px;align-items:center;font-size:24px"><span class="dot d-ok"></span>go <span class="dot d-mid"></span>careful <span class="dot d-no"></span>no</span></div>
 {rows}
</div>'''))
    # 2 literal
    blk=''.join(f'<div style="flex:1;border:4px solid #141414;background:#fff;padding:18px 6px;text-align:center"><div class=ko style="font-size:{d.get("blk_px",60)}px;font-weight:900;white-space:nowrap">{k}</div><div class=rom style="font-size:26px;margin-top:4px">{r}</div><div style="font-size:27px;font-weight:700;margin-top:2px">{e}</div></div>' for k,r,e in d['words'])
    if d.get('photo'):
      S.append(page(2,f'''
<div style="margin-top:50px"><span class="tag mono">STEP 1 · LITERAL</span></div>
<div style="margin-top:30px;display:flex;gap:12px">{blk}</div>
<div style="position:absolute;left:0;right:0;bottom:{d.get('cap_bottom',120)}px">
 <div class=mono style="display:inline-block;background:#141414;color:#FFC629;font-size:26px;padding:8px 16px;margin-bottom:14px">WORD FOR WORD</div>
 <div style="background:#FFC629;border:5px solid #141414;box-shadow:10px 10px 0 #141414;padding:30px 34px;font-size:{d.get('cap_px',64)}px;font-weight:900;letter-spacing:-2px;line-height:1.12">{d['lit_cap']}</div>
</div>''', bg=d['photo']))
    else:
     S.append(page(2,f'''
<div style="margin-top:56px"><span class="tag mono">STEP 1 · LITERAL</span></div>
<div style="margin-top:46px;display:flex;gap:12px">{blk}</div>
<div style="font-size:38px;color:#555;margin-top:64px">Word for word:</div>
<h1 style="font-size:{d['lit2_px']}px;line-height:1.1;margin-top:8px;letter-spacing:-3px;font-weight:900">{d['lit_big']}</h1>
<div style="font-size:40px;margin-top:54px;line-height:1.5;font-weight:500">{d['lit_joke']}</div>'''))
    # 3 meaning
    S.append(page(3,f'''
<div style="margin-top:56px"><span class="tag mono">STEP 2 · UNZIPPED</span></div>
<h1 style="font-size:84px;line-height:1.2;margin-top:44px;letter-spacing:-2px;font-weight:900">{d['meaning']}</h1>
<div style="margin-top:52px;font-size:38px;line-height:1.75;font-weight:500">{''.join(f'<div>{b}</div>' for b in d['bullets'])}</div>
<div style="margin-top:46px;border-left:10px solid #141414;padding-left:28px;font-size:37px;line-height:1.5">{d['vibe']}</div>'''))
    def scene(tag,k,r,e,w=''):
        return f'<div class=scene><div class="s mono">{tag}</div><div class="k ko">{k}</div><div class="r rom">[{r}]</div><div class=e>{e}</div>{f"<div class=w><b>Why not:</b> {w}</div>" if w else ""}</div>'
    # 4 use
    S.append(page(4,f'''
<div style="margin-top:56px"><span class="tag mono">STEP 3 · USE IT WHEN</span></div>
<div style="margin-top:32px">{''.join(scene(*s) for s in d['use'])}</div>
<div style="background:#141414;color:#F3EFE6;padding:28px 32px;margin-top:4px">
 <div class=mono style="font-size:26px;color:#FFC629;margin-bottom:12px;font-weight:700">{d['ctx_title']}</div>
 <div class=ctx style="font-size:31px;line-height:1.5">{d['ctx']}</div></div>'''))
    # 5 don't
    S.append(page(5,f'''
<div style="margin-top:56px"><span class="tag mono" style="background:#D93025;color:#fff">STEP 4 · DON'T</span></div>
<div style="margin-top:32px">{''.join(scene(*s) for s in d['dont'])}</div>'''))
    # 6 cheat
    def srow(ic,label,key):
        dot,note=safe[key]
        return f'''<div style="display:flex;align-items:center;gap:20px;padding:14px 0;border-top:2px solid #d6d1c6">
<div style="width:52px;flex:none">{icon(ic,46)}</div><div style="width:170px;flex:none;font-size:32px;font-weight:800">{label}</div>
<span class="dot d-{dot}"></span><div style="font-size:29px;line-height:1.3;color:#222">{note}</div></div>'''
    body=''
    for grp,items in KEYS:
        body+=f'<div class=mono style="font-size:26px;margin-top:24px;font-weight:700">{"RELATIONSHIP" if grp=="WHO" else grp}</div>'
        body+=''.join(srow(ic,key,key) for ic,lab,key in items)
    S.append(page(6,f'<div style="margin-top:46px"><span class="tag mono">STEP 5 · CHEAT SHEET</span></div>{body}'))
    # 7 origin (dark)
    o=d['origin']
    S.append(page(7,f'''
<div style="margin-top:56px"><span class="tag mono">STEP 6 · ORIGIN</span></div>
<div class=mono style="font-size:28px;color:#FFC629;margin-top:40px">{o['era']}</div>
<h1 style="font-size:76px;line-height:1.18;margin-top:14px;letter-spacing:-2px;font-weight:900">{o['title']}</h1>
<div style="font-size:34px;line-height:1.55;margin-top:36px;color:#E8E3D8">{o['body']}</div>
{f'<div style="border:3px solid #FFC629;padding:22px 26px;margin-top:36px"><div class=mono style="font-size:24px;color:#FFC629;margin-bottom:8px">{o["box_t"]}</div><div style="font-size:31px;line-height:1.45">{o["box"]}</div></div>' if o.get('box') else ''}
<div class=mono style="font-size:24px;color:#999;margin-top:24px">{o.get('note','')}</div>''', dark=True))
    # 8 CTA
    KW={'001':'SPICY','002':'BALLS','003':'SPICY','004':'TUMMY','005':'SECRET','006':'LIVER'}
    S.append(page(8,f'''
<div style="margin-top:56px"><span class="tag mono">EXTRACT COMPLETE ✓</span></div>
<h1 style="font-size:{d.get('cta_px',96)}px;line-height:1.12;margin-top:54px;letter-spacing:-3px;font-weight:900">{d['cta']}</h1>
<div class=ko style="font-size:46px;font-weight:900;margin-top:56px">{d['ko']}</div>
<div class=rom style="font-size:30px;margin-top:6px">[{d['rom']}]</div>
<div style="font-size:38px;margin-top:10px;font-weight:500">= {d['short']}</div>
<div style="margin-top:44px;border:5px solid #141414;background:#fff;padding:26px 30px;font-size:38px;line-height:1.4;font-weight:700">👉 <b>Follow</b> for more Korean<br>Netflix won't teach you.</div>
<div style="margin-top:30px"><span class=pill>📩 Send this to someone who'd love to say it</span></div>
<div class=mono style="margin-top:46px;font-size:28px;color:#444">next file → {int(d.get('disp',N))+1:03d}.zip</div>'''))
    tmp=f"/tmp/kook_html/{N}"; os.makedirs(tmp,exist_ok=True)
    for i,h in enumerate(S,1):
        h=rubify(h)
        p=f"{tmp}/s{i}.html"; open(p,'w').write(h)
        subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=2","--window-size=1080,1350",f"--screenshot={outdir}/slide-{i:02d}.png",p],capture_output=True)
    w,h=600,750
    W=Image.new('RGB',(w*4+50,h*2+30),'white')
    for k in range(8):
        W.paste(Image.open(f'{outdir}/slide-{k+1:02d}.png').resize((w,h)),(10+(k%4)*(w+10),10+(k//4)*(h+10)))
    W.save(f'{outdir}/overview.png')
