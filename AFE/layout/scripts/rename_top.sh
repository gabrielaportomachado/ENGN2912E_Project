#!/bin/bash
# rename_top.sh REPO NEWNAME : rename the submitted top cell dbs_afe_top -> NEWNAME (GDS cell + file, SPICE subckt + file, lvs_config, README),
# then re-run full-chip DRC (antenna, off-grid) and LVS on the renamed submission files. Does not commit.
set -euo pipefail
REPO=$1; NEW=$2; OLD=dbs_afe_top
[[ $NEW =~ ^[A-Za-z][A-Za-z0-9_]*$ ]] || { echo "bad name $NEW"; exit 1; }
export PATH=/foss/tools/klayout:/foss/tools/magic/bin:/foss/tools/netgen/bin:$PATH
cd "$REPO"
python3 - "$OLD" "$NEW" <<'PY'
import sys, klayout.db as db
old, new = sys.argv[1:3]
ly = db.Layout(); ly.read(f'gds/{old}.gds')
assert [c.name for c in ly.top_cells()] == [old]
assert not ly.has_cell(new), f'{new} already exists as a subcell'
ly.top_cell().name = new
ly.write(f'gds/{new}.gds')
chk = db.Layout(); chk.read(f'gds/{new}.gds')
assert [c.name for c in chk.top_cells()] == [new] and chk.top_cell().dbbox() == db.DBox(0, 0, 1110, 1110)
print('GDS top cell ->', new)
PY
git rm -q gds/$OLD.gds
sed -e "s/^\.subckt $OLD /.subckt $NEW /" -e "s/^\.ends $OLD\$/.ends $NEW/" -e "s/^\* File $OLD.spice: the LVS top (L3), self-contained.  $OLD /* File $NEW.spice: the LVS top (L3), self-contained (top cell renamed from $OLD).  $NEW /" spice/$OLD.spice > spice/$NEW.spice
git rm -q spice/$OLD.spice
grep -q "^\.subckt $NEW " spice/$NEW.spice && grep -q "^\.ends $NEW$" spice/$NEW.spice
sed -i "s/\"TOP_SOURCE\": \"$OLD\"/\"TOP_SOURCE\": \"$NEW\"/" lvs_config.json; grep -q "\"TOP_SOURCE\": \"$NEW\"" lvs_config.json
sha=$(sha1sum gds/$NEW.gds | cut -d' ' -f1)
sed -i -e "1s/^# $OLD:/# $NEW:/" \
  -e "s#| top cell / GDS | \`$OLD\` (macro name pending the organizer) / \`gds/$OLD.gds\` (sha1 [0-9a-f]*)#| top cell / GDS | \`$NEW\` (renamed from $OLD; layout unchanged) / \`gds/$NEW.gds\` (sha1 $sha)#" \
  -e "s#\`gds/$OLD.gds\`, \`spice/$OLD.spice\` (= \`AFE/layout/lvs/$OLD.spice\`, copied by L4)#\`gds/$NEW.gds\`, \`spice/$NEW.spice\` (= \`AFE/layout/lvs/$OLD.spice\` with the top subckt renamed)#" README.md
sed -i "s#on gds/$OLD.gds against#on gds/$NEW.gds (top cell $NEW) against#" info.yaml
git add gds/$NEW.gds spice/$NEW.spice
O=${AFE_RECHECK:-AFE/layout/sim/flow}; mkdir -p "$O"
python3 AFE/layout/scripts/flow.py drc --gds gds/$NEW.gds --top $NEW --out "$O" --antenna &
python3 AFE/layout/scripts/flow.py lvs --gds gds/$NEW.gds --top $NEW --ref spice/$NEW.spice --ref-verilog verilog/gl/afe_dig.v --out "$O" &
wait
python3 -I -c "
import json,sys; d=json.load(open('$O/$NEW.drc.json')); l=json.load(open('$O/$NEW.lvs.json'))
print('DRC', d['ran'], d['total'], 'antenna', d['antenna'], '| LVS', l['final'], 'pin_mismatch', l['pin_mismatch'])
sys.exit(0 if d['ran'] and d['total']==0 and l['match'] and not l['pin_mismatch'] else 1)"
