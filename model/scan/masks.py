"""Masks for the drone frames: the drone maker's mark and the sky hold nothing that stays put."""
import os,numpy as np,cv2
S='/home/user/tanksforthat-website/work/scan/';os.makedirs(S+'mask',exist_ok=True)
for f in sorted(os.listdir(S+'img')):
    a=cv2.imread(S+'img/'+f);h,w=a.shape[:2];m=np.full((h,w),255,np.uint8);m[150:260,80:560]=0
    hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);sky=((hsv[...,2]>150)&(hsv[...,1]<70));sky[int(h*.62):]=False;m[cv2.morphologyEx(sky.astype(np.uint8),cv2.MORPH_OPEN,np.ones((15,15),np.uint8))>0]=0
    cv2.imwrite(S+'mask/'+f+'.png',m)
