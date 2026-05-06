"""Main pipeline orchestrator for the clipped video service."""
import json
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime

from src.downloader import YouTubeDownloader
from src.audio_extractor import AudioExtractor
from src.transcriber import Transcriber
from src.analyzer import GeminiAnalyzer
from src.clipper import VideoClipper
from config.config import settings


class VideoClipPipeline:
    """Main pipeline to process YouTube videos and create viral clips."""

    def __init__(
        self,
        whisper_model: str = "base",
        gemini_api_key: Optional[str] = None
    ):
        """
        Initialize the pipeline with all necessary components.

        Args:
            whisper_model: Whisper model size (tiny, base, small, medium, large)
            gemini_api_key: Gemini API key (defaults to settings)
        """
        print("=" * 60)
        print("Initializing Video Clip Pipeline")
        print("=" * 60)

        self.downloader = YouTubeDownloader()
        self.audio_extractor = AudioExtractor()
        self.transcriber = Transcriber(model_size=whisper_model)
        self.analyzer = GeminiAnalyzer(api_key=gemini_api_key)
        self.clipper = VideoClipper()

        print("✓ All components initialized\n")

    def process_video(
        self,
        youtube_url: str,
        max_clips: int = None,
        language: str = "id"
    ) -> Dict:
        """
        Process a YouTube video and create viral clips.

        Args:
            youtube_url: YouTube video URL
            max_clips: Maximum number of clips to create
            language: Language code for transcription (id, en, or "auto")

        Returns:
            Dictionary containing processing results and clip information

        Raises:
            Exception: If any step in the pipeline fails
        """
        start_time = datetime.now()
        print(f"Processing video: {youtube_url}\n")

        try:
            # Step 1: Download video
            print("[1/5] Downloading video from YouTube...")
            video_info = self.downloader.download(youtube_url)
            video_path = video_info["video_path"]
            video_id = video_info["video_id"]
            print(f"Video: {video_info['title']}")
            print(f"Duration: {video_info['duration']}s\n")

            # Step 2: Extract audio
            print("[2/5] Extracting audio from video...")
            audio_path = self.audio_extractor.extract_audio(video_path)
            print()

            # Step 3: Transcribe audio
            print("[3/5] Transcribing audio with Whisper...")
            segments = self.transcriber.transcribe(audio_path, language=language)
            full_transcript = self.transcriber.get_full_text(segments)
            print(f"Total transcript length: {len(full_transcript)} characters\n")

            # Step 4: Analyze transcript with AI
            print("[4/5] Analyzing transcript with Gemini AI...")
            viral_moments = self.analyzer.analyze_transcript(
                segments=segments,
                max_clips=max_clips
            )
            print(f"Found {len(viral_moments)} viral-worthy moments\n")

            # Step 5: Clip videos
            print("[5/5] Creating video clips...")
            clips_info = self.clipper.clip_multiple_moments(
                video_path=video_path,
                viral_moments=viral_moments,
                video_id=video_id
            )

            # Prepare final result
            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()

            result = {
                "status": "success",
                "video_info": {
                    "video_id": video_id,
                    "title": video_info["title"],
                    "url": youtube_url,
                    "duration": video_info["duration"],
                    "video_path": video_path
                },
                "processing_info": {
                    "processing_time_seconds": round(processing_time, 2),
                    "total_clips_created": len(clips_info),
                    "transcript_segments": len(segments),
                    "timestamp": start_time.isoformat()
                },
                "clips": clips_info
            }

            # Save result to JSON
            output_json_path = settings.output_dir / f"{video_id}_result.json"
            with open(output_json_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)

            print(f"\n{'=' * 60}")
            print(f"✓ Pipeline complete!")
            print(f"Total processing time: {processing_time:.2f}s")
            print(f"Created {len(clips_info)} clips")
            print(f"Result saved to: {output_json_path}")
            print(f"{'=' * 60}\n")

            return result

        except Exception as e:
            error_result = {
                "status": "error",
                "error_message": str(e),
                "timestamp": datetime.now().isoformat()
            }
            print(f"\n✗ Pipeline failed: {str(e)}\n")
            return error_result

    def process_local_video(
        self,
        video_path: str,
        video_title: str = "Local Video",
        max_clips: int = None,
        language: str = "id"
    ) -> Dict:
        """
        Process a local video file (not from YouTube).

        Args:
            video_path: Path to local video file
            video_title: Title for the video
            max_clips: Maximum number of clips to create
            language: Language code for transcription

        Returns:
            Dictionary containing processing results and clip information
        """
        start_time = datetime.now()
        print(f"Processing local video: {video_path}\n")

        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        video_id = video_path.stem

        try:
            # Step 1: Extract audio
            print("[1/4] Extracting audio from video...")
            audio_path = self.audio_extractor.extract_audio(str(video_path))
            print()

            # Step 2: Transcribe audio
            print("[2/4] Transcribing audio with Whisper...")
            segments = self.transcriber.transcribe(audio_path, language=language)
            full_transcript = self.transcriber.get_full_text(segments)
            print(f"Total transcript length: {len(full_transcript)} characters\n")

            # Step 3: Analyze transcript with AI
            print("[3/4] Analyzing transcript with Gemini AI...")
            viral_moments = self.analyzer.analyze_transcript(
                segments=segments,
                max_clips=max_clips
            )
            print(f"Found {len(viral_moments)} viral-worthy moments\n")

            # Step 4: Clip videos
            print("[4/4] Creating video clips...")
            clips_info = self.clipper.clip_multiple_moments(
                video_path=str(video_path),
                viral_moments=viral_moments,
                video_id=video_id
            )

            # Prepare final result
            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()

            result = {
                "status": "success",
                "video_info": {
                    "video_id": video_id,
                    "title": video_title,
                    "video_path": str(video_path)
                },
                "processing_info": {
                    "processing_time_seconds": round(processing_time, 2),
                    "total_clips_created": len(clips_info),
                    "transcript_segments": len(segments),
                    "timestamp": start_time.isoformat()
                },
                "clips": clips_info
            }

            # Save result to JSON
            output_json_path = settings.output_dir / f"{video_id}_result.json"
            with open(output_json_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)

            print(f"\n{'=' * 60}")
            print(f"✓ Pipeline complete!")
            print(f"Total processing time: {processing_time:.2f}s")
            print(f"Created {len(clips_info)} clips")
            print(f"Result saved to: {output_json_path}")
            print(f"{'=' * 60}\n")

            return result

        except Exception as e:
            error_result = {
                "status": "error",
                "error_message": str(e),
                "timestamp": datetime.now().isoformat()
            }
            print(f"\n✗ Pipeline failed: {str(e)}\n")
            return error_result


if __name__ == "__main__":
    # Test the pipeline
    pipeline = VideoClipPipeline(whisper_model="base")
    print("Pipeline initialized successfully")
