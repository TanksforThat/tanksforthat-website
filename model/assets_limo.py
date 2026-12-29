"""Tank Limo sprites for the drive: graded, shadows from the alpha, bride layers cropped to one shared box. Prints the numbers stage.js/stage.css use."""
import numpy as np, os
from PIL import Image, ImageFilter
from assets_chief import grade,rows,save,O,shadow,small,cast,ds
import re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'limo.py')).read()
X0,X1,Y0,Y1=-1.8,1.8,-3.75,3.65; P=3.08-3.3; BY=P+.30
fx=lambda x:(x-X0)/(X1-X0); fy=lambda y:(Y1-y)/(Y1-Y0)      # metres to fractions of the sprite, top is the rear
# half the colour: sky fill on white paint read as a second, blue, paint
for q in('hull','turret'):
    a=grade(ds(Image.open(O+f'spr/limo-{q}.png').convert('RGBA')),.5,1.28,1.07); save(a,f'limo-{q}',86); small(a,f'limo-{q}',.5); print(q,'top %.4f bottom %.4f left %.4f right %.4f'%rows(a)); save(shadow(a,q).resize((270,555)),'limo-turret-shadow',60) if q=='turret' else cast('limo-cast.png','limo-shadow',400)
L={q:ds(Image.open(O+f'spr/limo-{q}.png').convert('RGBA')) for q in('bride','veil','arm')}
W,H=L['bride'].size; b=np.array([L[q].getbbox() for q in L]); m=60; box=(max(0,b[:,0].min()-m),b[:,1].min()-m,min(W,b[:,2].max()+m),b[:,3].max()+m)
print('box left %.4f top %.4f width %.4f height %.4f'%(box[0]/W,box[1]/H,(box[2]-box[0])/W,(box[3]-box[1])/H),(box[2]-box[0],box[3]-box[1]))
rel=lambda x,y:((fx(x)*W-box[0])/(box[2]-box[0])*100,(fy(y)*H-box[1])/(box[3]-box[1])*100)
print('hatch %.2f%% %.2f%%'%rel(0,BY),'shoulder %.2f%% %.2f%%'%rel(.165,BY+.03),'crown %.2f%% %.2f%%'%rel(0,BY+.13)); print('pivot in sprite %.4f'%fy(P))
def soft(a,dx,dy,blur,k):
    s=Image.new('RGBA',a.size,(30,20,22,0)); al=a.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*k)); s.putalpha(al); o=Image.new('RGBA',a.size); o.paste(s,(dx,dy)); o.alpha_composite(a); return o
for q,sh in(('bride',(14,16,11,.62)),('veil',(10,12,9,.22)),('arm',(26,30,10,.42))): save(grade(soft(L[q],*sh),1.06,1.08,.99).crop(box),f'limo-{q}',84)
