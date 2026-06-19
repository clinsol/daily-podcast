"""
upload_youtube.py
Uploads podcast-video.mp4 to YouTube using OAuth2 credentials stored
as GitHub secrets. Run by GitHub Actions after the video is created.
"""

import os
import datetime
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

def get_youtube_client():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/youtube.upload"]
    )
    # Refresh the token so it's valid before the upload
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)

def upload_video():
    youtube     = get_youtube_client()
    date_str    = os.environ.get("EPISODE_DATE", datetime.date.today().strftime("%d %b %Y"))
    script_prev = os.environ.get("EPISODE_SCRIPT", "")[:800]

    description = (
        f"Daily AI, Finance & Geopolitics Podcast — {date_str}\n\n"
        "A conversational Hinglish podcast covering what actually matters today: "
        "AI developments, global markets, geopolitics, and trending stories.\n\n"
        "Generated fresh every morning. Two hosts. Genuine conversation. No scripts read.\n\n"
        "─────────────────────────────\n"
        "SCRIPT PREVIEW:\n\n"
        f"{script_prev}...\n\n"
        "─────────────────────────────\n"
        "#AI #Finance #Geopolitics #Hinglish #DailyPodcast #IndianPodcast"
    )

    body = {
        "snippet": {
            "title": f"Daily AI + Finance + Geopolitics Podcast — {date_str}",
            "description": description,
            "tags": [
                "AI", "Finance", "Geopolitics", "Hinglish", "Daily Podcast",
                "Indian Podcast", "Artificial Intelligence", "Stock Market",
                "World News", "Trending"
            ],
            "categoryId": "22",        # People & Blogs
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(
        "podcast-video.mp4",
        mimetype="video/mp4",
        resumable=True,
        chunksize=1024 * 1024 * 8   # 8 MB chunks
    )

    print(f"Uploading video: {body['snippet']['title']}")
    request  = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  Upload {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"Done! https://youtube.com/watch?v={video_id}")

    # Write the URL to a file so the RSS script can pick it up
    with open("youtube_url.txt", "w") as f:
        f.write(f"https://youtube.com/watch?v={video_id}")

if __name__ == "__main__":
    upload_video()
