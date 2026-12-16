# EasySubber

EasySubber is a Python-based tool that allows you to generate `.srt` subtitle files from video files in various formats (e.g., `.mkv`, `.mp4`, `.avi`). It utilizes OpenAI's Whisper model for speech-to-text transcription, FFmpeg for audio extraction, and Tkinter for a simple graphical user interface (GUI).

## Features

- Supports a variety of video formats: `.mkv`, `.mp4`, `.avi`, etc.
- Automatically creates subtitles in the `.srt` format.
- Whisper model provides high quality speech recognition.
- GUI interface built with Tkinter for ease of use.
- Uses FFmpeg to efficiently extract audio from video files.
- Uses the Vulkan build of `whisper.cpp` for GPU inference when an AMD graphics adapter is detected.

## Requirements

Before using EasySubber, make sure you have the following installed:

- **Python 3.x**
- [Whisper](https://github.com/openai/whisper)
- **FFmpeg**
- **Tkinter** (tipically included with Python)

Install the required Python packages:

```bash
pip install whisper
```

To install FFmpeg:
- **Windows**: [FFmpeg Windows Installation Guide](https://ffmpeg.org/download.html#build-windows)
- **Linux**: `sudo apt install ffmpeg`
- **macOS**: `brew install ffmpeg`

## Usage

1. Clone the repository:
```bash
git clone https://github.com/ignabelitzky/easy-subber.git
cd easy-subber
```
2. Run the program:
```
python main.py
```
3. Select the video file you want to process.
4. EasySubber will generate an `.srt` subtitle file in the same directory as the video.

### AMD graphics cards

On Linux and Windows, EasySubber detects AMD graphics adapters and uses `whisper.cpp` through
`pywhispercpp`, requesting GPU inference. The Whisper model choices remain the same. This requires
a Vulkan-capable graphics driver and a Vulkan-enabled build of `pywhispercpp`; the regular PyPI
wheel is CPU-only.

Install the Vulkan SDK/development libraries for your system, then install the binding from source
with Vulkan enabled:

Linux:

```bash
GGML_VULKAN=1 python -m pip install --no-cache-dir --force-reinstall git+https://github.com/absadiki/pywhispercpp
```

Windows PowerShell:

```powershell
$env:GGML_VULKAN = "1"
python -m pip install --no-cache-dir --force-reinstall git+https://github.com/absadiki/pywhispercpp
```

The first transcription downloads the selected model in whisper.cpp format. On other systems, or
when no AMD adapter is detected, EasySubber continues to use OpenAI Whisper.
The **large** choice uses the `large-v3` model with pywhispercpp, matching OpenAI Whisper's
`large` alias. Its first download is approximately 3 GB.

#### Fedora with Radeon RX 5700 XT

The RX 5700 XT works through Mesa RADV and the Vulkan backend of whisper.cpp. Install the
development tools and create a virtual environment:

```bash
sudo dnf install python3-tkinter ffmpeg-free mesa-vulkan-drivers vulkan-tools vulkan-headers vulkan-loader-devel glslc cmake gcc-c++ python3-devel
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
GGML_VULKAN=1 .venv/bin/python -m pip install --no-cache-dir --no-binary pywhispercpp git+https://github.com/absadiki/pywhispercpp
.venv/bin/python main.py
```

Confirm that `vulkaninfo --summary` lists `AMD Radeon RX 5700 XT (RADV NAVI10)`.
The Vulkan build should contain `libggml-vulkan.so` in `.venv/lib64/python*/site-packages`.
The application loads the shared libraries from that directory when a source build embeds an
obsolete temporary build path. The first run needs internet access to download the chosen model.

## How It Works

1. **File Selection**: Use the Tkinter GUI to select a video file.
2. **Audio Extraction**: FFmpeg extracts the audio track from the video.
3. **Transcription**: OpenAI Whisper handles the transcription by default; on systems with an AMD
   graphics adapter, EasySubber uses `whisper.cpp` and requests GPU inference.
4. **Subtitle Creation**: The transcription is formatted into `.srt` subtitles with proper timestamps.

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests to improve EasySubber.

## License

This project is licensed under the [GNU General Public License v3.0](LICENSE). You can find the full text of the license here [LICENSE](LICENSE).
