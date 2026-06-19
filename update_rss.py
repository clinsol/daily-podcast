"""
update_rss.py
Prepends a new <item> to podcast-feed.xml for today's episode.
The MP3 is already committed to episodes/ and served by GitHub Pages.
Spotify polls this feed automatically once you register it.
"""

import os
import datetime
import xml.etree.ElementTree as ET

REPO       = os.environ.get("GITHUB_REPO", "your-username/your-repo")
ACTOR      = os.environ.get("GITHUB_ACTOR", "your-username")
DATE_STR   = os.environ.get("EPISODE_DATE", datetime.date.today().strftime("%Y-%m-%d"))
FEED_FILE  = "podcast-feed.xml"
BASE_URL   = f"https://{ACTOR}.github.io/{REPO.split('/')[-1]}"

# Try to read the YouTube URL written by the upload script
try:
    with open("youtube_url.txt") as f:
        youtube_url = f.read().strip()
except FileNotFoundError:
    youtube_url = ""

# Build RFC 2822 date for the <pubDate> tag
episode_dt   = datetime.datetime.strptime(DATE_STR, "%Y-%m-%d")
pub_date_str = episode_dt.strftime("%a, %d %b %Y 09:00:00 +0530")

# Human-readable for the title
friendly_date = episode_dt.strftime("%d %b %Y")

# Direct MP3 URL (served by GitHub Pages)
mp3_url  = f"{BASE_URL}/episodes/{DATE_STR}.mp3"
mp3_path = f"episodes/{DATE_STR}.mp3"
mp3_size = str(os.path.getsize(mp3_path)) if os.path.exists(mp3_path) else "0"

new_item_xml = f"""
  <item>
    <title>Daily AI + Finance + Geopolitics Podcast — {friendly_date}</title>
    <description>AI, global markets, geopolitics, and trending stories in conversational Hinglish. Two hosts. Fresh every morning.</description>
    <pubDate>{pub_date_str}</pubDate>
    <enclosure url="{mp3_url}" length="{mp3_size}" type="audio/mpeg"/>
    <guid isPermaLink="false">daily-podcast-{DATE_STR}</guid>
    <itunes:duration>00:10:00</itunes:duration>
    <itunes:explicit>false</itunes:explicit>
    {"<link>" + youtube_url + "</link>" if youtube_url else ""}
  </item>"""

# Read the existing feed and inject the new item right after <channel> opening tags
with open(FEED_FILE, "r", encoding="utf-8") as f:
    feed = f.read()

# Find the insertion point: after the last <item> header tag or after <channel> block
insert_marker = "<!-- EPISODES_START -->"
if insert_marker in feed:
    feed = feed.replace(insert_marker, insert_marker + new_item_xml, 1)
else:
    # Fallback: insert before </channel>
    feed = feed.replace("</channel>", new_item_xml + "\n</channel>", 1)

# Keep only the last 60 episodes (trim anything beyond that)
parts    = feed.split("<item>")
if len(parts) > 62:     # header + 60 items + closing
    parts = parts[:62]
    feed  = "<item>".join(parts) + "\n</channel>\n</rss>"

with open(FEED_FILE, "w", encoding="utf-8") as f:
    f.write(feed)

print(f"RSS feed updated with episode {DATE_STR}")
print(f"  MP3 URL : {mp3_url}")
if youtube_url:
    print(f"  YouTube : {youtube_url}")
