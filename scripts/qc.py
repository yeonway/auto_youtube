from pathlib import Path

from .utils import shingles_3, jaccard

THRESH = 0.82


def ensure_pass(script_txt: str, raw_notes, outdir: Path):
    A = shingles_3(script_txt)
    max_sim = 0.0
    for n in raw_notes[:2000]:
        B = shingles_3(n['text'])
        sim = jaccard(A, B)
        if sim > max_sim:
            max_sim = sim
        if sim >= THRESH:
            raise RuntimeError(f'표현 유사도 초과: {sim:.3f} >= {THRESH}')
    (outdir / 'qc_report.txt').write_text(f'max_sim={max_sim:.3f}\n', encoding='utf-8')
