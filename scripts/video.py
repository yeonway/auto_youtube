from pathlib import Path


def compose(script_txt: str, meta: dict, outdir: Path):
    (outdir / 'captions.srt').write_text('1\n00:00:00,000 --> 00:00:02,000\n자막 예시\n', encoding='utf-8')
    (outdir / 'thumbnail.jpg').write_bytes(b'')
    (outdir / 'video.mp4').write_bytes(b'')
    return {
        'video': outdir / 'video.mp4',
        'thumbnail': outdir / 'thumbnail.jpg',
        'captions': outdir / 'captions.srt'
    }
