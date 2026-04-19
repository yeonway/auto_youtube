import json
from pathlib import Path


def make(script_txt: str, outline: dict, outdir: Path):
    title = '핵심만 보는 오늘의 요약'
    desc = (
        '공개 자막/설명/챕터 텍스트를 바탕으로 재구성한 정보 요약 영상입니다.\n'
        '00:00 인트로\n01:00 핵심 정리\n02:00 실행 단계\n#지식 #요약 #자동화\n'
    )
    tags = ['지식', '요약', '자동화', '학습', '튜토리얼']
    thumb_texts = ['핵심만 보기', '3분 요약', '바로 써먹기']
    meta = {'title': title, 'description': desc, 'tags': tags, 'thumb_texts': thumb_texts}
    (outdir / 'metadata.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    return meta
