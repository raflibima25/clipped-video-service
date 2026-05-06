"""Main entry point for the clipped video service."""
import argparse
import sys
from pathlib import Path
from src.pipeline import VideoClipPipeline


def main():
    """Main function to run the video clip service."""
    parser = argparse.ArgumentParser(
        description="Create viral clips from YouTube videos or local video files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a YouTube video
  python main.py --url "https://www.youtube.com/watch?v=VIDEO_ID"

  # Process a local video file
  python main.py --file "/path/to/video.mp4"

  # Customize settings
  python main.py --url "URL" --max-clips 10 --language en --whisper-model small
        """
    )

    # Input source (mutually exclusive)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--url",
        type=str,
        help="YouTube video URL to process"
    )
    input_group.add_argument(
        "--file",
        type=str,
        help="Local video file path to process"
    )

    # Optional parameters
    parser.add_argument(
        "--max-clips",
        type=int,
        default=5,
        help="Maximum number of clips to create (default: 5)"
    )
    parser.add_argument(
        "--language",
        type=str,
        default="id",
        choices=["id", "en", "auto"],
        help="Language code for transcription: id (Indonesian), en (English), auto (auto-detect). Default: id"
    )
    parser.add_argument(
        "--whisper-model",
        type=str,
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: base). Larger = more accurate but slower"
    )

    args = parser.parse_args()

    # Validate file path if provided
    if args.file:
        file_path = Path(args.file)
        if not file_path.exists():
            print(f"Error: Video file not found: {args.file}")
            sys.exit(1)
        if not file_path.suffix.lower() in [".mp4", ".mov", ".avi", ".mkv", ".webm"]:
            print(f"Warning: File extension {file_path.suffix} may not be supported")

    try:
        # Initialize pipeline
        print("Initializing pipeline...\n")
        pipeline = VideoClipPipeline(whisper_model=args.whisper_model)

        # Process video
        if args.url:
            result = pipeline.process_video(
                youtube_url=args.url,
                max_clips=args.max_clips,
                language=args.language
            )
        else:
            result = pipeline.process_local_video(
                video_path=args.file,
                max_clips=args.max_clips,
                language=args.language
            )

        # Check result
        if result["status"] == "success":
            print(f"\n✓ Success! Created {result['processing_info']['total_clips_created']} clips")
            print(f"\nClip details:")
            for clip in result["clips"]:
                print(f"\n  {clip['clip_id']}:")
                print(f"    File: {clip['clip_filename']}")
                print(f"    Duration: {clip['duration']}s")
                print(f"    Confidence: {clip['confidence_score']:.2f}")
                print(f"    Reason: {clip['reason']}")
                print(f"    Tags: {', '.join(clip['tags'])}")

            sys.exit(0)
        else:
            print(f"\n✗ Processing failed: {result['error_message']}")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
