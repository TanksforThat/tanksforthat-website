S=/home/user/tanksforthat-website/work/scan; B=$S/mvsb/bin; cd $S; rm -rf wdense wmvs wdensedone; mkdir wmvs
colmap image_undistorter --image_path img2 --input_path wsub --output_path wdense --max_image_size 1280 > wund.log 2>&1
cd wmvs; $B/InterfaceCOLMAP -i ../wdense -o scene.mvs --image-folder ../wdense/images > if.log 2>&1
nice $B/DensifyPointCloud scene.mvs --resolution-level 0 --max-threads 3 --number-views 5 > dn.log 2>&1
nice $B/ReconstructMesh scene_dense.mvs --max-threads 4 -d 1.5 > rm.log 2>&1
nice $B/TextureMesh scene_dense_mesh.mvs --max-threads 4 --resolution-level 0 --decimate 0.4 --local-seam-leveling 0 --export-type obj -o tex.obj > tx.log 2>&1
echo done > ../wdensedone
