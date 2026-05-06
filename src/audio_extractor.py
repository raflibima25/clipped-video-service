"""Audio extraction module using ffmpeg."""
import subprocess
from pathlib import Path
from typing import Optional
from config.config import settings


class AudioExtractor:
    """Extract audio from video files using ffmpeg."""

    def __init__(self, temp_dir: Optional[Path] = None):
        """
        Initialize the audio extractor.

        Args:
            temp_dir: Directory to save extracted audio. Defaults to settings.temp_dir
        """
        self.temp_dir = temp_dir or settings.temp_dir
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def extract_audio(self, video_path: str, output_format: str = "mp3") -> str:
        """
        Extract audio from video file.

        Args:
            video_path: Path to video file
            output_format: Audio format (mp3, wav, etc.)

        Returns:
            Path to extracted audio file

        Raises:
            Exception: If extraction fails
        """
        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        # Create output path
        audio_filename = f"{video_path.stem}.{output_format}"
        audio_path = self.temp_dir / audio_filename

        print(f"Extracting audio from: {video_path}")

        try:
            # ffmpeg command to extract audio
            cmd = [
                "ffmpeg",
                "-i", str(video_path),
                "-vn",  # Disable video
                "-acodec", "libmp3lame" if output_format == "mp3" else "pcm_s16le",
                "-ar", "16000",  # Sample rate 16kHz (good for speech recognition)
                "-ac", "1",  # Mono channel
                "-b:a", "64k" if output_format == "mp3" else None,  # Bitrate for mp3
                "-y",  # Overwrite output file
                str(audio_path)
            ]

            # Remove None values from command
            cmd = [c for c in cmd if c is not None]

            # Run ffmpeg
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )

            if audio_path.exists():
                print(f"✓ Audio extracted: {audio_path}")
                return str(audio_path)
            else:
                raise Exception("Audio file was not created")

        except subprocess.CalledProcessError as e:
            raise Exception(f"ffmpeg error: {e.stderr}")
        except Exception as e:
            raise Exception(f"Failed to extract audio: {str(e)}")

    def get_audio_duration(self, audio_path: str) -> float:
        """
        Get duration of audio file in seconds.

        Args:
            audio_path: Path to audio file

        Returns:
            Duration in seconds
        """
        try:
            cmd = [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                audio_path
            ]

            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )

            return float(result.stdout.strip())

        except Exception as e:
            print(f"Warning: Could not get audio duration: {e}")
            return 0.0


if __name__ == "__main__":
    # Test the extractor
    extractor = AudioExtractor()
    # extractor.extract_audio("path/to/video.mp4")
