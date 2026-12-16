# LTX-2 Prompt Master

A standalone **Flask web application** for building cinematic LTX-2 prompts with local Qwen3-VL inference through **llama-cpp-python**. No Ollama and no ComfyUI imports.

## Features
- Responsive browser interface served locally by Flask.
- Optional image upload with preview and Qwen3-VL vision input.
- Scene Description is always first. With an image it is grounded in visible details; without one it is derived from the user's text.
- Timestamped sequence with strict duration, chronology, continuity, and formatting validation. Invalid output is regenerated once.
- Separate scene, sequence, and negative-prompt outputs with copy controls.
- Creative direction presets for style, mood, camera, lighting, audio, and quality.
- Local model load/unload controls.

## Configuration
Model paths and inference settings are in `management/settings.py`. Supplied values are preserved:
- `Qwen3-VL-4B-Instruct-Q4_K_M.gguf`
- `mmproj-Qwen3VL-4B-Instruct-F16.gguf`
- GPU layers 20, batch 512, context 4096, max tokens 1200
- Temperature 0.35, top-p 0.90, repeat penalty 1.05

## Install and run
Use a Python environment compatible with your CUDA-enabled llama-cpp-python build:

```powershell
python -m pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:7860`.

The installed llama-cpp-python build must expose `Qwen3VLChatHandler` and support the configured mmproj. If it does not, model loading reports a compatibility error; image requests are never silently downgraded to text-only.

Run timeline tests:

```powershell
python -m unittest discover -s tests -v
```

## Output contract
1. **Scene Description** always appears first.
2. **Timestamped Sequence** follows.
3. **Negative Prompt** follows the sequence.

Under one hour use `[MM:SS – MM:SS]`; at one hour or longer use `[HH:MM:SS – HH:MM:SS]`. The timeline must start at zero, remain continuous and non-overlapping, and end exactly at the requested duration.
