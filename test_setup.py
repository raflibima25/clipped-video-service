"""Test script to verify all dependencies and configurations."""
import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor} (requires 3.8+)")
        return False


def check_ffmpeg():
    """Check if ffmpeg is installed."""
    print("\nChecking ffmpeg...")
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"  ✓ {version_line}")
            return True
        else:
            print("  ✗ ffmpeg not working properly")
            return False
    except FileNotFoundError:
        print("  ✗ ffmpeg not found")
        print("    Install: sudo apt install ffmpeg (Ubuntu/Debian)")
        print("    Install: brew install ffmpeg (macOS)")
        return False


def check_dependencies():
    """Check if all Python dependencies are installed."""
    print("\nChecking Python dependencies...")
    required_packages = [
        "yt_dlp",
        "ffmpeg",
        "google.generativeai",
        "whisper",
        "dotenv",
        "pydantic"
    ]

    all_installed = True
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} not installed")
            all_installed = False

    return all_installed


def check_env_file():
    """Check if .env file exists and has API key."""
    print("\nChecking environment configuration...")
    env_path = Path(".env")

    if not env_path.exists():
        print("  ✗ .env file not found")
        print("    Run: cp .env.example .env")
        return False

    with open(env_path, "r") as f:
        content = f.read()

    if "your_gemini_api_key_here" in content or "GEMINI_API_KEY=" not in content:
        print("  ⚠️  .env file exists but GEMINI_API_KEY not configured")
        print("    Edit .env and add your API key")
        return False

    print("  ✓ .env file configured")
    return True


def check_directories():
    """Check if required directories exist."""
    print("\nChecking directories...")
    dirs = ["downloads", "temp", "output", "src", "config"]

    all_exist = True
    for dir_name in dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"  ✓ {dir_name}/")
        else:
            print(f"  ✗ {dir_name}/ not found")
            all_exist = False

    return all_exist


def test_imports():
    """Test if all modules can be imported."""
    print("\nTesting module imports...")

    modules = [
        "config.config",
        "src.downloader",
        "src.audio_extractor",
        "src.transcriber",
        "src.analyzer",
        "src.clipper",
        "src.pipeline"
    ]

    all_imported = True
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except Exception as e:
            print(f"  ✗ {module}: {str(e)}")
            all_imported = False

    return all_imported


def main():
    """Run all checks."""
    print("=" * 60)
    print("Testing Clipped Video Service Setup")
    print("=" * 60)
    print()

    results = {
        "Python version": check_python_version(),
        "ffmpeg": check_ffmpeg(),
        "Dependencies": check_dependencies(),
        "Environment": check_env_file(),
        "Directories": check_directories(),
        "Module imports": test_imports()
    }

    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)

    all_passed = True
    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {check}")
        if not passed:
            all_passed = False

    print("\n" + "=" * 60)

    if all_passed:
        print("✓ All checks passed! System is ready to use.")
        print("\nNext steps:")
        print("  python main.py --url 'YOUR_YOUTUBE_URL'")
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Install ffmpeg: sudo apt install ffmpeg")
        print("  3. Setup .env file: cp .env.example .env")
        print("  4. Add Gemini API key to .env")

    print("=" * 60)
    print()

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
