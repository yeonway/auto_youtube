import json
from pathlib import Path


def make_outline(claims, outdir: Path):
    outline = {
        'outline': [
            '문제 제기', '핵심 정리', '실행 절차', '주의/한계', '요약'
        ],
        'shots': [
            {'sec': 0, 'type': 'title', 'text': '오늘의 주제'},
            {'sec': 5, 'type': 'broll', 'text': '키워드 관련 B-roll'},
        ]
    }
    (outdir / 'outline.json').write_text(json.dumps(outline, ensure_ascii=False, indent=2), encoding='utf-8')
    return outline
