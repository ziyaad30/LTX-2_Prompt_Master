# LTX-2 Prompt Master

Standalone **Flask** application for producing Sulphur 2 / LingBot-compatible prompts using local Qwen3-VL inference through **llama-cpp-python**. No Ollama and no ComfyUI imports.

## Sulphur 2 prompt workflow

Generation is deliberately two-stage:

1. **Caption:** one cohesive English prose paragraph, under 1000 characters, with scene/subject details and chronological timestamped actions. Static scene elements remain untimestamped. Audio, music, and voiceover instructions are ignored.
2. **Structured JSON:** preserves the caption verbatim and returns the requested duration, comprehensive scene/camera description, prominent elements with timestamped actions, and camera information.

There is no Negative Prompt output or negative-prompt field.

Timestamps use [MM:SS – MM:SS] below one hour and [HH:MM:SS – HH:MM:SS] at one hour or longer. The timeline starts at zero, has no gaps or overlaps, and ends exactly at the requested duration. Python validates the caption and JSON; invalid output is retried once and then rejected.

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
