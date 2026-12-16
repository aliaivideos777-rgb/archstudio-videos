"""Build segs.json from ElevenLabs word timings.
usage: python3 make_segs.py   (run inside vNN folder with script.py, words.json, p1.mp3)
words.json: {"p1":[word start times...], "p2":[...], "p2end": last word end}
Part 1 = S[:SPLIT], part 2 = S[SPLIT:]; SPLIT = number of sentences in part 1 (env SPLIT, default 9).
Audio layout must match: p1 delayed 0.3 s, then 0.45 s pad, then p2, then 0.45 s pad."""
import json, os, subprocess
from script import S
SPLIT = int(os.environ.get('SPLIT', 9))
W = json.load(open('words.json'))
d1 = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','p1.mp3'],capture_output=True,text=True).stdout)
sp = [s[2] if len(s) > 2 else s[1] for s in S]
def st(sents, starts, off):
    out = []; i = 0
    for s in sents: out.append(starts[i] + off); i += len(s.split())
    assert i == len(starts), ('word count mismatch', i, len(starts))
    return out
o2 = 0.3 + d1 + 0.45
starts = st(sp[:SPLIT], W['p1'], 0.3) + st(sp[SPLIT:], W['p2'], o2)
ends = starts[1:] + [o2 + W['p2end'] + 0.2]
segs = [(round(a - 0.05 if i else a, 2), round(b - 0.05, 2), S[i][0], S[i][1]) for i, (a, b) in enumerate(zip(starts, ends))]
json.dump(segs, open('segs.json', 'w'), ensure_ascii=False)
print('p1 duration', round(d1, 2), 'voice end', segs[-1][1], '-> END =', int(segs[-1][1] + 2.5))
