from llama_cpp import Llama

def load_model(settings, progress=None):
    try:
        from llama_cpp.llama_chat_format import Qwen3VLChatHandler
    except ImportError as exc:
        raise RuntimeError(
            "This llama-cpp-python build does not expose Qwen3VLChatHandler. "
            "Install a Qwen3-VL-enabled llama-cpp-python build; image mode cannot run text-only."
        ) from exc
    if not settings.MODEL_PATH.is_file():
        raise FileNotFoundError(f"Qwen3-VL model not found: {settings.MODEL_PATH}")
    if not __import__("os").path.isfile(settings.MMPROJ_PATH):
        raise FileNotFoundError(f"mmproj file not found: {settings.MMPROJ_PATH}")
    if progress: progress("Loading Qwen3-VL model and vision projector…")
    handler = Qwen3VLChatHandler(clip_model_path=settings.MMPROJ_PATH)
    return Llama(
        model_path=str(settings.MODEL_PATH),
        n_gpu_layers=settings.N_GPU_LAYERS,
        n_batch=settings.N_BATCH,
        n_ctx=settings.N_CTX,
        chat_handler=handler,
        verbose=False,
    )
