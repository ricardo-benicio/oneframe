"""Upload pela YouTube Data API v3. Sobe como PRIVADO por padrão: você revisa e publica."""
from __future__ import annotations

import json
from pathlib import Path

from .config import ROOT

# upload do vídeo + envio de legendas (captions.insert exige force-ssl)
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]
CLIENT_SECRET = ROOT / "client_secret.json"
TOKEN_FILE = ROOT / ".youtube_token.json"


def _credentials():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if not CLIENT_SECRET.exists():
            raise RuntimeError("Coloque o client_secret.json (OAuth 'Desktop app') na raiz do projeto.")
        flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
        creds = flow.run_local_server(port=0)
    TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return creds


def upload(job: Path, privacy: str = "private", category: str = "28") -> str:
    """category 28 = Science & Technology; 27 = Education."""
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    meta = json.loads((job / "metadata.json").read_text(encoding="utf-8"))
    video = job / "final.mp4"
    youtube = build("youtube", "v3", credentials=_credentials())

    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["description"][:5000],
            "tags": meta.get("tags", []),
            "categoryId": category,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            # Declaração de conteúdo sintético realista (exigida pelo YouTube quando aplicável).
            "containsSyntheticMedia": bool(meta.get("contains_ai_video")),
        },
    }
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(str(video), chunksize=8 << 20, resumable=True, mimetype="video/mp4"),
    )
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"[upload] {int(status.progress() * 100)}%")
    video_id = response["id"]

    srt = job / "captions.srt"
    if srt.exists():
        lang = meta.get("language", "en")
        youtube.captions().insert(
            part="snippet",
            body={"snippet": {"videoId": video_id, "language": lang, "name": "", "isDraft": False}},
            media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream"),
        ).execute()
    print(f"✅ https://youtu.be/{video_id} ({privacy})")
    return video_id
