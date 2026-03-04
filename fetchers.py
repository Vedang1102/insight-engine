"""
fetchers.py — Handles transcript/caption extraction from YouTube and Instagram.
"""

import os
import re
import json


# ─────────────────────────────────────────────
# YOUTUBE
# ─────────────────────────────────────────────

def extract_youtube_id(url: str) -> str:
    """Extract video ID from any YouTube URL format."""
    patterns = [
        r"(?:v=|/shorts/|youtu\.be/|/embed/|/v/)([A-Za-z0-9_-]{11})",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    raise ValueError(f"Could not extract YouTube video ID from: {url}")


def fetch_youtube_transcript(url: str) -> tuple[str, str]:
    """
    Fetch transcript from a YouTube video.
    Returns (transcript_text, video_title).
    Falls back gracefully if no transcript available.
    """
    try:
        from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled
    except ImportError:
        raise ImportError("youtube_transcript_api not installed. Run: pip install youtube-transcript-api")

    video_id = extract_youtube_id(url)

    # Try to get video title via oembed (no API key needed)
    title = _get_youtube_title(url) or f"YouTube Video ({video_id})"

    try:
        # Try English first, then auto-generated, then any available
        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            # Prefer manual English, then auto English, then anything
            transcript = None
            try:
                transcript = transcript_list.find_manually_created_transcript(['en', 'en-US', 'en-GB'])
            except Exception:
                pass
            if not transcript:
                try:
                    transcript = transcript_list.find_generated_transcript(['en', 'en-US'])
                except Exception:
                    pass
            if not transcript:
                # Just grab the first available
                transcript = next(iter(transcript_list))

            data = transcript.fetch()
            text = " ".join([entry.get("text", "") for entry in data])
            text = re.sub(r'\s+', ' ', text).strip()
            return text, title

        except NoTranscriptFound:
            return "", title
        except TranscriptsDisabled:
            return "", title

    except Exception as e:
        raise RuntimeError(f"Failed to fetch YouTube transcript: {e}")


def _get_youtube_title(url: str) -> str:
    """Get YouTube video title via oEmbed endpoint (no API key)."""
    try:
        import urllib.request
        video_id = extract_youtube_id(url)
        oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
        with urllib.request.urlopen(oembed_url, timeout=5) as resp:
            data = json.loads(resp.read())
            return data.get("title", "")
    except Exception:
        return ""


# ─────────────────────────────────────────────
# INSTAGRAM
# ─────────────────────────────────────────────

def fetch_instagram_caption(url: str) -> tuple[str, str]:
    """
    Fetch caption from an Instagram reel/post using instaloader.
    Requires a saved session (run: python instagram_login.py first).
    Returns (caption_text, post_title).
    """
    try:
        import instaloader
    except ImportError:
        raise ImportError("instaloader not installed. Run: pip install instaloader")

    # Extract shortcode from URL
    shortcode = _extract_instagram_shortcode(url)
    if not shortcode:
        raise ValueError(f"Could not extract Instagram shortcode from: {url}")

    session_file = os.path.join(os.path.dirname(__file__), ".instagram_session")
    username = os.getenv("INSTAGRAM_USERNAME", "")

    L = instaloader.Instaloader()

    # Try loading saved session
    session_loaded = False
    if username and os.path.exists(session_file):
        try:
            L.load_session_from_file(username, session_file)
            session_loaded = True
        except Exception:
            pass

    if not session_loaded:
        raise RuntimeError(
            "Instagram session not found. Please run 'python instagram_login.py' first to log in once."
        )

    try:
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        caption = post.caption or ""
        title = f"Instagram Reel by @{post.owner_username}"
        return caption.strip(), title
    except Exception as e:
        raise RuntimeError(f"Failed to fetch Instagram post: {e}")


def _extract_instagram_shortcode(url: str) -> str:
    """Extract shortcode from Instagram URL."""
    # Handles: /p/CODE/, /reel/CODE/, /tv/CODE/
    m = re.search(r"/(?:p|reel|tv)/([A-Za-z0-9_-]+)/?", url)
    if m:
        return m.group(1)
    return ""


# ─────────────────────────────────────────────
# PLATFORM DETECTION
# ─────────────────────────────────────────────

def detect_platform(url: str) -> str:
    """Auto-detect platform from URL."""
    url_lower = url.lower()
    if any(x in url_lower for x in ["youtube.com", "youtu.be", "youtube shorts"]):
        return "youtube"
    elif "instagram.com" in url_lower:
        return "instagram"
    return "other"
