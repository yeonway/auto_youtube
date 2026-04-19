import re
from pathlib import Path

from .utils import dump_jsonl


KEY_PATTERNS = [r"질문", r"통계", r"결과", r"증가", r"감소", r"권장", r"방법", r"절차"]


def to_claims(raw_notes, outdir: Path):
    claims = []
    for n in raw_notes:
        text = n['text']
        if any(re.search(p, text) for p in KEY_PATTERNS):
            claims.append({
                'claim': text,
                'evidence': [{'video_id': n['video_id'], 'ts': n['ts']}],
                'type': 'fact',
                'confidence': 0.6
            })
    dump_jsonl(claims, outdir / 'claims.jsonl')
    return claims
