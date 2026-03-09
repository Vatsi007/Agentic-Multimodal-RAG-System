from typing import List
from urllib.parse import urlparse, parse_qs  
import yt_dlp
from langchain_core.documents import Document
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled

api = YouTubeTranscriptApi()
# -----------------------------
# Helpers
# -----------------------------

def extract_video_id(url: str) -> str:
    parsed = urlparse(url)

    if "youtube.com" in parsed.netloc:
        video_id = parse_qs(parsed.query).get("v", [None])[0]
        if not video_id:
            raise ValueError("Invalid YouTube URL")
        return video_id

    if "youtu.be" in parsed.netloc:
        return parsed.path.lstrip("/")

    raise ValueError("Invalid YouTube URL")


from typing import Optional

def seconds_to_timestamp(seconds: Optional[float]) -> str:
    if seconds is None:
        return "00:00"

    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"


def get_video_metadata(url: str):
    ydl_opts = {"quiet": True, "no_warnings": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:  # type: ignore
        info = ydl.extract_info(url, download=False)
        return {
            "author": info.get("uploader", "Unknown"),
            "publish_date": info.get("upload_date", "Unknown"),
            "title": info.get("title", "Unknown"),
            "view_count": info.get("view_count"),
        }
    
def is_spoken_text(text: str) -> bool:
    blacklist = [
        "subscribe",
        "special thanks",
        "music provided",
        "merch",
        "store",
        "instagram",
        "twitter",
        "facebook",
        "http",
        "www",
        ".com",
        "email",
        "hiring",
        "starbucks",
        "jack link",
        "viewstats",
    ]

    lower = text.lower()

    # Drop very short filler lines
    if len(text.strip()) < 8:
        return False

    # Drop promo / sponsor / link-heavy lines
    if any(bad in lower for bad in blacklist):
        return False

    # Drop ASCII junk
    if any(ch in text for ch in ["╔", "═", "╝"]):
        return False

    return True


# -----------------------------
# Transcript Loader
# -----------------------------

def load_youtube(url: str) -> List[Document]:
    video_id = extract_video_id(url)

    try:
        meta = get_video_metadata(url)
    except Exception:
        meta = {"author": "Unknown", "publish_date": "Unknown", "title": "Unknown", "view_count": None}

    try:
        transcript = api.fetch(video_id)
    except (NoTranscriptFound, TranscriptsDisabled):
        transcript_list = api.list(video_id)
        transcript = transcript_list.find_generated_transcript(["en"]).fetch()

    docs: List[Document] = []

    for item in transcript:
        start = float(item.start)
        end = start + float(item.duration)
        text = item.text.strip()

        if not is_spoken_text(text):
            continue

        docs.append(
            Document(
                page_content=text,
                metadata={
                    "source": url,
                    "video_id": video_id,
                    "author": meta["author"],
                    "publish_date": meta["publish_date"],
                    "title": meta["title"],
                    "start": start,
                    "end": end,
                    "timestamp": f"{seconds_to_timestamp(start)} - {seconds_to_timestamp(end)}",
                    "type": "youtube_transcript",
                },
            )
        )

    return docs


# -----------------------------
# Timestamp Window Chunking
# -----------------------------

def merge_timestamp_chunks(
    docs: List[Document],
    window_seconds: int = 45
) -> List[Document]:

    if not docs:
        return []

    docs = sorted(docs, key=lambda d: d.metadata["start"])

    merged_docs: List[Document] = []
    buffer_text: List[str] = []

    window_start = None
    window_end = None
    base_meta: dict = {}

    for doc in docs:
        start = doc.metadata["start"]
        end = doc.metadata["end"]

        if window_start is None:
            window_start = start
            window_end = end
            base_meta = dict(doc.metadata)   # ✅ FORCE dict
            buffer_text = [doc.page_content]
            continue

        if end - window_start <= window_seconds:
            buffer_text.append(doc.page_content)
            window_end = end
        else:
            merged_docs.append(
                Document(
                    page_content=" ".join(buffer_text),
                    metadata={
                        **base_meta,   # ✅ SAFE NOW
                        "start": window_start,
                        "end": window_end,
                        "timestamp": f"{seconds_to_timestamp(window_start)} - {seconds_to_timestamp(window_end)}",
                    },
                )
            )

            buffer_text = [doc.page_content]
            window_start = start
            window_end = end
            base_meta = dict(doc.metadata)   # ✅ FORCE dict again

    if buffer_text:
        merged_docs.append(
            Document(
                page_content=" ".join(buffer_text),
                metadata={
                    **base_meta,
                    "start": window_start,
                    "end": window_end,
                    "timestamp": f"{seconds_to_timestamp(window_start)} - {seconds_to_timestamp(window_end)}",
                },
            )
        )

    return merged_docs
