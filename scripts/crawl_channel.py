import os
from typing import List, Dict

from googleapiclient.discovery import build


def _yt():
    api_key = os.getenv('YOUTUBE_API_KEY')
    if not api_key:
        raise RuntimeError('YOUTUBE_API_KEY is not set')
    return build('youtube', 'v3', developerKey=api_key)


def _uploads_playlist_id(channel_id: str):
    yt = _yt()
    res = yt.channels().list(id=channel_id, part='contentDetails').execute()
    items = res.get('items', [])
    if not items:
        raise RuntimeError('Channel not found')
    return items[0]['contentDetails']['relatedPlaylists']['uploads']


def fetch_video_ids(channel_id: str, mode: str = 'incremental', max_pages: int = 20) -> List[Dict]:
    uploads = _uploads_playlist_id(channel_id)
    yt = _yt()
    vids = []
    pt = None
    pages = 0
    while True:
        req = yt.playlistItems().list(part='snippet', playlistId=uploads, maxResults=50, pageToken=pt)
        res = req.execute()
        for it in res.get('items', []):
            s = it['snippet']
            vids.append({
                'id': s['resourceId']['videoId'],
                'title': s.get('title', ''),
                'channel': s.get('channelTitle', ''),
                'publishedAt': s.get('publishedAt', '')
            })
        pt = res.get('nextPageToken')
        pages += 1
        if not pt or pages >= max_pages or mode == 'incremental':
            break
    return vids
