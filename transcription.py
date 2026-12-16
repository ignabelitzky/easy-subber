import platform
import subprocess
import ctypes
import importlib.util
from pathlib import Path


LANGUAGE_CODES = {
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
}


def has_amd_gpu():
    """Return whether the system reports an AMD display adapter."""
    if platform.system() == "Linux":
        vendor_files = list(Path("/sys/bus/pci/devices").glob("*/vendor"))
        vendor_files += list(Path("/sys/class/drm").glob("card*/device/vendor"))
        for vendor_file in vendor_files:
            try:
                if vendor_file.read_text(encoding="ascii").strip().lower() == "0x1002":
                    return True
            except OSError:
                continue
        return False

    if platform.system() == "Windows":
        try:
            result = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    "(Get-CimInstance Win32_VideoController).PNPDeviceID",
                ],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return "VEN_1002" in result.stdout.upper()

    return False


def load_cpp_model():
    """Load pywhispercpp, including source builds with a stale build RUNPATH."""
    try:
        from pywhispercpp.model import Model
        return Model
    except ImportError as error:
        if platform.system() != "Linux" or ".so" not in str(error):
            raise

        spec = importlib.util.find_spec("_pywhispercpp")
        if spec is None or spec.origin is None:
            raise error
        library_dir = Path(spec.origin).parent
        for name in (
            "libggml-base.so.0",
            "libggml-cpu.so.0",
            "libggml-vulkan.so.0",
            "libggml.so.0",
            "libwhisper.so.1",
        ):
            library = library_dir / name
            if library.exists():
                ctypes.CDLL(str(library), mode=ctypes.RTLD_GLOBAL)

        from pywhispercpp.model import Model
        return Model


def format_timestamp(seconds):
    """Format the timestamp in the SRT HH:MM:SS,mmm format."""
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")

def transcribe_audio(audio_file, save_path, model_name, language):
    """Transcribe the audio and save the subtitles to a file."""
    if has_amd_gpu():
        try:
            Model = load_cpp_model()
        except (ImportError, OSError) as error:
            raise RuntimeError(
                "No se pudo cargar pywhispercpp con Vulkan. Consulta README.md. "
                f"Detalle: {error}"
            ) from error

        # OpenAI Whisper calls large-v3 "large"; pywhispercpp requires its full name.
        cpp_model_name = "large-v3" if model_name == "large" else model_name
        model = Model(
            cpp_model_name,
            context_params={"use_gpu": True},
            print_progress=False,
            print_realtime=False,
            language=LANGUAGE_CODES[language],
        )
        cpp_segments = model.transcribe(audio_file)
        segments = [
            {"start": segment.t0 / 100, "end": segment.t1 / 100, "text": segment.text}
            for segment in cpp_segments
        ]
    else:
        import whisper

        model = whisper.load_model(model_name)
        result = model.transcribe(audio_file, language=language, verbose=False)
        segments = result.get("segments", [])

    # Save the subtitles to a file
    with open(save_path, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments):
            start = segment['start']
            end = segment['end']
            text = segment['text']
            start_time = format_timestamp(start)
            end_time = format_timestamp(end)
            f.write(f"{i+1}\n{start_time} --> {end_time}\n{text}\n\n")
