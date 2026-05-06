"""AI analysis module using Gemini API to find viral moments."""
import json
from typing import List, Dict
from dataclasses import dataclass
import google.generativeai as genai
from config.config import settings
from src.transcriber import TranscriptSegment


@dataclass
class ViralMoment:
    """Represents a potential viral clip moment."""
    start_time: float
    end_time: float
    transcript: str
    reason: str
    confidence_score: float
    tags: List[str]


class GeminiAnalyzer:
    """Analyze transcripts using Gemini AI to find viral-worthy moments."""

    def __init__(self, api_key: str = None, model_name: str = None):
        """
        Initialize the Gemini analyzer.

        Args:
            api_key: Gemini API key (defaults to settings.gemini_api_key)
            model_name: Model name (defaults to settings.gemini_model)
        """
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model_name or settings.gemini_model

        # Configure Gemini
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)

        print(f"✓ Gemini AI initialized with model: {self.model_name}")

    def analyze_transcript(
        self,
        segments: List[TranscriptSegment],
        max_clips: int = None,
        min_duration: int = None,
        max_duration: int = None
    ) -> List[ViralMoment]:
        """
        Analyze transcript to find viral-worthy moments.

        Args:
            segments: List of transcript segments with timestamps
            max_clips: Maximum number of clips to extract (defaults to settings.max_clips)
            min_duration: Minimum clip duration in seconds (defaults to settings.min_clip_duration)
            max_duration: Maximum clip duration in seconds (defaults to settings.max_clip_duration)

        Returns:
            List of ViralMoment objects sorted by confidence score

        Raises:
            Exception: If analysis fails
        """
        max_clips = max_clips or settings.max_clips
        min_duration = min_duration or settings.min_clip_duration
        max_duration = max_duration or settings.max_clip_duration

        print(f"Analyzing transcript with Gemini AI...")
        print(f"Parameters: max_clips={max_clips}, duration={min_duration}-{max_duration}s")

        # Prepare transcript with timestamps
        transcript_with_time = self._format_transcript_for_analysis(segments)

        # Create prompt for Gemini
        prompt = self._create_analysis_prompt(
            transcript_with_time,
            max_clips,
            min_duration,
            max_duration
        )

        try:
            # Call Gemini API
            response = self.model.generate_content(prompt)
            result_text = response.text

            # Parse the JSON response
            viral_moments = self._parse_gemini_response(result_text)

            print(f"✓ Analysis complete: {len(viral_moments)} viral moments found")
            return viral_moments

        except Exception as e:
            raise Exception(f"Failed to analyze transcript: {str(e)}")

    def _format_transcript_for_analysis(self, segments: List[TranscriptSegment]) -> str:
        """Format transcript segments for AI analysis."""
        formatted = []
        for seg in segments:
            formatted.append(f"[{seg.start:.1f}s - {seg.end:.1f}s] {seg.text}")
        return "\n".join(formatted)

    def _create_analysis_prompt(
        self,
        transcript: str,
        max_clips: int,
        min_duration: int,
        max_duration: int
    ) -> str:
        """Create prompt for Gemini AI analysis."""
        prompt = f"""You are an expert content curator for viral social media clips. Analyze this podcast/video transcript and identify the most engaging, viral-worthy moments that would perform well on platforms like TikTok, Instagram Reels, or YouTube Shorts.

TRANSCRIPT WITH TIMESTAMPS:
{transcript}

TASK:
Find up to {max_clips} moments that are:
1. Highly engaging and attention-grabbing
2. Have strong emotional impact or entertainment value
3. Relatable to real-life situations
4. Self-contained (make sense without additional context)
5. Duration between {min_duration} and {max_duration} seconds

CRITERIA FOR VIRAL MOMENTS:
- Controversial or thought-provoking statements
- Funny or entertaining moments
- Inspirational or motivational quotes
- Surprising revelations or plot twists
- Emotional or heartfelt stories
- Practical advice or life lessons
- Hot takes or unpopular opinions

OUTPUT FORMAT (strict JSON only, no additional text):
{{
  "viral_moments": [
    {{
      "start_time": <start time in seconds as float>,
      "end_time": <end time in seconds as float>,
      "transcript": "<exact text from the transcript>",
      "reason": "<why this moment is viral-worthy, 1-2 sentences>",
      "confidence_score": <score from 0.0 to 1.0>,
      "tags": ["<tag1>", "<tag2>", "<tag3>"]
    }}
  ]
}}

IMPORTANT:
- Return ONLY valid JSON, no markdown formatting or additional text
- Ensure start_time and end_time are within the transcript timestamps
- Confidence score should reflect how viral-worthy the moment is
- Tags should describe the content type (e.g., "funny", "inspirational", "controversial")
- Sort results by confidence_score in descending order
"""
        return prompt

    def _parse_gemini_response(self, response_text: str) -> List[ViralMoment]:
        """Parse Gemini API response into ViralMoment objects."""
        try:
            # Clean response text (remove markdown code blocks if present)
            response_text = response_text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()

            # Parse JSON
            data = json.loads(response_text)

            viral_moments = []
            for moment in data.get("viral_moments", []):
                viral_moments.append(ViralMoment(
                    start_time=float(moment["start_time"]),
                    end_time=float(moment["end_time"]),
                    transcript=moment["transcript"],
                    reason=moment["reason"],
                    confidence_score=float(moment["confidence_score"]),
                    tags=moment.get("tags", [])
                ))

            # Sort by confidence score
            viral_moments.sort(key=lambda x: x.confidence_score, reverse=True)

            return viral_moments

        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse Gemini response as JSON: {str(e)}\nResponse: {response_text}")
        except Exception as e:
            raise Exception(f"Failed to parse Gemini response: {str(e)}")

    def format_moments_for_output(self, moments: List[ViralMoment]) -> List[Dict]:
        """Format viral moments for JSON output."""
        return [
            {
                "clip_id": f"clip_{i+1}",
                "start_time": moment.start_time,
                "end_time": moment.end_time,
                "duration": round(moment.end_time - moment.start_time, 2),
                "transcript": moment.transcript,
                "reason": moment.reason,
                "confidence_score": moment.confidence_score,
                "tags": moment.tags,
                "start_formatted": self._format_time(moment.start_time),
                "end_formatted": self._format_time(moment.end_time)
            }
            for i, moment in enumerate(moments)
        ]

    def _format_time(self, seconds: float) -> str:
        """Format seconds to MM:SS or HH:MM:SS."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"


if __name__ == "__main__":
    # Test the analyzer
    analyzer = GeminiAnalyzer()
    print("Gemini Analyzer initialized successfully")
