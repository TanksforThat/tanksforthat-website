"""The road's own car pictures, from the same car the crush film uses (crush3d.py sprite NAME): twelve stages side by side, 3600 x 577.
python3 car_pack.py <folder> : car_00..11.png -> site/tank/car-crush.webp, carb_00..11.png -> site/tank/car-b-crush.webp"""
import os, sys
from PIL import Image
SRC=sys.argv[1].rstrip('/')+'/'; T=os.environ.get('TF_SITE','/home/user/tanksforthat-website/site/')+'tank/'
for name,out in(('car','car-crush'),('carb','car-b-crush')):
    s=Image.new('RGBA',(3600,577),(0,0,0,0))
    for j in range(12): s.paste(Image.open(f'{SRC}{name}_{j:02d}.png').convert('RGBA'),(j*300,0))
    s.save(T+out+'.webp','WEBP',quality=86,alpha_quality=90,method=6); print(out,os.path.getsize(T+out+'.webp')//1024,'KB')
