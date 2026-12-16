"""Lightweight CLI wrapper around faster-whisper for local transcription."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel, __version__


def decode_audio_ffmpeg(input_path: str) -> np.ndarray:
    """Decode any media file to 16 kHz mono float32 PCM via ffmpeg."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found in PATH — required to decode media")
    cmd = [
        ffmpeg,
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        input_path,
        "-f",
        "f32le",
        "-acodec",
        "pcm_f32le",
        "-ac",
        "1",
        "-ar",
        "16000",
        "pipe:1",
    ]
    proc = subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"ffmpeg failed to decode {input_path}: {err or f'exit {proc.returncode}'}"
        )
    audio = np.frombuffer(proc.stdout, dtype=np.float32).copy()
    if audio.size == 0:
        raise RuntimeError(f"no audio samples decoded from {input_path}")
    return audio


def predecode_wav_16k(input_path: str, wav_path: str) -> None:
    """Pre-decode media audio to a 16 kHz mono 16-bit PCM WAV file via ffmpeg."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found in PATH — required to decode media")
    cmd = [
        ffmpeg,
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        input_path,
        "-acodec",
        "pcm_s16le",
        "-ac",
        "1",
        "-ar",
        "16000",
        wav_path,
    ]
    proc = subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"ffmpeg failed to pre-decode WAV for {input_path}: {err or f'exit {proc.returncode}'}"
        )


def run_transcribe(audio: np.ndarray, args: argparse.Namespace):
    """Run WhisperModel transcription, falling back to CPU when device=auto lacks CUDA libs."""

    def _exec(device: str):
        model = WhisperModel(args.model, device=device, compute_type=args.compute_type)
        segments, info = model.transcribe(audio, language=args.language)
        return list(segments), info

    try:
        return _exec(args.device)
    except RuntimeError as exc:
        msg = str(exc).lower()
        if args.device == "auto" and any(
            tok in msg for tok in ("cublas", "cudnn", "cuda", "libnv")
        ):
            sys.stderr.write(
                f"creative-transcribe: CUDA runtime unavailable ({exc}); falling back to cpu\n"
            )
            return _exec("cpu")
        raise


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Transcribe audio/video with faster-whisper"
    )
    parser.add_argument("input", nargs="?", help="Path to audio or video file")
    parser.add_argument(
        "--model", default="small", help="Whisper model size/name (default: small)"
    )
    parser.add_argument(
        "--language", default=None, help="Language code (e.g. es, en)"
    )
    parser.add_argument(
        "--format",
        choices=["txt", "json", "srt"],
        default="txt",
        help="Output format",
    )
    parser.add_argument("--device", default="auto", help="Device: auto, cpu, cuda")
    parser.add_argument(
        "--compute-type",
        default="int8",
        help="CTranslate2 compute type (default: int8)",
    )
    parser.add_argument(
        "-o", "--output", default="-", help="Output file path or - for stdout"
    )
    parser.add_argument(
        "--decode-wav",
        default=None,
        help="Pre-decode input media to 16 kHz mono WAV at this path and exit without running Whisper",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"creative-transcribe (faster-whisper {__version__})",
    )
    args = parser.parse_args()
    if not args.input:
        parser.print_help()
        return 2
    if args.decode_wav:
        try:
            predecode_wav_16k(args.input, args.decode_wav)
        except (RuntimeError, OSError) as exc:
            sys.stderr.write(f"creative-transcribe: {exc}\n")
            return 1
        return 0
    try:
        audio = decode_audio_ffmpeg(args.input)
        segs, info = run_transcribe(audio, args)
    except (RuntimeError, OSError) as exc:
        sys.stderr.write(f"creative-transcribe: {exc}\n")
        return 1
    if args.format == "json":
        payload = {
            "language": info.language,
            "duration": info.duration,
            "segments": [
                {"start": s.start, "end": s.end, "text": s.text.strip()}
                for s in segs
            ],
        }
        text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    elif args.format == "srt":

        def fmt(t: float) -> str:
            ms = int(round(t * 1000))
            h, rem = divmod(ms, 3600000)
            m, rem = divmod(rem, 60000)
            s, ms = divmod(rem, 1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

        lines = []
        for idx, s in enumerate(segs, 1):
            lines.append(f"{idx}\n{fmt(s.start)} --> {fmt(s.end)}\n{s.text.strip()}\n")
        text = "\n".join(lines)
    else:
        text = "\n".join(s.text.strip() for s in segs) + "\n"
    if args.output == "-":
        sys.stdout.write(text)
    else:
        Path(args.output).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
