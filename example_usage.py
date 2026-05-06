"""Example usage of the Video Clip Pipeline."""
from src.pipeline import VideoClipPipeline


def example_youtube_video():
    """Example: Process a YouTube video."""
    print("Example 1: Processing YouTube Video")
    print("=" * 60)

    # Initialize pipeline
    pipeline = VideoClipPipeline(
        whisper_model="base"  # Use 'small' or 'medium' for better accuracy
    )

    # Process video
    youtube_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    result = pipeline.process_video(
        youtube_url=youtube_url,
        max_clips=5,
        language="id"  # Use "en" for English, "auto" for auto-detect
    )

    # Print results
    if result["status"] == "success":
        print("\n✓ Success!")
        print(f"Created {len(result['clips'])} clips:")
        for clip in result["clips"]:
            print(f"\n  {clip['clip_id']}: {clip['clip_filename']}")
            print(f"    Duration: {clip['duration']}s")
            print(f"    Confidence: {clip['confidence_score']:.2f}")
            print(f"    Tags: {', '.join(clip['tags'])}")
    else:
        print(f"\n✗ Failed: {result['error_message']}")


def example_local_video():
    """Example: Process a local video file."""
    print("\nExample 2: Processing Local Video")
    print("=" * 60)

    # Initialize pipeline
    pipeline = VideoClipPipeline(whisper_model="base")

    # Process local video
    video_path = "downloads/your_video.mp4"  # Change to your video path

    result = pipeline.process_local_video(
        video_path=video_path,
        video_title="My Podcast Episode",
        max_clips=3,
        language="id"
    )

    # Print results
    if result["status"] == "success":
        print("\n✓ Success!")
        print(f"Created {len(result['clips'])} clips")
    else:
        print(f"\n✗ Failed: {result['error_message']}")


def example_custom_analysis():
    """Example: Custom analysis with individual components."""
    print("\nExample 3: Custom Pipeline")
    print("=" * 60)

    from src.downloader import YouTubeDownloader
    from src.audio_extractor import AudioExtractor
    from src.transcriber import Transcriber
    from src.analyzer import GeminiAnalyzer
    from src.clipper import VideoClipper

    # Step 1: Download
    downloader = YouTubeDownloader()
    video_info = downloader.download("https://www.youtube.com/watch?v=VIDEO_ID")

    # Step 2: Extract audio
    extractor = AudioExtractor()
    audio_path = extractor.extract_audio(video_info["video_path"])

    # Step 3: Transcribe
    transcriber = Transcriber(model_size="base")
    segments = transcriber.transcribe(audio_path, language="id")

    # Step 4: Analyze
    analyzer = GeminiAnalyzer()
    viral_moments = analyzer.analyze_transcript(segments, max_clips=5)

    # Step 5: Create clips
    clipper = VideoClipper()
    clips = clipper.clip_multiple_moments(
        video_path=video_info["video_path"],
        viral_moments=viral_moments,
        video_id=video_info["video_id"]
    )

    print(f"\n✓ Created {len(clips)} clips")


if __name__ == "__main__":
    # Uncomment the example you want to run

    # Example 1: YouTube video (most common use case)
    # example_youtube_video()

    # Example 2: Local video file
    # example_local_video()

    # Example 3: Custom pipeline with individual components
    # example_custom_analysis()

    print("\nℹ️  Uncomment one of the examples in the code to run it")
