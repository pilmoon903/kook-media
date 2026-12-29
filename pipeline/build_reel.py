# usage: python3 pipeline/build_reel.py NNN   (reads content/NNN.py -> reels/NNN/reel.mp4 + caption.txt)
# Same layout as the 손이 맵다 reel: 9:16 card elements appear with the narration, progress bar,
# character bottom-left (recoloured per topic), karaoke speech bubble. Voice af_bella + lofi BGM.
import sys, os, re, json, runpy, subprocess, html
from collections import deque
import numpy as np, soundfile as sf
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=os.path.join(ROOT,'pipeline','reel')
from numbering import post_no
N=sys.argv[1]; D=runpy.run_path(os.path.join(ROOT,'content',f'{N}.py'))['D']
W=f'/tmp/kook_reel/{N}'; os.makedirs(W,exist_ok=True)
POSES=['present','excited','salute','wave','no','love','hi']

# ---------- 1. character recolour ----------
def recolor(src,dst,ch):
    im=np.array(Image.open(src).convert('RGBA')).astype(float); rgb=im[:,:,:3]/255; a=im[:,:,3]
    mx=rgb.max(2); mn=rgb.min(2); d=mx-mn+1e-6; v=mx; s=d/(mx+1e-6)
    r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
    red=((h<20)|(h>335))&(s>0.55)&(v>0.3)&(a>0); green=(h>70)&(h<170)&(s>0.35)&(a>0)
    H,Wd=red.shape; lab=np.zeros((H,Wd),int); sizes=[]; n=0
    for y0,x0 in zip(*np.nonzero(red)):
        if lab[y0,x0]: continue
        n+=1; q=deque([(y0,x0)]); lab[y0,x0]=n; c=0
        while q:
            y,x=q.popleft(); c+=1
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    ny,nx=y+dy,x+dx
                    if 0<=ny<H and 0<=nx<Wd and red[ny,nx] and not lab[ny,nx]: lab[ny,nx]=n; q.append((ny,nx))
        sizes.append(c)
    sizes=np.array(sizes); keep=[]
    for i,z in enumerate(sizes):
        ys,xs=np.nonzero(lab==i+1)
        if z<0.004*sizes.max(): continue
        if ys.mean()<0.32*H and xs.mean()>0.72*Wd and z<0.08*sizes.max(): continue  # X badge / hearts stay red
        keep.append(i+1)
    red=np.isin(lab,keep); body=(lab==sizes.argmax()+1)
    out=rgb.copy(); shade=(v/0.85)[...,None]
    base=np.array(ch.get('body',[0.80,0.12,0.10]),float)
    out[red]=np.clip(base*shade[red]*1.05,0,1)
    if ch.get('speckle'):
        rng=np.random.default_rng(3); sp=red&(rng.random(red.shape)<0.035); out[sp]*=0.72
    if ch.get('flesh'):  # cut-fruit look: rim in body colour, flesh inside
        ext=np.zeros_like(body); nb=~body
        ext[0,:]=nb[0,:]; ext[-1,:]=nb[-1,:]; ext[:,0]|=nb[:,0]; ext[:,-1]|=nb[:,-1]
        while True:
            e=ext.copy(); e[1:]|=ext[:-1]; e[:-1]|=ext[1:]; e[:,1:]|=ext[:,:-1]; e[:,:-1]|=ext[:,1:]; e&=nb
            if (e==ext).all(): break
            ext=e
        er=~ext
        for _ in range(17):
            e=er.copy(); e[1:]&=er[:-1]; e[:-1]&=er[1:]; e[:,1:]&=er[:,:-1]; e[:,:-1]&=er[:,1:]; er=e
        inner=er&body; fl=np.array(ch['flesh'],float)
        ys,xs=np.nonzero(body); cy,cx=ys.mean(),xs.mean(); yy,xx=np.mgrid[0:H,0:Wd]
        rr=np.sqrt(((yy-cy)/(np.ptp(ys)/2))**2+((xx-cx)/(np.ptp(xs)/2))**2)
        g3=np.clip(fl+0.25*(1-rr)[...,None],0,1)
        out[inner]=np.clip(g3[inner]*(0.75+0.25*shade[inner]),0,1)
        if ch.get('seeds'):
            for k in range(26):
                ang=2*np.pi*k/26; py=cy+np.sin(ang)*0.62*np.ptp(ys)/2; px=cx+np.cos(ang)*0.62*np.ptp(xs)/2
                m=(((yy-py)**2/16+(xx-px)**2/7)<1)&inner; out[m]=[0.12,0.09,0.05]
    if ch.get('stem'): out[green]=np.array(ch['stem'],float)*(v[green]/0.7)[:,None].clip(0.6,1.2)
    im[:,:,:3]=out*255; img=Image.fromarray(im.clip(0,255).astype('uint8')).copy(); px=img.load()
    for y in range(0,262):  # remove the old speech-bubble remnants at the right edge
        for x in range(425 if y<215 else 440,img.size[0]): px[x,y]=(0,0,0,0)
    img.save(dst)
