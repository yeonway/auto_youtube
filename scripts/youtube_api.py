"""
YouTube API 인증 + 업로드 (OAuth, Resumable Upload)
- 최초 실행 시 브라우저 인증 후 token.json 생성
- 이후 token.json으로 자동 갱신
"""
import time
from pathlib import Path
from typing import List, Optional

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

BASE = Path(__file__).resolve().parent
CREDS_PATH = BASE / 'client_secret.json'
TOKEN_PATH = BASE / 'token.json'

DEFAULT_SCOPES = [
    'https://www.googleapis.com/auth/youtube.readonly',
]


def build_service(scopes: Optional[List[str]] = None):
    scopes = scopes or DEFAULT_SCOPES
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), scopes)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_PATH), scopes)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json(), encoding='utf-8')
    return build('youtube', 'v3', credentials=creds)


def upload_video_resumable(
    service,
    video_path: str,
    title: str,
    description: str,
    tags: Optional[List[str]] = None,
    category_id: str = '27',
    privacy_status: str = 'private',
    thumbnail_path: Optional[str] = None,
    captions_path: Optional[str] = None,
):
    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': tags or [],
            'categoryId': category_id,
        },
        'status': {
            'privacyStatus': privacy_status,
        }
    }

    media = MediaFileUpload(video_path, chunksize=8 * 1024 * 1024, resumable=True)
    request = service.videos().insert(part='snippet,status', body=body, media_body=media)

    response = None
    while response is None:
        try:
            status, response = request.next_chunk()
            if status and status.progress():
                print(f"[업로드 진행률] {int(status.progress() * 100)}%")
        except HttpError as e:
            if e.resp.status in [500, 502, 503, 504]:
                print('서버 오류, 재시도...')
                time.sleep(5)
                continue
            raise
    video_id = response['id']
    print('[업로드 완료] video_id =', video_id)

    if thumbnail_path and Path(thumbnail_path).exists():
        service.thumbnails().set(videoId=video_id, media_body=thumbnail_path).execute()
        print('[썸네일 등록 완료]')

    if captions_path and Path(captions_path).exists():
        service.captions().insert(
            part='snippet',
            body={'snippet': {'videoId': video_id, 'language': 'ko', 'name': 'Korean', 'isDraft': False}},
            media_body=captions_path,
        ).execute()
        print('[자막 업로드 완료]')

    return video_id
