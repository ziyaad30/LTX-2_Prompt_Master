# LTX-2 Prompt Master

Standalone **Flask** application for creating directly usable **Sulphur 2 prompts** with local Qwen3-VL inference through **llama-cpp-python**. No Ollama and no ComfyUI imports.

## Output format

The generated prompt contains exactly two sections:

1. **Scene Description** — the scene, subjects, visible appearance, setting, composition, lighting, visual style, and camera framing. With a reference image, visible facts are the source of truth.
2. **Timestamped Sequence** — chronological action beats covering the exact requested duration.

This is a directly usable Sulphur 2 prompt, not a caption conversion or structured JSON output. There is no Negative Prompt section or negative-prompt field. Relevant dialogue and sound requests remain part of the scene/action prompt.

## Timestamp validation

Timestamps use [MM:SS – MM:SS] below one hour and [HH:MM:SS – HH:MM:SS] at one hour or longer. The sequence starts at zero, has no gaps or overlaps, and ends exactly at the requested duration. Python validates the generated sequence; invalid output is retried once and then rejected.

## Configuration

Model paths and inference settings are in `management/settings.py`. The configured model values are preserved:
- `Qwen3-VL-4B-Instruct-Q4_K_M.gguf`
- `mmproj-Qwen3VL-4B-Instruct-F16.gguf`
- GPU layers 20, batch 512, context 4096, max tokens 1200
- Temperature 0.35, top-p 0.90, repeat penalty 1.05

## Install and run

```powershell
python -m pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:7860`.

The installed llama-cpp-python build must expose `Qwen3VLChatHandler` and support the configured mmproj. Run tests with `python -m unittest discover -s tests -v`.