ch=D.get('char') or {}
for p in POSES: recolor(f'{P}/chars/char_{p}.png',f'{W}/c_{p}.png',ch)
print('chars ok')

# ---------- 2. narration ----------
sys.path.insert(0,'/tmp/tts'); from kokoro_onnx import Kokoro
k=Kokoro('/tmp/tts/kokoro.onnx','/tmp/tts/voices.bin'); sr=24000
def trim(s,th=0.008):
    i=np.where(np.abs(s)>th)[0]; return s[max(i[0]-240,0):i[-1]+600]
S=D['reel']  # 8 scenes, each list of (spoken, bubble)
out=[np.zeros(int(0.4*sr),np.float32)]; t=0.4; tl=[]
for si,sc in enumerate(S):
    lines=[]; st=t
    for spoken,bub in sc:
        a,_=k.create(spoken,voice='af_bella',speed=1.08,lang='en-us'); a=trim(a).astype(np.float32)
        dd=len(a)/sr; lines.append({'t':round(t-st,3),'d':round(dd,3),'text':bub}); out.append(a); t+=dd
        out.append(np.zeros(int(0.28*sr),np.float32)); t+=0.28
    pad=0.45 if si<len(S)-1 else 1.2; out.append(np.zeros(int(pad*sr),np.float32)); t+=pad
    tl.append({'start':round(st,3),'dur':round(t-st,3),'lines':lines})
tl[0]['dur']=round(tl[0]['dur']+tl[0]['start'],3); [l.update(t=round(l['t']+tl[0]['start'],3)) for l in tl[0]['lines']]; tl[0]['start']=0
A=np.concatenate(out); A=A/np.abs(A).max()*0.89; sf.write(f'{W}/narr.wav',A,sr); T=len(A)/sr
print('narration',round(T,1),'s')

# ---------- 3. page ----------
def e(cls,inner,r=0,dl=0,style='',extra=''):
    return f'<div class="{cls} e" data-r="{r}" data-d="{dl}" style="{style}" {extra}>{inner}</div>'
def spread(items,nl):  # assign reveal line indexes across the scene
    n=len(items); return [min(nl-1,int(i*nl/max(n,1))) for i in range(n)]
def hl(txt,r,dl): return re.sub(r'<span class=hl[^>]*>(.*?)</span>',lambda m:f'<span class="hl" data-r="{r}" data-d="{dl}">{m[1]}</span>',txt)
def strip_rom_blocks(x): return x
nl=[len(s) for s in S]; sc=[]
# s0 cover
sc.append(f'''{e('tag','SLANG.ZIP / '+post_no(N))}{e('big',D['ko_html'],0,.2,f"font-size:{int(D.get('title_px',140)*1.05)}px")}
{e('mono',f"[{D['rom']}]",min(1,nl[0]-1),0,'font-size:34px')}{e('box',hl(D['lit_cover'].replace('<br>',' '),nl[0]-1,.9),nl[0]-1,0,'font-size:50px')}
<div class="stamp" style="top:{D.get('stamp_top',370)}px" data-pop="{nl[0]-1}" data-d="1.6">{html.escape(D.get('stamp','WHAT?!'))}</div>''')
# s1 literal
wb=''.join(f'<div class="wb e" data-r="0" data-w="{i}" data-n="{len(D["words"])}"><b>{a}</b><span>{b}</span><em>{c}</em></div>' for i,(a,b,c) in enumerate(D['words']))
sc.append(f'''{e('tag','STEP 1 · LITERAL')}<div class="words">{wb}</div>
{e('box',D['lit_big'].replace('<br>',' '),nl[1]-1,0,'font-size:48px;margin-top:20px')}{e('p',D.get('lit_joke',''),nl[1]-1,.6)}''')
# s2 meaning
it=[('h1',hl(D['meaning'],0,1.2))]+[('p',b) for b in D['bullets']]+[('p" style="border-left:8px solid #141414;padding-left:24px',D['vibe'])]
ri=spread(it,nl[2]); ri[0]=0
sc.append(e('tag','STEP 2 · UNZIPPED')+''.join((f'<div class="p e" data-r="{r}" style="border-left:8px solid #141414;padding-left:24px">{x}</div>' if '"' in c else f'<div class="{c} e" data-r="{r}">{x}</div>') for (c,x),r in zip(it,ri)))
# s3 use
def ex(lab,ko,rom,en,w=None,strike=None):
    st=f'<i class="strike" data-strike="{strike}" data-d="1.4"></i>' if strike is not None else ''
    return f'<div class="lab">{lab}</div><div class="ko">{ko}{st}</div><div class="mono" style="font-size:24px">[{rom}]</div><div class="en">{en}</div>'+(f'<div class="en" style="font-size:32px"><b>Why not:</b> {w}</div>' if w else '')
