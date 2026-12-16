import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from transcription import format_timestamp, load_cpp_model, transcribe_audio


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
            with patch("transcription.has_amd_gpu", return_value=False), patch.dict(sys.modules, {"whisper": fake_whisper}):
                transcribe_audio("audio.wav", output_path, "base", "Spanish")

            self.assertEqual(
                output_path.read_bytes(),
                "1\n00:00:01,250 --> 00:00:02,500\nCanción y café\n\n".encode("utf-8"),
            )

    def test_cpp_segments_and_language_are_written_to_srt(self):
        segment = types.SimpleNamespace(t0=125, t1=250, text="Canción y café")
        selected_models = []
        class FakeModel:
            def __init__(self, model_name, **kwargs):
                selected_models.append(model_name)
                self.transcribe = lambda audio_file: [segment]
                self.kwargs = kwargs
                self.model_name = model_name

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "subtitles.srt"
            with patch("transcription.has_amd_gpu", return_value=True), patch("transcription.load_cpp_model", return_value=FakeModel):
                transcribe_audio("audio.wav", output_path, "base", "Spanish")
            self.assertEqual(output_path.read_text(), "1\n00:00:01,250 --> 00:00:02,500\nCanción y café\n\n")
            self.assertEqual(selected_models, ["base"])

    def test_large_selection_uses_cpp_large_v3_model(self):
        selected_models = []
        class FakeModel:
            def __init__(self, model_name, **kwargs):
                selected_models.append(model_name)

            def transcribe(self, audio_file):
                return []

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "subtitles.srt"
            with patch("transcription.has_amd_gpu", return_value=True), patch("transcription.load_cpp_model", return_value=FakeModel):
                transcribe_audio("audio.wav", output_path, "large", "English")
        self.assertEqual(selected_models, ["large-v3"])

    def test_installed_cpp_binding_loads(self):
        try:
            model = load_cpp_model()
        except ImportError:
            self.skipTest("pywhispercpp is not installed")
        self.assertEqual(model.__name__, "Model")


if __name__ == "__main__":
    unittest.main()
