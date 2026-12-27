#!/bin/bash
# The Chieftain rebuilt from the owner's two clips (work/uploads): a drone orbit of its right side and a ground-level walk to its nose.
# Needs: apt colmap, OpenMVS v2.2.0 built without CUDA (bin in work/scan/mvsb/bin), pip pycolmap scipy trimesh bpy. About two hours on 4 cores.
# Each step writes into work/scan; run them one at a time and look at the pictures they make before going on.
set -e; S=/home/user/tanksforthat-website/work/scan; U=/home/user/tanksforthat-website/work/uploads; H=/home/user/tanksforthat-website/model/scan; mkdir -p $S/img $S/img2 $S/mask; cd $S
# 1 frames: every 5th of the drone orbit (before it flies away), every 8th of the walk
ffmpeg -v error -y -i $U/1792266841424-1080.mov -t 17.5 -vf "select='not(mod(n\,5))'" -vsync 0 -q:v 2 img/%04d.jpg
ffmpeg -v error -y -i $U/02d28396-IMG_1987.mp4 -vf "select='not(mod(n\,8))'" -vsync 0 -q:v 2 img2/w%04d.jpg
# 2 drone camera path. The lens must be solved as a fisheye (OPENCV_FISHEYE): with a plain radial lens the tank's straight side comes out bowed.
python3 $H/masks.py; ls img | awk 'NR%2==1' > list.txt
colmap feature_extractor --database_path db_fish.db --image_path img --ImageReader.mask_path mask --ImageReader.single_camera 1 --ImageReader.camera_model OPENCV_FISHEYE --ImageReader.camera_params 650,650,540,960,0,0,0,0 --SiftExtraction.use_gpu 0 --SiftExtraction.max_num_features 6000
colmap sequential_matcher --database_path db_fish.db --SiftMatching.use_gpu 0 --SequentialMatching.overlap 10 --SequentialMatching.quadratic_overlap 1
mkdir -p sp_fish; colmap mapper --database_path db_fish.db --image_path img --output_path sp_fish --image_list_path list.txt --Mapper.ba_refine_extra_params 1 --Mapper.ba_refine_principal_point 0
# 3 drone dense cloud, mesh, texture (mvs2/tex.obj), then the tank's own frame in metres (crop2.blend)
bash $H/dense.sh; python3 $H/frame2.py
# 4 mirrored whole, measured faces only, the built gun
python3 $H/build.py; python3 $H/stretch.py; python3 $H/support.py; python3 $H/build2.py
# 5 the nose from the walk clip: camera path, dense on the frames that show the front, fitted to the drone scan
bash $H/walk.sh; ls img2 | awk -F'[w.]' '$2+0<100' > wdel.txt; mkdir -p wsub; colmap image_deleter --input_path wsp/1 --output_path wsub --image_names_path wdel.txt
bash $H/wdense.sh; python3 $H/walkframe.py; python3 $H/front.py
# 6 join, fill the gaps from their edges, save v4.blend; pictures of it; a smaller copy
python3 $H/build4.py; python3 $H/persp.py v4.blend v4; python3 $H/export.py