u=D['use']; ri=spread(u+[0],nl[3])
sc.append(e('tag','STEP 3 · USE IT WHEN')+''.join(e('ex',ex(*x),r) for x,r in zip(u,ri))+e('darkbox',f'<span class="k">{D["ctx_title"]}</span>{D["ctx"]}',ri[-1]))
# s4 don't
dn=D['dont']; ri=spread(dn,nl[4])
sc.append('<div class="tag red e" data-r="0">STEP 4 · DON\'T</div>'+''.join(e('ex',ex(a,b,c,dsc,w,strike=r),r) for (a,b,c,dsc,w),r in zip(dn,ri)))
# s5 cheat
col={'ok':'#2E9E4F','mid':'#F0B400','no':'#E2412B'}
rows=[(k2,)+tuple(D['safe'][k2]) for k2 in ['Same','Friends','Younger','Family','Older','Boss','Stranger']]
g1=''.join(f'<div class="row"><b>{a}</b><i class="dot" style="background:{col[b]}"></i>{c}</div>' for a,b,c in rows if b!='no')
g2=''.join(f'<div class="row"><b>{a}</b><i class="dot" style="background:{col[b]}"></i>{c}</div>' for a,b,c in rows if b=='no')
sc.append(e('tag','STEP 5 · CHEAT SHEET')+e('',g1,0)+(e('',g2,min(1,nl[5]-1)) if g2 else ''))
# s6 origin
o=D['origin']
sc.append(f'''<div class="tag e" data-r="0" style="background:#FFC629;color:#141414">STEP 6 · ORIGIN</div>{e('mono',o['era'],0,0,'font-size:28px;color:#FFC629')}
{e('h1',o['title'],0,.3)}{e('p',o['body'],min(1,nl[6]-1),0,'font-size:36px')}''' + (e('',f'<span class="mono" style="color:#FFC629;font-size:24px">{o["box_t"]}</span><br>{o["box"]}',nl[6]-1,1.2,'border:3px solid #FFC629;padding:22px 26px;font-size:32px') if o.get('box') else ''))
# s7 cta
sc.append(f'''{e('tag','EXTRACT COMPLETE ✓')}{e('h1',hl(D['cta'],0,1.6),0,0,'font-size:84px')}
{e('',f"<div class='h2'>{D['ko']}</div><div class='mono' style='font-size:28px'>[{D['rom']}] = {D['short']}</div>",0,1)}
{e('cta',"👉 Follow for more Korean<br>Netflix won't teach you.",nl[7]-1)}{e('pill',"📩 Send this to someone who'd love to say it",nl[7]-1,.8)}''')
sc=[re.sub(r'<span class=hl[^>]*>(.*?)</span>',lambda m:f'<span class="hl" data-r="{nl[i]-1}" data-d=".6">{m[1]}</span>',x) for i,x in enumerate(sc)]
sc=[x.replace('<div class="p" style="border-left:8px solid #141414;padding-left:24px e"','<div class="p e" style="border-left:8px solid #141414;padding-left:24px"') for x in sc]
import base64
HERO=D.get('hero') or ['✨']*8
photo=D.get('photo') and os.path.join(ROOT,'content',D['photo'])
def hero(i):
    if photo and os.path.exists(photo) and i in (0,1):
        b64=base64.b64encode(open(photo,'rb').read()).decode()
        return f'<div class="hero"><img class="hp" src="data:image/jpeg;base64,{b64}"></div>'
    em=HERO[i] if i<len(HERO) else '✨'
    return '<div class="hero"><div class="hg">'+''.join(f'<span data-k="{j}">{c}</span>' for j,c in enumerate(em.split()))+'</div></div>'
