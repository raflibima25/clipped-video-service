"""Transcription module using OpenAI Whisper."""
import whisper
from typing import List, Dict, Optional
from dataclasses import dataclass
import json


@dataclass
class TranscriptSegment:
    """Represents a segment of transcribed text with timing."""
    start: float  # Start time in seconds
    end: float    # End time in seconds
    text: str     # Transcribed text


class Transcriber:
    """Transcribe audio files using Whisper."""

    def __init__(self, model_size: str = "base"):
        """
        Initialize the transcriber.

        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
                       - tiny: fastest, least accurate
                       - base: good balance for testing
                       - small: better accuracy
                       - medium/large: best accuracy but slower
        """
        print(f"Loading Whisper model: {model_size}")
        self.model = whisper.load_model(model_size)
        print("✓ Whisper model loaded")

    def transcribe(self, audio_path: str, language: str = "id") -> List[TranscriptSegment]:
        """
        Transcribe audio file with timestamps.

        Args:
            audio_path: Path to audio file
            language: Language code (id for Indonesian, en for English, auto-detect if None)

        Returns:
            List of TranscriptSegment objects with timing and text

        Raises:
            Exception: If transcription fails
        """
        print(f"Transcribing audio: {audio_path}")

        try:
            # Transcribe with word-level timestamps
            result = self.model.transcribe(
                audio_path,
                language=language if language != "auto" else None,
                task="transcribe",
                verbose=False,
                word_timestamps=True
            )

            segments = []
            for segment in result["segments"]:
                segments.append(TranscriptSegment(
                    start=segment["start"],
                    end=segment["end"],
                    text=segment["text"].strip()
                ))

            print(f"✓ Transcription complete: {len(segments)} segments")
            return segments

        except Exception as e:
            raise Exception(f"Failed to transcribe audio: {str(e)}")

    def get_full_text(self, segments: List[TranscriptSegment]) -> str:
        """
        Get full text from transcript segments.

        Args:
            segments: List of TranscriptSegment objects

        Returns:
            Full transcript text
        """
        return " ".join(segment.text for segment in segments)

    def format_timestamp(self, seconds: float) -> str:
        """
        Format seconds to MM:SS or HH:MM:SS.

        Args:
            seconds: Time in seconds

        Returns:
            Formatted timestamp string
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"

    def segments_to_dict(self, segments: List[TranscriptSegment]) -> List[Dict]:
        """
        Convert segments to dictionary format for JSON serialization.

        Args:
            segments: List of TranscriptSegment objects

        Returns:
            List of dictionaries
        """
        return [
            {
                "start": seg.start,
                "end": seg.end,
                "text": seg.text,
                "start_formatted": self.format_timestamp(seg.start),
                "end_formatted": self.format_timestamp(seg.end)
            }
            for seg in segments
        ]

    def save_transcript(self, segments: List[TranscriptSegment], output_path: str):
        """
        Save transcript to JSON file.

        Args:
            segments: List of TranscriptSegment objects
            output_path: Path to save JSON file
        """
        data = {
            "segments": self.segments_to_dict(segments),
            "full_text": self.get_full_text(segments)
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"✓ Transcript saved: {output_path}")


if __name__ == "__main__":
    # Test the transcriber
    transcriber = Transcriber(model_size="base")
    # segments = transcriber.transcribe("path/to/audio.mp3")
    # print(f"Total segments: {len(segments)}")
