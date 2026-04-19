import json
import re
from pathlib import Path
from typing import Iterable, List


def dump_jsonl(items: Iterable[dict], path: Path) -> None:
    with open(path, 'w', encoding='utf-8') as f:
        for x in items:
            f.write(json.dumps(x, ensure_ascii=False) + '\n')


def load_jsonl(path: Path) -> List[dict]:
    out: List[dict] = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            out.append(json.loads(line))
    return out


IGNORES = re.compile(r"(구독|좋아요|알림|sponsor|https?://\S+|문의|이벤트|쿠폰)")


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", ' ', text).strip()
    text = IGNORES.sub('', text)
    return text


def shingles_3(text: str):
    toks = list(text)
    return {''.join(toks[i:i + 3]) for i in range(max(0, len(toks) - 2))}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0
