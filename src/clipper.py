"""Video clipping module using ffmpeg."""
import subprocess
from pathlib import Path
from typing import Optional, List, Dict
from config.config import settings
from src.analyzer import ViralMoment


class VideoClipper:
    """Clip videos using ffmpeg based on timestamps."""

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize the video clipper.

        Args:
            output_dir: Directory to save clipped videos. Defaults to settings.output_dir
        """
        self.output_dir = output_dir or settings.output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def clip_video(
        self,
        video_path: str,
        start_time: float,
        end_time: float,
        output_filename: str
    ) -> str:
        """
        Clip a video segment.

        Args:
            video_path: Path to source video file
            start_time: Start time in seconds
            end_time: End time in seconds
            output_filename: Name for output file (e.g., "clip_1.mp4")

        Returns:
            Path to clipped video file

        Raises:
            Exception: If clipping fails
        """
        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        # Create output path
        output_path = self.output_dir / output_filename
        duration = end_time - start_time

        print(f"Clipping: {start_time:.1f}s to {end_time:.1f}s ({duration:.1f}s)")

        try:
            # ffmpeg command for precise clipping
            # Using -ss before -i for faster seeking, and -ss after -i for accuracy
            cmd = [
                "ffmpeg",
                "-ss", str(start_time),
                "-i", str(video_path),
                "-t", str(duration),
                "-c:v", "libx264",  # Re-encode video for precision
                "-c:a", "aac",      # Re-encode audio
                "-preset", "fast",  # Encoding speed preset
                "-crf", "23",       # Quality (lower = better, 18-28 is good range)
                "-avoid_negative_ts", "make_zero",
                "-y",               # Overwrite output file
                str(output_path)
            ]

            # Run ffmpeg
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )

            if output_path.exists():
                file_size = output_path.stat().st_size / (1024 * 1024)  # MB
                print(f"  ✓ Clip created: {output_path.name} ({file_size:.2f} MB)")
                return str(output_path)
            else:
                raise Exception("Clip file was not created")

        except subprocess.CalledProcessError as e:
            raise Exception(f"ffmpeg error: {e.stderr}")
        except Exception as e:
            raise Exception(f"Failed to clip video: {str(e)}")

    def clip_multiple_moments(
        self,
        video_path: str,
        viral_moments: List[ViralMoment],
        video_id: str
    ) -> List[Dict[str, str]]:
        """
        Clip multiple viral moments from a video.

        Args:
            video_path: Path to source video file
            viral_moments: List of ViralMoment objects
            video_id: Video identifier for naming clips

        Returns:
            List of dictionaries containing clip information

        Raises:
            Exception: If clipping fails
        """
        print(f"\nClipping {len(viral_moments)} moments from video...")

        clips_info = []

        for i, moment in enumerate(viral_moments, 1):
            clip_filename = f"{video_id}_clip_{i}.mp4"

            try:
                clip_path = self.clip_video(
                    video_path=video_path,
                    start_time=moment.start_time,
                    end_time=moment.end_time,
                    output_filename=clip_filename
                )

                clips_info.append({
                    "clip_id": f"clip_{i}",
                    "clip_path": clip_path,
                    "clip_filename": clip_filename,
                    "start_time": moment.start_time,
                    "end_time": moment.end_time,
                    "duration": round(moment.end_time - moment.start_time, 2),
                    "transcript": moment.transcript,
                    "reason": moment.reason,
                    "confidence_score": moment.confidence_score,
                    "tags": moment.tags
                })

            except Exception as e:
                print(f"  ✗ Failed to create clip {i}: {str(e)}")
                continue

        print(f"\n✓ Successfully created {len(clips_info)}/{len(viral_moments)} clips")

        return clips_info

    def create_fast_clip(
        self,
        video_path: str,
        start_time: float,
        end_time: float,
        output_filename: str
    ) -> str:
        """
        Create a clip using stream copy (faster but less precise).
        Use this for quick previews.

        Args:
            video_path: Path to source video file
            start_time: Start time in seconds
            end_time: End time in seconds
            output_filename: Name for output file

        Returns:
            Path to clipped video file
        """
        video_path = Path(video_path)
        output_path = self.output_dir / output_filename
        duration = end_time - start_time

        cmd = [
            "ffmpeg",
            "-ss", str(start_time),
            "-i", str(video_path),
            "-t", str(duration),
            "-c", "copy",  # Stream copy (no re-encoding)
            "-avoid_negative_ts", "make_zero",
            "-y",
            str(output_path)
        ]

        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

        return str(output_path)


if __name__ == "__main__":
    # Test the clipper
    clipper = VideoClipper()
    print("Video Clipper initialized successfully")
