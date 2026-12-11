#!/usr/bin/env python3
"""mk_tables_r2e.py (REVIEW R23): the R13 table format for the top benches with PDK pads.  For every case directory under AFE/layout/sim/r2e/ that holds top_*.json: compare.py --checks <those> --post <dir>
(-> compare_sel.json) against the reference WITHOUT the pad (default: the committed AFE/layout/sim/post/top_*.json, same netlists, same corners), then one row per limit row of accept_limits.json:
value without the pad, with the pad, delta, limit, margin without / with, result.  Writes AFE/layout/sim/r2e/r2e_table.md and .json.
usage: python3 AFE/layout/sim/r2e/mk_tables_r2e.py [case[=refdir] ...]     (cases: stim_pads, e2e_pads, supply_pads_2mhz, supply_pads_3mhz; refdir default = AFE/layout/sim/post)"""
import os, sys, json, subprocess, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'AFE', 'layout', 'sim', 'recpad'))
from mk_tables import margin, key
SCR = os.environ.get('AFE_SCRATCH', '/tmp/rev2_scratch')


def compare(d, checks):
    subprocess.run([sys.executable, os.path.join(REPO, 'AFE', 'layout', 'tb', 'compare.py'), '--checks', ','.join(checks), '--post', d, '--quiet'], check=False, capture_output=True)
    return json.load(open(os.path.join(d, 'compare_sel.json')))


def rows_of(j):
    return {key(r): r for r in j['rows']}


def main():
    args = sys.argv[1:] or ['stim_pads', 'e2e_pads', 'supply_pads_2mhz', 'supply_pads_3mhz']
    out, allj, summary = [], {}, []
    for a in args:
        case, _, ref = a.partition('=')
        d = os.path.join(HERE, case)
        checks = sorted(f[:-5] for f in os.listdir(d) if f.startswith('top_') and f.endswith('.json'))
        if not checks:
            continue
        refd = ref or os.path.join(REPO, 'AFE', 'layout', 'sim', 'post')
        rd = os.path.join(SCR, 'r2e', '_ref_' + case); os.makedirs(rd, exist_ok=True)
        for c in checks:
            shutil.copy(os.path.join(refd, c + '.json'), rd)
        pj = compare(d, checks); rj = compare(rd, checks)
        prow, rrow = rows_of(pj), rows_of(rj)
        g = lambda x: ('%.5g' % x) if isinstance(x, (int, float)) and x == x else ('nan' if isinstance(x, float) else '-')
        rows = []
        for k, r in prow.items():
            if r['status'] == 'info' or not r['limit']:
                continue
            q = rrow.get(k); v, v0 = r['post'], (q['post'] if q else None)
            dl = (v - v0) if isinstance(v, (int, float)) and isinstance(v0, (int, float)) else None
            rows.append(dict(check=k[0], corner=k[1], value=k[2], without=v0, with_pad=v, delta=dl, limit=r['limit'], status=r['status'], status_without=(q['status'] if q else '-'),
                             margin_with=(margin(r['limit'], v) if isinstance(v, (int, float)) else None), margin_without=(margin(r['limit'], v0) if isinstance(v0, (int, float)) else None)))
        nf = sum(r['status'] == 'FAIL' for r in rows); nw = sum(r['status'] == 'WARN' for r in rows); nf0 = sum(r['status_without'] == 'FAIL' for r in rows)
        worse = [r for r in rows if r['status'] != r['status_without'] and (r['status'] == 'FAIL' or (r['status'] == 'WARN' and r['status_without'] == 'PASS'))]
        summary.append('| %s | %d | %d PASS / %d WARN / %d FAIL | %d FAIL | %d |' % (case, len(rows), len(rows) - nf - nw, nw, nf, nf0, len(worse)))
        allj[case] = rows
        out += ['', '## %s' % case, '', 'source: %s (with pads), %s (without)' % (os.path.relpath(d, REPO), os.path.relpath(refd, REPO)), '', '| check | corner | value | without pad | with pad | delta | limit | margin without | margin with | without -> with |', '|---|---|---|---|---|---|---|---|---|---|']
        for r in rows:
            out.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s -> %s |' % (r['check'], r['corner'], r['value'], g(r['without']), g(r['with_pad']), g(r['delta']), r['limit'], g(r['margin_without']), g(r['margin_with']), r['status_without'], r['status']))
    md = ['# R2E r2e_table.md (written by mk_tables_r2e.py; limits = AFE/layout/accept_limits.json, unchanged)', '', '| case | rows with a limit | with the pad | without the pad | rows worse with the pad |', '|---|---|---|---|---|'] + summary + out
    open(os.path.join(HERE, 'r2e_table.md'), 'w').write('\n'.join(md) + '\n')
    json.dump(allj, open(os.path.join(HERE, 'r2e_table.json'), 'w'), indent=1)
    print('\n'.join(summary))


if __name__ == '__main__':
    main()
