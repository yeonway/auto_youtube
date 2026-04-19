from .youtube_api import build_service, upload_video_resumable


def to_youtube(assets, meta):
    service = build_service(scopes=['https://www.googleapis.com/auth/youtube.upload'])
    upload_video_resumable(
        service=service,
        video_path=str(assets['video']),
        title=meta['title'],
        description=meta['description'],
        tags=meta['tags'],
        category_id='27',
        privacy_status='private',
        thumbnail_path=str(assets['thumbnail']) if assets.get('thumbnail') else None,
        captions_path=str(assets['captions']) if assets.get('captions') else None,
    )
    print('[업로드 프로세스 완료]')


def to_youtube_mock(assets, meta):
    print('[샌드박스 업로드] 제목:', meta['title'])
    print('[샌드박스 업로드] 파일:', assets['video'])
