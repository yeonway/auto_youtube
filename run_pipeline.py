import datetime as dt
import os
from pathlib import Path

from dotenv import load_dotenv

from scripts import crawl_channel, fetch_texts, extract, plan, write, qc, meta, video, upload


load_dotenv()
BASE = Path(__file__).resolve().parent
TODAY = dt.datetime.now().strftime('%Y-%m-%d')
OUTDIR = BASE / 'out' / TODAY
OUTDIR.mkdir(parents=True, exist_ok=True)

CHANNEL_ID = os.getenv('YOUTUBE_CHANNEL_ID')
MODE = os.getenv('RUN_MODE', 'incremental')  # backfill | incremental


def main():
    if not CHANNEL_ID:
        raise RuntimeError('YOUTUBE_CHANNEL_ID is not configured')

    video_infos = crawl_channel.fetch_video_ids(CHANNEL_ID, mode=MODE)
    raw_notes = fetch_texts.collect_and_save(video_infos, OUTDIR)
    claims = extract.to_claims(raw_notes, OUTDIR)
    outline = plan.make_outline(claims, OUTDIR)
    script_txt = write.compose_script(outline, OUTDIR)
    qc.ensure_pass(script_txt, raw_notes, OUTDIR)
    meta_info = meta.make(script_txt, outline, OUTDIR)
    assets = video.compose(script_txt, meta_info, OUTDIR)

    if os.getenv('ENABLE_UPLOAD', 'false').lower() == 'true':
        upload.to_youtube(assets, meta_info)

    print('[pipeline done]', OUTDIR)


if __name__ == '__main__':
    main()
