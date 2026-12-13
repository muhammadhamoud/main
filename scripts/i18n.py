"""Translations without GNU gettext (not installed on Windows by default).

    python scripts/i18n.py extract     # collect strings into locale/<lang>/LC_MESSAGES/django.po (keeps translations)
    python scripts/i18n.py compile     # .po -> .mo (commit both; the server only reads .mo)
    python scripts/i18n.py missing     # list strings still untranslated
    python scripts/i18n.py fill ar my.json   # merge {"English": "translation"} pairs into a .po

Strings are found in templates as {% translate "..." %} / {% translate '...' as x %} and in Python as
_('...') / _("..."). Keep each string on one line; blocktranslate is not supported by this script."""
import ast
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ['ar']   # French is switched off for now; add 'fr' back with it in settings.LANGUAGES
PLURAL = {'ar': 'nplurals=6; plural=n==0 ? 0 : n==1 ? 1 : n==2 ? 2 : n%100>=3 && n%100<=10 ? 3 : n%100>=11 && n%100<=99 ? 4 : 5;',
          'fr': 'nplurals=2; plural=(n > 1);'}
TPL_RE = re.compile(r"""\{%\s*translate\s+(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)')""")


def extract_strings():
    found = {}
    for path in sorted((ROOT / 'templates').rglob('*.html')):
        rel = path.relative_to(ROOT).as_posix()
        for m in TPL_RE.finditer(path.read_text(encoding='utf-8')):
            found.setdefault(m.group(1) if m.group(1) is not None else m.group(2), rel)
    for path in sorted((ROOT / 'apps').rglob('*.py')):
        if 'migrations' in path.parts:
            continue
        rel = path.relative_to(ROOT).as_posix()
        for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == '_'
                    and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
                found.setdefault(node.args[0].value, rel)
    return found


def _esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def _unesc(s):
    return s.replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\')


def read_po(path):
    entries, msgid, msgstr, cur = {}, None, None, None
    if not path.exists():
        return entries
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.startswith('msgid '):
            if msgid is not None:
                entries[msgid] = msgstr
            msgid, msgstr, cur = _unesc(line[7:-1]), '', 'id'
        elif line.startswith('msgstr '):
            msgstr, cur = _unesc(line[8:-1]), 'str'
        elif line.startswith('"') and cur:
            if cur == 'id':
                msgid += _unesc(line[1:-1])
            else:
                msgstr += _unesc(line[1:-1])
    if msgid is not None:
        entries[msgid] = msgstr
    entries.pop('', None)
    return entries


def write_po(lang, strings, translations):
    path = ROOT / 'locale' / lang / 'LC_MESSAGES' / 'django.po'
    path.parent.mkdir(parents=True, exist_ok=True)
    out = ['msgid ""', 'msgstr ""', f'"Language: {lang}\\n"', '"MIME-Version: 1.0\\n"',
           '"Content-Type: text/plain; charset=UTF-8\\n"', '"Content-Transfer-Encoding: 8bit\\n"',
           f'"Plural-Forms: {PLURAL[lang]}\\n"', '']
    for msgid, source in strings.items():
        out += [f'#: {source}', f'msgid "{_esc(msgid)}"', f'msgstr "{_esc(translations.get(msgid, ""))}"', '']
    path.write_text('\n'.join(out), encoding='utf-8')
    return path


def compile_mo(lang):
    po = ROOT / 'locale' / lang / 'LC_MESSAGES' / 'django.po'
    entries = {k: v for k, v in read_po(po).items() if v}
    header = (f'Language: {lang}\nMIME-Version: 1.0\nContent-Type: text/plain; charset=UTF-8\n'
              f'Content-Transfer-Encoding: 8bit\nPlural-Forms: {PLURAL[lang]}\n')
    entries[''] = header
    keys = sorted(entries)
    ids = b''.join(k.encode('utf-8') + b'\0' for k in keys)
    strs = b''.join(entries[k].encode('utf-8') + b'\0' for k in keys)
    n = len(keys)
    o_ids, o_strs = 7 * 4, 7 * 4 + n * 8
    base_ids = 7 * 4 + n * 16
    base_strs = base_ids + len(ids)
    id_table, str_table, pi, ps = [], [], 0, 0
    for k in keys:
        b = k.encode('utf-8'); id_table += [len(b), base_ids + pi]; pi += len(b) + 1
        s = entries[k].encode('utf-8'); str_table += [len(s), base_strs + ps]; ps += len(s) + 1
    data = struct.pack('Iiiiiii', 0x950412de, 0, n, o_ids, o_strs, 0, 0)
    data += struct.pack(f'{2 * n}i', *id_table) + struct.pack(f'{2 * n}i', *str_table) + ids + strs
    mo = po.with_suffix('.mo')
    mo.write_bytes(data)
    return mo, n - 1


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'extract'
    if cmd == 'extract':
        strings = extract_strings()
        for lang in LANGS:
            po = ROOT / 'locale' / lang / 'LC_MESSAGES' / 'django.po'
            path = write_po(lang, strings, read_po(po))
            print(f'{path.relative_to(ROOT)}: {len(strings)} strings')
    elif cmd == 'compile':
        for lang in LANGS:
            mo, n = compile_mo(lang)
            print(f'{mo.relative_to(ROOT)}: {n} translations')
    elif cmd == 'missing':
        for lang in LANGS:
            entries = read_po(ROOT / 'locale' / lang / 'LC_MESSAGES' / 'django.po')
            todo = [k for k, v in entries.items() if not v]
            print(f'{lang}: {len(todo)} missing')
            for k in todo:
                print('   ', k)
    elif cmd == 'fill':
        lang, src = sys.argv[2], sys.argv[3]
        pairs = json.loads(Path(src).read_text(encoding='utf-8'))
        po = ROOT / 'locale' / lang / 'LC_MESSAGES' / 'django.po'
        current = read_po(po)
        unknown = [k for k in pairs if k not in current]
        current.update({k: v for k, v in pairs.items() if k in current})
        write_po(lang, extract_strings(), current)
        print(f'{lang}: filled {len(pairs) - len(unknown)}; not in the templates: {len(unknown)}')
        for k in unknown:
            print('   ?', k)
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
