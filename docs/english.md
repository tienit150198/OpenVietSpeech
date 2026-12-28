# Vietnamese ASR evaluation

OpenVietSpeech evaluates transcription across Northern, Central and Southern Vietnamese accents. The current release contains tooling and invented text fixtures. A trained model and results on real speakers are future work.

With Python 3.10 or later, run these commands from the project root.

```sh
python score.py examples/demo.csv
python -m unittest discover -s tests -v
```

For your own predictions, provide a UTF-8 CSV with unique `id`, `region` (north, central, south or unknown), `reference` and `hypothesis`. Scores are corpus-level edit rates with whitespace tokens for WER and non-space characters for CER. Normalization preserves Vietnamese accents, lowercases, applies NFC, replaces punctuation with spaces and collapses whitespace.

For experimental inference, install matching PyTorch and torchaudio builds, then install `requirements-asr.txt`. Copy the example manifest to `data/manifest.csv` and replace sample rows with authorized clips. Paths are relative to the manifest. Use mono 16 kHz PCM16 WAV clips up to 25 seconds long.

```sh
python run_asr.py data/manifest.csv runs/check --check
python run_asr.py data/manifest.csv runs/qwen06 --model qwen-small
```

Use a fresh output folder for each run. The other choices are `qwen-large` and `pho`. See the upstream [Qwen3-ASR](https://github.com/QwenLM/Qwen3-ASR) and [PhoWhisper](https://github.com/VinAIResearch/PhoWhisper) projects. First use downloads model weights. Inference is local. Keep audio, transcripts and individual predictions private. Use speaker-disjoint evaluation splits and report regional sample sizes.

No reuse license has been selected for this repository. Third-party models and datasets have separate terms.
