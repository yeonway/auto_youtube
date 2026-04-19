from pathlib import Path


STYLE = {
    'sent_min': 8,
    'sent_max': 16,
}


def compose_script(outline, outdir: Path):
    paras = [
        '오늘 다룰 주제를 30초 안에 훑고 갈 수 있도록 핵심 문제를 먼저 정리합니다.',
        '각 주장 뒤에는 왜 중요한지, 어떤 데이터에서 나왔는지를 한 문단으로 묶어줍니다.',
        '실행 절차는 1-2-3 단계로 끊고 각 단계마다 체크포인트를 덧붙입니다.',
        '주의 사항과 한계, 필요한 리소스를 빠르게 읊고 바로 실전에 쓸 수 있도록 돕습니다.',
        '끝에서는 핵심 문장만 다시 읊어 반복 각인을 유도합니다.'
    ]
    script_txt = '\n\n'.join(paras)
    (outdir / 'script.txt').write_text(script_txt, encoding='utf-8')
    return script_txt
