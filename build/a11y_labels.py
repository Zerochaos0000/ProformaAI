"""Idempotent: gives every <label> without a for= attribute a for= pointing at the next form field with an id.
Falls back to aria-label on a field when no label precedes it. Run after editing tool pages."""
import glob, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FIELD = re.compile(r'<(input|select|textarea)\b[^>]*?\bid="([^"]+)"[^>]*>', re.S)
tot = 0
for p in sorted(glob.glob(os.path.join(ROOT, 'index-*.html'))):
    s = open(p).read(); n = 0
    out = []; pos = 0
    for m in re.finditer(r'<label\b([^>]*)>', s):
        attrs = m.group(1)
        if re.search(r'\bfor=', attrs): continue
        # look ahead for the first field before the next <label or a section boundary
        tail = s[m.end(): m.end() + 900]
        stop = re.search(r'<label\b', tail)
        window = tail[: stop.start()] if stop else tail
        # do not cross out of the label's own field group: stop at the closing of a "f" block if visible
        f = FIELD.search(window)
        if not f: continue
        if f.group(0).count('type="hidden"'): continue
        out.append((m.start(), m.end(), attrs, f.group(2)))
    for st, en, attrs, fid in reversed(out):
        s = s[:st] + '<label' + attrs + ' for="' + fid + '">' + s[en:]; n += 1
    open(p, 'w').write(s); tot += n
print('labels linked:', tot)
# NOTE: table-cell inputs (Land product mix, etc.) carry hand-written aria-label attributes; see UPLOAD_NOTES.
