"""YouTube video downloader module using yt-dlp."""
import os
from pathlib import Path
from typing import Dict, Optional
import yt_dlp
from config.config import settings


class YouTubeDownloader:
    """Download YouTube videos using yt-dlp."""

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize the downloader.

        Args:
            output_dir: Directory to save downloaded videos. Defaults to settings.downloads_dir
        """
        self.output_dir = output_dir or settings.downloads_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def download(self, url: str) -> Dict[str, str]:
        """
        Download a YouTube video.

        Args:
            url: YouTube video URL

        Returns:
            Dictionary containing video information:
            - video_path: Path to downloaded video file
            - title: Video title
            - duration: Video duration in seconds
            - video_id: YouTube video ID

        Raises:
            Exception: If download fails
        """
        output_template = str(self.output_dir / "%(id)s.%(ext)s")

        ydl_opts = {
            "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "outtmpl": output_template,
            "quiet": False,
            "no_warnings": False,
            "progress_hooks": [self._progress_hook],
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                print(f"Downloading video from: {url}")
                info = ydl.extract_info(url, download=True)

                video_id = info.get("id")
                video_ext = info.get("ext", "mp4")
                video_path = self.output_dir / f"{video_id}.{video_ext}"

                result = {
                    "video_path": str(video_path),
                    "title": info.get("title", "Unknown"),
                    "duration": info.get("duration", 0),
                    "video_id": video_id,
                    "description": info.get("description", ""),
                }

                print(f"✓ Download complete: {video_path}")
                return result

        except Exception as e:
            raise Exception(f"Failed to download video: {str(e)}")

    def _progress_hook(self, d: Dict):
        """Progress hook for download status."""
        if d["status"] == "downloading":
            percent = d.get("_percent_str", "N/A")
            speed = d.get("_speed_str", "N/A")
            eta = d.get("_eta_str", "N/A")
            print(f"Progress: {percent} | Speed: {speed} | ETA: {eta}", end="\r")
        elif d["status"] == "finished":
            print("\nDownload finished, processing...")


if __name__ == "__main__":
    # Test the downloader
    downloader = YouTubeDownloader()
    result = downloader.download("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    print(f"\nResult: {result}")
