"""Merge of a region worktree into the main folder: every block of lines the agent inserted is put before the base line that followed it (so it lands after what earlier merges put at the same spot). Replaced lines are only listed."""
import io, difflib, subprocess, sys, shutil, os
name = sys.argv[1]; base_dir = sys.argv[2] if len(sys.argv) > 2 else None
W = f'.work/wt-{name}/'; G = 'jalan-desa/src/gunung/'
rd = lambda p: io.open(p, encoding='utf-8', newline='').read().split('\r\n')
st = subprocess.run(['git', '-C', W, 'status', '--short'], capture_output=True, text=True).stdout.splitlines()
for l in st:
    f = l[3:].strip()
    if l.startswith('??'):
        if os.path.isdir(W + f): print('NEW DIR (by hand)', f); continue
        if os.path.exists(f): print('kept (already in the main folder)', f); continue
        shutil.copyfile(W + f, f); print('new', f); continue
    if base_dir and not os.path.exists(base_dir + '/' + os.path.basename(f)): print('skipped (not in the base folder: the worktree only carries the state it was made from)', f); continue
    bp = (base_dir + '/' + os.path.basename(f)) if base_dir and os.path.exists(base_dir + '/' + os.path.basename(f)) else None
    base = rd(bp) if bp else subprocess.run(['git', 'cat-file', '--filters', 'HEAD:' + f], capture_output=True).stdout.decode('utf-8').split('\r\n')
    th = rd(W + f); main = rd(f); ops = [o for o in difflib.SequenceMatcher(None, base, th, autojunk=False).get_opcodes() if o[0] != 'equal']
    if not ops: print('same as base', f); continue
    for op, i1, i2, j1, j2 in reversed(ops):
        if op != 'insert': print('BY HAND', f, op, 'base line', i1 + 1, ':', base[i1][:90]); continue
        nxt = base[i1]; c = main.count(nxt)
        if c != 1: print('BY HAND', f, 'anchor found', c, 'times:', nxt[:80]); continue
        k = main.index(nxt); main[k:k] = th[j1:j2]; print('ok', f, j2 - j1, 'lines before:', nxt[:50])
    io.open(f, 'w', encoding='utf-8', newline='').write('\r\n'.join(main))
