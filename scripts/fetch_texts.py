import os
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict

from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi

from .utils import clean_text, dump_jsonl


def _yt():
    api_key = os.getenv('YOUTUBE_API_KEY')
    if not api_key:
        raise RuntimeError('YOUTUBE_API_KEY is not set')
    return build('youtube', 'v3', developerKey=api_key)


def _video_descriptions(video_ids: List[str]) -> Dict[str, Dict]:
    yt = _yt()
    desc_map: Dict[str, Dict] = {}
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        res = yt.videos().list(id=','.join(batch), part='snippet').execute()
        for it in res.get('items', []):
            vid = it['id']
            sn = it['snippet']
            desc_map[vid] = {
                'title': sn.get('title', ''),
                'channel': sn.get('channelTitle', ''),
                'description': sn.get('description', '') or ''
            }
    return desc_map


def _chapters_from_description(text: str):
    pat = re.compile(r"(?P<ts>\b\d{1,2}:\d{2}(?::\d{2})?)\b\s+(.+)")
    ch = []
    for line in text.splitlines():
        m = pat.search(line)
        if m:
            ch.append({'ts': m.group('ts'), 'text': clean_text(line[m.start():].strip())})
    return ch


def _get_transcript(video_id: str):
    try:
        return YouTubeTranscriptApi.get_transcript(video_id, languages=['ko', 'en'])
    except Exception:
        return None


def collect_and_save(video_infos: List[Dict], outdir: Path):
    video_ids = [v['id'] for v in video_infos]
    meta = _video_descriptions(video_ids)

    notes = []
    used_ranges = {}

    for v in video_infos:
        vid = v['id']
        tr = _get_transcript(vid)
        if tr:
            for seg in tr:
                text = clean_text(seg.get('text', ''))
                if not text:
                    continue
                notes.append({'video_id': vid, 'src': 'caption', 'ts': seg['start'], 'text': text})
            used_ranges[vid] = '00:00~END'
        desc = (meta.get(vid, {}) or {}).get('description', '')
        if desc:
            chs = _chapters_from_description(desc)
            for c in chs:
                notes.append({'video_id': vid, 'src': 'chapter', 'ts': c['ts'], 'text': c['text']})

    raw_path = outdir / 'raw_notes.jsonl'
    dump_jsonl(notes, raw_path)
    _save_sources(video_infos, meta, used_ranges, outdir)
    return notes


def _save_sources(video_infos, meta_map, used_ranges, outdir: Path):
    p = outdir / 'sources.txt'
    with open(p, 'w', encoding='utf-8') as f:
        f.write(f"[영상 출처 목록 - {datetime.now():%Y-%m-%d} 생성]\n\n")
        for i, v in enumerate(video_infos, 1):
            vid = v['id']
            title = (meta_map.get(vid, {}) or {}).get('title', v.get('title', ''))
            chname = (meta_map.get(vid, {}) or {}).get('channel', v.get('channel', ''))
            f.write(f"{i}. 제목: {title}\n")
            f.write(f"   채널: {chname}\n")
            f.write(f"   링크: https://www.youtube.com/watch?v={vid}\n")
            if used_ranges.get(vid):
                f.write(f"   사용 구간: {used_ranges[vid]}\n")
            f.write("\n")
