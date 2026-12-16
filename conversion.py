import subprocess

def extract_audio(video_file, output_audio_file):
    """Extracts audio from a video file and saves it as a WAV file.

    Args:
        video_file (str): The path to the video file.
        output_audio_file (str): The path to save the audio file.

    Returns:
        bool: True if the audio extraction was successful, False otherwise.
    """
    try:
        command = [
            'ffmpeg',
            '-hide_banner',
            '-loglevel', 'error',
            '-y',
            '-i', video_file,    # Input video file
            '-map', '0:a:0',     # First audio track, including in multi-track MKV files
            '-vn',                # Disable video recording
            '-ac', '1',           # Set audio channels to mono
            '-ar', '16000',       # Set audio sampling rate to 16 kHz
            '-acodec', 'pcm_s16le',  # Set audio codec to PCM 16-bit little-endian
            output_audio_file    # Output audio file
        ]

        subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"Audio extracted successfully to {output_audio_file}")
        return True
    
    except subprocess.CalledProcessError as e:
        print(f"Error extracting audio: {e.stderr.strip() or e}")
        return False
    except OSError as e:
        print(f"Error starting FFmpeg: {e}")
        return False
