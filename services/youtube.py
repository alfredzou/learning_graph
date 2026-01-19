import re
import requests
from PySide6.QtGui import QPixmap

def extract_video_id(youtube_url):
    pattern = r'watch\?v=([A-Za-z0-9_-]*)'
    match = re.search(pattern, youtube_url)
    if match:
        return match.group(1)

    return None

def fetch_thumbnail(video_id, placeholder_pixmap):
    if video_id == None:
        return placeholder_pixmap
    
    thumbnail_url = f'https://img.youtube.com/vi/{video_id}/maxresdefault.jpg'
    try:
        with requests.get(thumbnail_url) as res:
            res.raise_for_status()
            pixmap = QPixmap()
            if not pixmap.loadFromData(res.content):
                return placeholder_pixmap
            return pixmap
    except:
        return placeholder_pixmap