import random

from llama_cpp import Llama


def load_model(settings, progress=None):
    try:
        # llama-cpp-python exposes the Qwen2.5-VL multimodal handler under
        # this name; Qwen3VLChatHandler is not part of its public API.
        from llama_cpp.llama_chat_format import Qwen25VLChatHandler
    except ImportError as exc:
        raise RuntimeError(
            "This llama-cpp-python build does not expose Qwen25VLChatHandler. "
            "Install a llama-cpp-python build with Qwen2.5-VL multimodal support; "
            "image mode cannot run without its vision handler."
        ) from exc

    if not settings.MODEL_PATH.is_file():
        raise FileNotFoundError(f"Qwen3-VL model not found: {settings.MODEL_PATH}")
    if not __import__("os").path.isfile(settings.MMPROJ_PATH):
        raise FileNotFoundError(f"mmproj file not found: {settings.MMPROJ_PATH}")

    if progress:
        progress("Loading Qwen-VL model and vision projector…")

    handler = Qwen25VLChatHandler(clip_model_path=settings.MMPROJ_PATH)
    return Llama(
        model_path=str(settings.MODEL_PATH),
        n_gpu_layers=settings.N_GPU_LAYERS,
        n_batch=settings.N_BATCH,
        n_ctx=settings.N_CTX,
        seed=random.randint(0, 2 ** 32 - 1),
        chat_handler=handler,
        verbose=False,
    )
