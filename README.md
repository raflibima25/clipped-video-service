# Clipped Video Service

Sistem otomatis untuk membuat viral clips dari YouTube podcast menggunakan AI (Gemini) untuk menganalisis dan memilih momen-momen terbaik.

## Fitur

- 🎥 Download video dari YouTube atau gunakan file lokal
- 🎙️ Ekstraksi audio dan transkripsi dengan Whisper AI
- 🤖 Analisis konten menggunakan Gemini AI untuk menemukan momen viral
- ✂️ Pemotongan video otomatis berdasarkan timestamps
- 📊 Output JSON dengan detail setiap clip
- 🏷️ Tagging dan confidence scoring untuk setiap clip

## Arsitektur

```
YouTube URL/Local Video
    ↓
[1] Download/Load Video (yt-dlp)
    ↓
[2] Extract Audio (ffmpeg)
    ↓
[3] Transcribe with Timestamps (Whisper)
    ↓
[4] AI Analysis (Gemini API)
    ↓
[5] Clip Videos (ffmpeg)
    ↓
Output: JSON + Video Clips
```

## Instalasi

### Prerequisites

1. **Python 3.8+**
2. **python3-venv** - Untuk membuat virtual environment:
   ```bash
   # Ubuntu/Debian
   sudo apt install python3-venv
   # atau untuk Python 3.12 specifically:
   sudo apt install python3.12-venv
   ```

3. **ffmpeg** - Install sesuai OS:
   ```bash
   # Ubuntu/Debian
   sudo apt update && sudo apt install ffmpeg

   # macOS
   brew install ffmpeg

   # Windows
   # Download dari https://ffmpeg.org/download.html
   ```

### Setup

1. Clone repository dan masuk ke direktori:
   ```bash
   cd clipped-video-service
   ```

2. Buat virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # atau
   venv\Scripts\activate  # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Setup environment variables:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` dan masukkan Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

## Cara Penggunaan

### 1. Process YouTube Video

```bash
python main.py --url "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 2. Process Local Video

```bash
python main.py --file "/path/to/video.mp4"
```

### 3. Advanced Options

```bash
python main.py \
  --url "https://www.youtube.com/watch?v=VIDEO_ID" \
  --max-clips 10 \
  --language id \
  --whisper-model small
```

#### Parameter Options:

- `--url`: YouTube video URL
- `--file`: Path ke video lokal
- `--max-clips`: Jumlah maksimal clips (default: 5)
- `--language`: Bahasa transkripsi
  - `id`: Indonesian (default)
  - `en`: English
  - `auto`: Auto-detect
- `--whisper-model`: Model Whisper untuk transkripsi
  - `tiny`: Paling cepat, akurasi rendah
  - `base`: Balance (default)
  - `small`: Lebih akurat
  - `medium`: Sangat akurat, lambat
  - `large`: Paling akurat, sangat lambat

## Output

### Directory Structure

```
clipped-video-service/
├── downloads/          # Downloaded YouTube videos
├── temp/              # Temporary audio files
└── output/            # Final clips dan JSON results
    ├── VIDEO_ID_clip_1.mp4
    ├── VIDEO_ID_clip_2.mp4
    └── VIDEO_ID_result.json
```

### JSON Output Format

```json
{
  "status": "success",
  "video_info": {
    "video_id": "dQw4w9WgXcQ",
    "title": "Video Title",
    "url": "https://youtube.com/...",
    "duration": 3600
  },
  "processing_info": {
    "processing_time_seconds": 245.67,
    "total_clips_created": 5,
    "transcript_segments": 432,
    "timestamp": "2025-11-13T12:00:00"
  },
  "clips": [
    {
      "clip_id": "clip_1",
      "clip_path": "/path/to/clip_1.mp4",
      "clip_filename": "VIDEO_ID_clip_1.mp4",
      "start_time": 125.5,
      "end_time": 185.3,
      "duration": 59.8,
      "transcript": "Transcribed text from the clip...",
      "reason": "This moment is viral-worthy because...",
      "confidence_score": 0.95,
      "tags": ["inspirational", "life-advice", "relatable"]
    }
  ]
}
```

## Troubleshooting

### Error: "ffmpeg not found"
- Pastikan ffmpeg sudah terinstall dan ada di PATH
- Cek dengan: `ffmpeg -version`

### Error: "Gemini API key invalid"
- Periksa `.env` file
- Pastikan API key valid dan aktif
- Cek quota di [Google AI Studio](https://makersuite.google.com/app/apikey)

### Video download gagal
- Periksa koneksi internet
- Pastikan URL valid
- Beberapa video mungkin restricted atau private

### Out of memory
- Gunakan Whisper model lebih kecil (`--whisper-model tiny`)
- Process video lebih pendek
- Increase system RAM

## API Costs

### Gemini API (Free Tier)
- 15 requests per minute
- 1500 requests per day
- Gratis untuk testing dan development

### Resource Usage
- Whisper: Local processing (no cost, but uses CPU/RAM)
- ffmpeg: Local processing (no cost)
- yt-dlp: Local download (no cost)

## Development

### Project Structure

```
src/
├── downloader.py       # YouTube video downloader
├── audio_extractor.py  # Audio extraction from video
├── transcriber.py      # Speech-to-text with timestamps
├── analyzer.py         # AI analysis for viral moments
├── clipper.py          # Video clipping
└── pipeline.py         # Main orchestrator

config/
└── config.py           # Configuration management
```

## Contributing

1. Fork repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## License

MIT License

## Credits

- [Whisper](https://github.com/openai/whisper) by OpenAI
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [Gemini AI](https://deepmind.google/technologies/gemini/) by Google
- [ffmpeg](https://ffmpeg.org/)
