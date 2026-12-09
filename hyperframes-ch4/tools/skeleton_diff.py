"""Phonetic-skeleton diff: compare Urdu-script whisper transcript vs Roman script.

Urdu-script words are transliterated to a consonant skeleton; Roman script
words are reduced to the same skeleton. difflib then finds SKIP / ADD /
REWORD stretches. Used for Ch4 word-times deviation reports.

Usage: python3 skeleton_diff.py <wordtimes.json> <seg_number>
"""
import json
import re
import sys
import difflib

URDU_MAP = {
    'پ': 'p', 'ب': 'b', 'ت': 't', 'ٹ': 't', 'ث': 's', 'ج': 'j', 'چ': 'ch',
    'ح': 'h', 'خ': 'kh', 'د': 'd', 'ڈ': 'd', 'ذ': 'z', 'ر': 'r', 'ڑ': 'r',
    'ز': 'z', 'ژ': 'zh', 'س': 's', 'ش': 'sh', 'ص': 's', 'ض': 'z', 'ط': 't',
    'ظ': 'z', 'ع': '', 'غ': 'gh', 'ف': 'f', 'ق': 'k', 'ک': 'k', 'گ': 'g',
    'ل': 'l', 'م': 'm', 'ن': 'n', 'و': 'w', 'ہ': 'h', 'ھ': 'h', 'ی': 'y',
    'ے': 'e', 'ں': 'n', 'ء': '', 'آ': 'a', 'ا': 'a', 'ۓ': 'e', 'ۃ': 'h',
    'ۂ': '', 'ـ': '',
}

NUM_WORDS = {
    'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5',
    'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10',
    'first': '1', 'second': '2',
    'ایک': '1', 'دو': '2', 'تین': '3', 'چار': '4', 'پانچ': '5',
    'چھ': '6', 'سات': '7', 'آٹھ': '8', 'نو': '9', 'دس': '10',
    'واحد': '1', 'پہلا': '1', 'دوسرا': '2',
}

DIGRAPHS = [('kh', 'K'), ('gh', 'G'), ('ch', 'C'), ('sh', 'S'), ('zh', 'Z')]


def skeleton(word):
    if word in NUM_WORDS:
        return NUM_WORDS[word]
    if re.search(r'[\u0600-\u06FF]', word):
        t = ''.join(URDU_MAP.get(ch, '') for ch in word)
    else:
        t = word.lower()
        if t in NUM_WORDS:
            return NUM_WORDS[t]
    t = re.sub(r'[^a-z0-9]', '', t)
    for d, r in DIGRAPHS:
        t = t.replace(d, r)
    t = re.sub(r'[aeiouwy]', '', t)
    t = re.sub(r'(.)\1+', r'\1', t)  # collapse doubles
    return t


def tokenize(text):
    # split on whitespace AND punctuation so "worker-1" -> worker, 1
    return [t for t in re.split(r'[\s\-/.,:;()\[\]{}"\']+', text) if t]


def script_words(n):
    text = open('/home/hatch/workspace/kubernetes-teaching/chapter-04-video/VOICEOVER-SCRIPT-CH4-RECORD.md', encoding='utf-8').read()
    blocks = [b.strip() for b in text.split('\n---\n')]
    b = blocks[n - 1]
    b = re.sub(r'\[PAUSE:.*?\]', '', b)
    return tokenize(b)


def diff(seg, model):
    p = f'/home/hatch/workspace/kubernetes-teaching/hyperframes-ch4/word-times/{seg}-{model}.json'
    d = json.load(open(p, encoding='utf-8'))
    ws = d['words']
    n = int(seg[3:])
    sw = script_words(n)
    s_skel = [skeleton(w) for w in sw]
    t_skel = [skeleton(w['w']) for w in ws]
    # drop empty skeletons (pure-vowel words like 'yeh', 'a') from both, keep index maps
    s_idx = [i for i, s in enumerate(s_skel) if s]
    t_idx = [i for i, s in enumerate(t_skel) if s]
    sm = difflib.SequenceMatcher(a=[s_skel[i] for i in s_idx],
                                 b=[t_skel[i] for i in t_idx], autojunk=False)
    print(f"== {seg}-{model}: script {len(sw)}w / transcript {len(ws)}w / seq-match {sm.ratio():.3f}")
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        si1 = s_idx[i1] if i1 < len(s_idx) else len(sw)
        si2 = (s_idx[i2 - 1] + 1) if 0 < i2 <= len(s_idx) else len(sw)
        tj1 = t_idx[j1] if j2 > j1 else None
        if tag == 'delete' and i2 - i1 >= 8:
            print(f"  SKIP  script[{si1}:{si2}] ({si2-si1}w): {' '.join(sw[si1:si2])}")
        elif tag == 'insert' and j2 - j1 >= 8:
            t0, t1 = ws[t_idx[j1]], ws[t_idx[j2 - 1]]
            print(f"  ADD   @{t0['start']:.0f}-{t1['end']:.0f}s ({j2-j1}w): {' '.join(w['w'] for w in ws[t_idx[j1]:t_idx[j2-1]+1])}")
        elif tag == 'replace' and (i2 - i1 >= 8 or j2 - j1 >= 8):
            t0, t1 = ws[t_idx[j1]], ws[t_idx[j2 - 1]]
            print(f"  REWORD script[{si1}:{si2}] @{t0['start']:.0f}-{t1['end']:.0f}s:")
            print(f"    script: {' '.join(sw[si1:si2])}")
            print(f"    said:   {' '.join(w['w'] for w in ws[t_idx[j1]:t_idx[j2-1]+1])}")
    # long gaps
    prev = 0.0
    gaps = []
    for w in ws:
        if w['start'] - prev > 4.0:
            gaps.append((round(prev, 1), round(w['start'], 1)))
        prev = max(prev, w['end'])
    if gaps:
        print(f"  long gaps (>4s): {gaps}")
    # repeated-phrase loop check: any 6-word window repeated
    toks = [w['w'] for w in ws]
    seen = {}
    loops = []
    for i in range(len(toks) - 5):
        key = ' '.join(toks[i:i + 6])
        if key in seen and i - seen[key] < 120:
            loops.append((ws[i]['start'], key))
        else:
            seen[key] = i
    if loops:
        print(f"  possible repeat loops: {len(loops)} e.g. @{loops[0][0]:.0f}s '{loops[0][1]}'")
    return sm.ratio()


if __name__ == '__main__':
    diff(sys.argv[1], sys.argv[2])
