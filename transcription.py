def format_timestamp(seconds):
    """Format the timestamp in the SRT HH:MM:SS,mmm format."""
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")

def transcribe_audio(audio_file, save_path, model_name, language):
    """Transcribe the audio and save the subtitles to a file."""
    import whisper

    model = whisper.load_model(model_name)
    result = model.transcribe(audio_file, language=language, verbose=False)

    segments = result.get('segments', [])

    # Save the subtitles to a file
    with open(save_path, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments):
            start = segment['start']
            end = segment['end']
            text = segment['text']
            start_time = format_timestamp(start)
            end_time = format_timestamp(end)
            f.write(f"{i+1}\n{start_time} --> {end_time}\n{text}\n\n")
