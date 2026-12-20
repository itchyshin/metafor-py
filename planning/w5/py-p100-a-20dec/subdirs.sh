W5="/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w5"
cd /Users/z3437171/local-scratch/lanes/py-p100-a
for d in lanes/*; do s="$W5/$(cat $d/SOURCE-LANE.txt)"; for sub in "$s"/*/; do [ -d "$sub" ] || continue; n=$(basename "$sub"); [ "$n" = prev ] && continue; [ -e "$d/$n" ] && continue; [ $(du -sm "$sub" | cut -f1) -lt 100 ] && cp -cR "${sub%/}" "$d/$n"; done; done
