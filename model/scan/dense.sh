S=/home/user/tanksforthat-website/work/scan; B=$S/mvsb/bin; cd $S; rm -rf dense2 mvs2; mkdir mvs2
colmap image_undistorter --image_path img --input_path sp_fish/0 --output_path dense2 --max_image_size 1920 > und2.log 2>&1
cd mvs2; $B/InterfaceCOLMAP -i ../dense2 -o scene.mvs --image-folder ../dense2/images > if.log 2>&1
nice $B/DensifyPointCloud scene.mvs --resolution-level 1 --max-threads 4 --number-views 6 > dn.log 2>&1
nice $B/ReconstructMesh scene_dense.mvs --max-threads 4 -d 1.5 > rm.log 2>&1
nice $B/TextureMesh scene_dense_mesh.mvs --max-threads 4 --resolution-level 0 --export-type obj -o tex.obj > tx.log 2>&1
echo done > alldone
