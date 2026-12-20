# usage: python3 pipeline/build_card.py NNN   (reads content/NNN.py -> posts/NNN/)
import sys, os, runpy
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(ROOT,'pipeline'))
from tpl import build
N=sys.argv[1]; D=runpy.run_path(os.path.join(ROOT,'content',f'{N}.py'))['D']; D['no']=N; from numbering import post_no; D['disp']=post_no(N)
tmp=f'/tmp/kook_card/{N}'; build(D,tmp)
out=os.path.join(ROOT,'posts',N); os.makedirs(out,exist_ok=True)
for i in range(1,9):
    Image.open(f'{tmp}/slide-{i:02d}.png').convert('RGB').resize((1080,1350),Image.LANCZOS).save(f'{out}/slide-{i:02d}.jpg',quality=90)
Image.open(f'{tmp}/overview.png').convert('RGB').save(f'/tmp/kook_card/{N}_overview.jpg',quality=80)
open(f'{out}/caption.txt','w').write(D['caption'].strip()+'\n')
print('card ok', out, f'/tmp/kook_card/{N}_overview.jpg', len(D['caption']),'chars')
