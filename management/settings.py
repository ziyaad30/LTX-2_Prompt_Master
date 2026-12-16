from pathlib import Path

# Model and environment paths — kept as supplied.
MODEL_PATH = Path(r"C:\Users\User\PycharmProjects\pythonProject\models\text_encoders\Qwen3VL-4B-Instruct-Q4_K_M.gguf")
MMPROJ_PATH = r"C:\Users\User\PycharmProjects\pythonProject\models\clip_vision\mmproj-Qwen3VL-4B-Instruct-F16.gguf"
N_GPU_LAYERS = 20
N_BATCH = 512
N_CTX = 4096
MAX_TOKENS = 1200
TEMPERATURE = 0.35
TOP_P = 0.90
REPEAT_PENALTY = 1.05

APP_NAME = "LTX-2 Prompt Master"
