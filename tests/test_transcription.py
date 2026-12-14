import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from transcription import format_timestamp, transcribe_audio


class TranscriptionTests(unittest.TestCase):
    def test_format_timestamp_uses_comma_before_milliseconds(self):
        self.assertEqual(format_timestamp(1.25), "00:00:01,250")

    def test_transcribe_audio_writes_accented_text_as_utf8(self):
        fake_model = types.SimpleNamespace(
            transcribe=lambda audio_file, language, verbose: {
                "segments": [
                    {"start": 1.25, "end": 2.5, "text": "Canción y café"}
                ]
            }
        )
        fake_whisper = types.SimpleNamespace(load_model=lambda model_name: fake_model)

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "subtitles.srt"
            with patch.dict(sys.modules, {"whisper": fake_whisper}):
                transcribe_audio("audio.wav", output_path, "base", "Spanish")

            self.assertEqual(
                output_path.read_bytes(),
                "1\n00:00:01,250 --> 00:00:02,500\nCanción y café\n\n".encode("utf-8"),
            )


if __name__ == "__main__":
    unittest.main()
