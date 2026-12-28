"""Transcribe short local WAV clips. Model weights are downloaded on first use."""
import argparse
import csv
import json
import platform
import time
import wave
from importlib.metadata import version
from pathlib import Path

from score import evaluate, read_rows

MODELS = {
    "qwen-small": "Qwen/Qwen3-ASR-0.6B",
    "qwen-large": "Qwen/Qwen3-ASR-1.7B",
    "pho": "vinai/PhoWhisper-large",
}


def validate_audio(manifest, rows):
    total = 0
    for row in rows:
        path = (manifest.parent / row["audio"]).resolve(strict=True)
        if not path.is_relative_to(manifest.parent.resolve()) or path.suffix.lower() != ".wav":
            raise ValueError("Use WAV files inside the manifest directory")
        with wave.open(str(path), "rb") as f:
            length = f.getnframes() / f.getframerate()
            if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, 16000) or not 0 < length <= 25:
                raise ValueError(f"{row['id']}: expected mono PCM16, 16 kHz, 0–25 seconds")
            if len(f.readframes(f.getnframes())) != 2 * f.getnframes():
                raise ValueError(f"{row['id']}: truncated audio")
        row["audio"] = str(path)
        total += length
    return total


def load_engine(model, gpu):
    import torch
    dtype = torch.float16 if gpu else torch.float32
    if model == "pho":
        from transformers import pipeline
        pipe = pipeline("automatic-speech-recognition", model=MODELS[model],
                        device=0 if gpu else -1, dtype=dtype)
        return lambda wav: pipe(wav, generate_kwargs={"language": "vi", "task": "transcribe"})["text"]
    from qwen_asr import Qwen3ASRModel
    if gpu and torch.cuda.is_bf16_supported():
        dtype = torch.bfloat16
    engine = Qwen3ASRModel.from_pretrained(
        MODELS[model], dtype=dtype, device_map="cuda:0" if gpu else "cpu",
        max_inference_batch_size=1, max_new_tokens=256)
    return lambda wav: engine.transcribe(audio=wav, language="Vietnamese")[0].text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path, help="New directory for this run")
    parser.add_argument("--model", choices=MODELS, default="qwen-small")
    parser.add_argument("--check", action="store_true", help="Validate only, no model download")
    args = parser.parse_args()
    rows = read_rows(args.manifest, field="audio")
    duration = validate_audio(args.manifest, rows)
    print(f"{len(rows)} clips, {duration:.2f} seconds")
    if args.check:
        return
    if args.output.exists():
        parser.error("Choose a new output directory")
    import soundfile as sf
    import torch
    gpu = torch.cuda.is_available()
    engine = load_engine(args.model, gpu)

    def decode(row):
        samples, rate = sf.read(row["audio"], dtype="float32")
        assert rate == 16000
        if args.model == "pho":
            return engine(samples)
        return engine((samples, rate))

    with torch.inference_mode():
        decode(rows[0])  # warm up before measuring
        if gpu:
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
        start = time.perf_counter()
        for row in rows:
            row["hypothesis"] = decode(row)
        if gpu:
            torch.cuda.synchronize()
        elapsed = time.perf_counter() - start
    report = dict(model=MODELS[args.model], python=platform.python_version(),
                  device=torch.cuda.get_device_name() if gpu else "cpu",
                  versions={p: version(p) for p in ("torch", "transformers", "soundfile", "qwen-asr")},
                  audio_seconds=duration, elapsed_seconds=elapsed, rtf=elapsed/duration,
                  peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20 if gpu else None,
                  scores=evaluate(rows))
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "predictions.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "region", "reference", "hypothesis"],
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    result = json.dumps(report, indent=2)
    (args.output / "metrics.json").write_text(result + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
