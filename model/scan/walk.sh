S=/home/user/tanksforthat-website/work/scan; B=$S/mvsb/bin; cd $S; rm -rf wdb.db wsp wdense wmvs walkdone; mkdir wsp wmvs
colmap feature_extractor --database_path wdb.db --image_path img2 --ImageReader.single_camera 1 --ImageReader.camera_model RADIAL --SiftExtraction.use_gpu 0 --SiftExtraction.max_num_features 6000 > wfe.log 2>&1
colmap sequential_matcher --database_path wdb.db --SiftMatching.use_gpu 0 --SequentialMatching.overlap 12 --SequentialMatching.quadratic_overlap 1 > wma.log 2>&1
colmap mapper --database_path wdb.db --image_path img2 --output_path wsp --Mapper.ba_refine_extra_params 1 --Mapper.ba_global_images_ratio 1.3 --Mapper.ba_global_points_ratio 1.3 --Mapper.ba_global_max_num_iterations 25 --Mapper.ba_global_max_refinements 2 > wmap.log 2>&1
echo sfm > walkdone
