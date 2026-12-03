gds flatglob *$$*
gds read /foss/designs/ENGN2912E_Project/AFE/layout/top/dbs_afe_top.gds
load dbs_afe_top
select top cell
extract path /tmp/l3b_scratch/hext
extract all
ext2spice lvs
ext2spice cthresh 0.01
ext2spice hierarchy off
ext2spice -p /tmp/l3b_scratch/hext -o /tmp/l3b_scratch/hext/top_hier_flat.spice
puts "HEXT_DONE"
quit -noprompt