sc=[x+hero(i) for i,x in enumerate(sc)]
scenes=''.join(f'<div class="scene{" dark" if i==6 else ""}" id="s{i}">{x}</div>' for i,x in enumerate(sc))
css=open(f'{P}/style.css.html').read().replace('</style>','''
.hero{flex:1 1 0;min-height:0;container-type:size;display:flex;align-items:center;justify-content:center;margin-top:10px}
.hg{display:flex;gap:4cqh;align-items:center}
.hg span{display:inline-block;font-family:'Noto Color Emoji';font-size:min(62cqh,26cqw);line-height:1;opacity:0}
.hp{max-width:100%;max-height:100%;border:5px solid #141414;box-shadow:12px 12px 0 #FFC629;object-fit:cover;opacity:0}
'''+f".ex .ko{{font-size:{D.get('ex_px',54)}px}}.wb b{{font-size:{D.get('wb_px',64)}px}}"+'''
</style>''')
js=open(f'{P}/engine.js.html').read().replace('const TL=__TL__;','const TL='+json.dumps(tl)+';')
js=js.replace("// line + pose","""S.querySelectorAll('.hg span').forEach(el=>{const j=+el.dataset.k;const at=0.35+0.25*j;const x=(t-at)/0.4;
   const pop=x<0?0:x<1?ease(x)*1.15:1.15-0.15*Math.min(1,(x-1)*2);
   el.style.opacity=x<0?0:1;el.style.transform=`translateY(${Math.sin(T*2.2+j*1.7)*14}px) rotate(${Math.sin(T*1.6+j)*8}deg) scale(${pop})`});
 S.querySelectorAll('.hp').forEach(el=>{const k=ease((t-0.2)/0.5);el.style.opacity=k;el.style.transform=`scale(${(0.9+0.1*k)*(1+0.04*t/sc.dur)}) rotate(${-2+Math.sin(T*1.3)}deg)`});
 // line + pose""")
js=js.replace("at=L.t+L.d*(0.32+0.17*(+el.dataset.w))","at=L.t+L.d*(0.3+0.6*(+el.dataset.w)/Math.max(1,+el.dataset.n))")
chars=''.join(f'<img id="c_{p}" src="c_{p}.png">' for p in POSES if p!='no')+'<div id="c_no" style="position:absolute;left:0;top:0;width:500px;height:440px;opacity:0"><img src="c_no.png" style="opacity:1"><b style="position:absolute;left:405px;top:70px;width:72px;height:72px;border-radius:50%;background:#E2412B;border:5px solid #141414;color:#fff;font:900 46px sans-serif;display:flex;align-items:center;justify-content:center">✕</b></div>'
page=f'''<!doctype html><html><head><meta charset="utf-8">{css}</head><body>
<div id="bg"></div><div class="zip"></div><div id="prog"></div><div id="pg">01/08</div>
{scenes}<div id="char">{chars}</div><div id="bub"></div>{js}</body></html>'''
open(f'{W}/page_r.html','w').write(page)

# ---------- 4. frames + encode ----------
for f in os.listdir(W):
    if f.startswith('snap_'): os.remove(os.path.join(W,f))
if '--preview' in sys.argv:
    ts=[round(tl[i]['start']+tl[i]['dur']*0.85,2) for i in range(8)]
    subprocess.run(['node',f'{P}/shoot.js',','.join(map(str,ts)),str(T)],cwd=W,check=True)
    ims=[Image.open(f'{W}/snap_{t:g}.jpg').resize((270,480)) for t in ts]
    M=Image.new('RGB',(4*270,2*480),'white'); [M.paste(im,((i%4)*270,(i//4)*480)) for i,im in enumerate(ims)]
    M.save(f'/tmp/kook_reel/{N}_preview.jpg',quality=80); print('preview',f'/tmp/kook_reel/{N}_preview.jpg'); sys.exit()
subprocess.run(['rm','-rf',f'{W}/fr']); subprocess.run(['node',f'{P}/shoot.js','',str(T)],cwd=W,check=True)
outd=os.path.join(ROOT,'reels',N); os.makedirs(outd,exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',f'{W}/fr/%05d.jpg','-i',f'{W}/narr.wav','-i',f'{P}/bgm_lofi.wav','-filter_complex',
 f"[2:a]aloop=loop=-1:size=1188000,atrim=0:{T},volume=0.22,afade=t=out:st={T-2}:d=2[b];[1:a][b]amix=inputs=2:duration=first:normalize=0,aresample=44100[a]",
 '-map','0:v','-map','[a]','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{outd}/reel.mp4'],check=True)
open(f'{outd}/caption.txt','w').write(D['reel_caption'].strip()+'\n')
print('reel ok',f'{outd}/reel.mp4',round(T,1),'s')
