from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from io import BytesIO
import base64
from app.core.config import settings


class YouTubeService:
    def __init__(self):
        self.client_config = {
            "web": {
                "client_id": settings.YOUTUBE_CLIENT_ID,
                "client_secret": settings.YOUTUBE_CLIENT_SECRET,
                "redirect_uris": [settings.YOUTUBE_REDIRECT_URI],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token"
            }
        }
        self.scopes = [
            "https://www.googleapis.com/auth/youtube.force-ssl",
            "https://www.googleapis.com/auth/youtube.readonly",
            "https://www.googleapis.com/auth/yt-analytics.readonly"
        ]

    def get_auth_url(self) -> str:
        """Get YouTube OAuth authorization URL"""
        flow = Flow.from_client_config(
            self.client_config,
            scopes=self.scopes,
            redirect_uri=settings.YOUTUBE_REDIRECT_URI
        )

        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )

        return auth_url

    async def exchange_code(self, code: str) -> Dict[str, Any]:
        """Exchange authorization code for tokens"""
        flow = Flow.from_client_config(
            self.client_config,
            scopes=self.scopes,
            redirect_uri=settings.YOUTUBE_REDIRECT_URI
        )

        flow.fetch_token(code=code)
        credentials = flow.credentials

        # Get channel info
        youtube = build('youtube', 'v3', credentials=credentials)
        channels_response = youtube.channels().list(
            part='snippet,statistics',
            mine=True
        ).execute()

        channel_info = {}
        if channels_response.get('items'):
            channel = channels_response['items'][0]
            channel_info = {
                'channel_id': channel['id'],
                'channel_name': channel['snippet']['title'],
                'subscriber_count': channel['statistics'].get('subscriberCount', 0)
            }

        return {
            'access_token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_expiry': credentials.expiry.isoformat() if credentials.expiry else None,
            'channel_info': channel_info
        }

    def _get_credentials(
        self,
        access_token: str,
        refresh_token: str,
        token_expiry: Optional[datetime] = None
    ) -> Credentials:
        """Create credentials object from stored tokens"""
        return Credentials(
            token=access_token,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.YOUTUBE_CLIENT_ID,
            client_secret=settings.YOUTUBE_CLIENT_SECRET,
            expiry=token_expiry
        )

    async def get_video_details(
        self,
        video_id: str,
        access_token: str,
        refresh_token: str
    ) -> Dict[str, Any]:
        """Get video details from YouTube"""
        credentials = self._get_credentials(access_token, refresh_token)
        youtube = build('youtube', 'v3', credentials=credentials)

        response = youtube.videos().list(
            part='snippet,statistics,contentDetails',
            id=video_id
        ).execute()

        if not response.get('items'):
            return {}

        video = response['items'][0]
        return {
            'video_id': video['id'],
            'title': video['snippet']['title'],
            'description': video['snippet']['description'],
            'thumbnail_url': video['snippet']['thumbnails'].get('maxres', {}).get('url')
                            or video['snippet']['thumbnails'].get('high', {}).get('url'),
            'view_count': int(video['statistics'].get('viewCount', 0)),
            'like_count': int(video['statistics'].get('likeCount', 0)),
            'comment_count': int(video['statistics'].get('commentCount', 0)),
            'published_at': video['snippet']['publishedAt']
        }

    async def update_thumbnail(
        self,
        video_id: str,
        image_data: str,
        access_token: str,
        refresh_token: str
    ) -> bool:
        """Update video thumbnail on YouTube"""
        credentials = self._get_credentials(access_token, refresh_token)
        youtube = build('youtube', 'v3', credentials=credentials)

        # Decode base64 image
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        image_bytes = base64.b64decode(image_data)

        # Upload thumbnail
        media = MediaIoBaseUpload(
            BytesIO(image_bytes),
            mimetype='image/png',
            resumable=True
        )

        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=media
            ).execute()
            return True
        except Exception as e:
            print(f"Thumbnail update error: {e}")
            return False

    async def get_video_analytics(
        self,
        video_id: str,
        access_token: str,
        refresh_token: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get video analytics from YouTube Analytics API"""
        credentials = self._get_credentials(access_token, refresh_token)
        youtube_analytics = build('youtubeAnalytics', 'v2', credentials=credentials)

        if not start_date:
            start_date = datetime.now() - timedelta(days=7)
        if not end_date:
            end_date = datetime.now()

        try:
            response = youtube_analytics.reports().query(
                ids='channel==MINE',
                startDate=start_date.strftime('%Y-%m-%d'),
                endDate=end_date.strftime('%Y-%m-%d'),
                metrics='views,estimatedMinutesWatched,averageViewDuration,subscribersGained',
                dimensions='day',
                filters=f'video=={video_id}',
                sort='day'
            ).execute()

            return {
                'rows': response.get('rows', []),
                'column_headers': [h['name'] for h in response.get('columnHeaders', [])]
            }
        except Exception as e:
            print(f"Analytics error: {e}")
            return {'rows': [], 'column_headers': []}

    async def get_impressions_and_ctr(
        self,
        video_id: str,
        access_token: str,
        refresh_token: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get impressions and CTR for a video"""
        credentials = self._get_credentials(access_token, refresh_token)
        youtube_analytics = build('youtubeAnalytics', 'v2', credentials=credentials)

        if not start_date:
            start_date = datetime.now() - timedelta(days=7)
        if not end_date:
            end_date = datetime.now()

        try:
            response = youtube_analytics.reports().query(
                ids='channel==MINE',
                startDate=start_date.strftime('%Y-%m-%d'),
                endDate=end_date.strftime('%Y-%m-%d'),
                metrics='annotationImpressions,annotationClickableImpressions,annotationClicks,annotationClickThroughRate',
                filters=f'video=={video_id}'
            ).execute()

            if response.get('rows'):
                row = response['rows'][0]
                return {
                    'impressions': row[0],
                    'clickable_impressions': row[1],
                    'clicks': row[2],
                    'ctr': row[3]
                }

            return {'impressions': 0, 'clickable_impressions': 0, 'clicks': 0, 'ctr': 0}
        except Exception as e:
            print(f"CTR analytics error: {e}")
            return {'impressions': 0, 'clickable_impressions': 0, 'clicks': 0, 'ctr': 0}

    async def list_videos(
        self,
        access_token: str,
        refresh_token: str,
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """List user's videos"""
        credentials = self._get_credentials(access_token, refresh_token)
        youtube = build('youtube', 'v3', credentials=credentials)

        # Get channel's uploads playlist
        channels_response = youtube.channels().list(
            part='contentDetails',
            mine=True
        ).execute()

        if not channels_response.get('items'):
            return []

        uploads_playlist_id = channels_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']

        # Get videos from uploads playlist
        videos = []
        next_page_token = None

        while len(videos) < max_results:
            playlist_response = youtube.playlistItems().list(
                part='snippet',
                playlistId=uploads_playlist_id,
                maxResults=min(50, max_results - len(videos)),
                pageToken=next_page_token
            ).execute()

            for item in playlist_response.get('items', []):
                videos.append({
                    'video_id': item['snippet']['resourceId']['videoId'],
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'][:200],
                    'thumbnail_url': item['snippet']['thumbnails'].get('high', {}).get('url'),
                    'published_at': item['snippet']['publishedAt']
                })

            next_page_token = playlist_response.get('nextPageToken')
            if not next_page_token:
                break

        return videos


youtube_service = YouTubeService()
