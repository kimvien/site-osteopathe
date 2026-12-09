#!/usr/bin/env python3
"""Minifie styles.src.css vers styles.css.

Source unique de verite : styles.src.css. Ne jamais editer styles.css a la main.
Usage :  python3 tools/build-css.py          (ecrit styles.css)
         python3 tools/build-css.py --check  (verifie que styles.css est a jour)
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / 'styles.src.css', ROOT / 'styles.css'
HEADER = '/* Genere par tools/build-css.py depuis styles.src.css - ne pas editer. */\n'


def minify(css: str) -> str:
    out, i, n = [], 0, len(css)
    while i < n:
        c = css[i]
        # chaines : recopiees telles quelles
        if c in '"\'':
            q = c; j = i + 1
            while j < n:
                if css[j] == '\\': j += 2; continue
                if css[j] == q: break
                j += 1
            out.append(css[i:j + 1]); i = j + 1; continue
        # url(...) non quote : recopie tel quel
        if css.startswith('url(', i):
            j = css.index(')', i)
            out.append(re.sub(r'\s+', '', css[i:j + 1])); i = j + 1; continue
        # commentaires : supprimes
        if css.startswith('/*', i):
            j = css.find('*/', i + 2)
            i = (j + 2) if j != -1 else n; continue
        # espaces : reduits a un seul, puis elagues autour des separateurs
        if c.isspace():
            j = i
            while j < n and css[j].isspace(): j += 1
            out.append(' '); i = j; continue
        out.append(c); i += 1
    s = ''.join(out)
    # elague les espaces autour des separateurs, hors parentheses de fonctions
    s = re.sub(r'\s*([{}:;,])\s*', r'\1', s)
    s = re.sub(r'\s*([>~])\s*', r'\1', s)
    s = re.sub(r';\}', '}', s)
    # NE PAS toucher aux espaces autour de '+' : ils sont obligatoires dans calc()
    # (calc(72px + env(...)) casse sans eux). Le gain sur le combinateur '+' est negligeable.
    s = re.sub(r'\(\s+', '(', s)
    s = re.sub(r'\s+\)', ')', s)
    s = re.sub(r'\s{2,}', ' ', s)
    return s.strip()


def main() -> int:
    src = SRC.read_text(encoding='utf-8')
    built = minify(src)
    if '--check' in sys.argv:
        cur = OUT.read_text(encoding='utf-8') if OUT.exists() else ''
        if cur.strip() != (HEADER + built).strip():
            print('styles.css n est pas a jour : relancez python3 tools/build-css.py')
            return 1
        print('styles.css est a jour.')
        return 0
    OUT.write_text(HEADER + built + '\n', encoding='utf-8')
    print('styles.css ecrit : %d -> %d octets (-%.0f%%)'
          % (len(src), len(built), 100 * (1 - len(built) / len(src))))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
