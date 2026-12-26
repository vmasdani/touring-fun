"""Dev-only: three-way merge for this code's long lines. git merges by line, so two edits in one long line always conflict.

    python tools/gabung.py OURS BASE THEIRS        OURS is rewritten in place

Lines that only one side changed are merged by `git merge-file`. In a block that both sides changed, every change THEIRS made
to BASE is applied to OURS word by word, found again by the words around it. Each is printed as ok or FAIL; do the FAILs by hand.
An "ok" can still be in the wrong place when the same words occur twice: run `node --check` on the result and read the changes.
All three files need the same line endings: take BASE with `git cat-file --filters HEAD:path > base.js` (plain `git show` gives LF).
"""
import difflib, io, re, subprocess, sys


def toks(s): return re.findall(r'\w+|\s+|[^\w\s]', s)


def merge(o, b, t):
    B, T = toks(b), toks(t)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, B, T, autojunk=False).get_opcodes():
        if op == 'equal': continue
        done = False
        for k in range(2, 60):
            pre, post = ''.join(B[max(0, i1 - k):i1]), ''.join(B[i2:i2 + k]); old = pre + ''.join(B[i1:i2]) + post; c = o.count(old)
            if c == 1: o = o.replace(old, pre + ''.join(T[j1:j2]) + post); done = True; break
            if c == 0: break
        print(('  ok   ' if done else '  FAIL ') + repr(''.join(B[i1:i2]))[:60] + ' -> ' + repr(''.join(T[j1:j2]))[:110])
    return o


def main():
    ours, base, theirs = sys.argv[1:4]
    out = subprocess.run(['git', 'merge-file', '-p', '--diff3', ours, base, theirs], capture_output=True).stdout.decode('utf-8')
    res = re.sub(r'<<<<<<< [^\n]*\n(.*?)\|\|\|\|\|\|\| [^\n]*\n(.*?)=======\r?\n(.*?)>>>>>>> [^\n]*\n', lambda m: merge(m.group(1), m.group(2), m.group(3)), out, flags=re.S)
    io.open(ours, 'w', encoding='utf-8', newline='').write(res); print('written', ours)


if __name__ == '__main__': main()
