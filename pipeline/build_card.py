# usage: python3 pipeline/build_card.py NNN   (reads content/NNN.py -> posts/NNN/)
# If a real photo exists (content/photos/NNN.jpg, credit in content/photos/credits.json, or D['photo']),
# TWO versions are built: photo on slide 1 (cover) and photo on slide 2 (literal).
# The posted one goes to posts/NNN/*.jpg, the other to posts/NNN/alt/*.jpg.
# Posted version alternates by post number: even -> photo on slide 1, odd -> photo on slide 2 (A/B compare).
import sys, os, runpy, json, shutil
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(ROOT,'pipeline'))
from tpl_v3 import build  # owner 12/24: back to the original (v3) design; v4 kept in tpl.py
N=sys.argv[1]; D=runpy.run_path(os.path.join(ROOT,'content',f'{N}.py'))['D']; D['no']=N; from numbering import post_no; D['disp']=post_no(N)
ph=os.path.join(ROOT,'content','photos',f'{N}.jpg')
if not D.get('photo') and os.path.exists(ph):
    D['photo']='file://'+ph
    cr=os.path.join(ROOT,'content','photos','credits.json')
    if os.path.exists(cr): D.setdefault('photo_credit', json.load(open(cr)).get(N,''))
out=os.path.join(ROOT,'posts',N)
if os.path.isdir(out): shutil.rmtree(out)
os.makedirs(out)
def render(at, dst, tag):
    if at: D['photo_at']=at
    tmp=f'/tmp/kook_card/{N}_{tag}'; build(D,tmp); os.makedirs(dst,exist_ok=True)
    for i in range(1,9):
        Image.open(f'{tmp}/slide-{i:02d}.png').convert('RGB').resize((1080,1350),Image.LANCZOS).save(f'{dst}/slide-{i:02d}.jpg',quality=90)
    Image.open(f'{tmp}/overview.png').convert('RGB').save(f'/tmp/kook_card/{N}_overview_{tag}.jpg',quality=80)
if D.get('photo') and D.get('two_versions'):
    first='cover' if int(D['disp'])%2==0 else 'literal'
    other='literal' if first=='cover' else 'cover'
    render(first, out, 'post'); render(other, os.path.join(out,'alt'), 'alt')
    names={'cover':'photo on slide 1','literal':'photo on slide 2'}
    open(f'{out}/VERSION.txt','w').write(f'posted: {names[first]}\nalt/: {names[other]}\n')
    print('versions: posted =',names[first],'| alt =',names[other])
else:
    render(None, out, 'post'); print('single version (v3)', 'photo on slide 2' if D.get('photo') else 'no photo')
shutil.copy(f'/tmp/kook_card/{N}_overview_post.jpg', f'/tmp/kook_card/{N}_overview.jpg')
open(f'{out}/caption.txt','w').write(D['caption'].strip()+'\n')
print('card ok', out, f'/tmp/kook_card/{N}_overview.jpg', len(D['caption']),'chars')
