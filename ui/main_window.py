from pathlib import Path
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QPlainTextEdit, QLineEdit, QSpinBox, QComboBox, QFileDialog,
    QFrame, QTabWidget, QMessageBox, QProgressBar, QSplitter)
from management import settings
from engine.model_loader import load_model
from engine.prompt_architect import create_prompt
from ui.theme import APP_STYLE

class Worker(QThread):
    status = Signal(str)
    done = Signal(object)
    failed = Signal(str)
    def __init__(self, task, *args):
        super().__init__()
        self.task, self.args = task, args
    def run(self):
        try:
            result = self.task(*self.args)
            self.done.emit(result)
        except Exception as exc:
            self.failed.emit(f"{type(exc).__name__}: {exc}")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(settings.APP_NAME)
        self.resize(1380, 900)
        self.llm = None
        self.image_path = None
        self.worker = None
        self._build()
        self.setStyleSheet(APP_STYLE)
        self._status("Ready. Load the local Qwen3-VL model to begin.")

    def _build(self):
        root = QWidget()
        outer = QVBoxLayout(root)
        header = QHBoxLayout()
        titlebox = QVBoxLayout()
        title = QLabel("LTX-2 Prompt Master")
        title.setObjectName("Title")
        subtitle = QLabel("Cinematic prompt architecture · Local Qwen3-VL · No Ollama")
        subtitle.setObjectName("Muted")
        titlebox.addWidget(title); titlebox.addWidget(subtitle)
        header.addLayout(titlebox); header.addStretch()
        self.model_button = QPushButton("Load Model")
        self.model_button.clicked.connect(self._toggle_model)
        header.addWidget(self.model_button)
        outer.addLayout(header)

        split = QSplitter(Qt.Horizontal)
        left = self._panel()
        ll = QVBoxLayout(left)
        ll.addWidget(QLabel("CREATE"))
        self.prompt = QTextEdit()
        self.prompt.setPlaceholderText("Describe the video you want to create… Include subject, action, setting, dialogue, and any narrative beats.")
        self.prompt.setMinimumHeight(160)
        ll.addWidget(QLabel("Video idea")); ll.addWidget(self.prompt)
        row = QHBoxLayout()
        row.addWidget(QLabel("Maximum duration (seconds)"))
        self.duration = QSpinBox(); self.duration.setRange(1, 86400); self.duration.setValue(6)
        row.addWidget(self.duration); ll.addLayout(row)
        ll.addWidget(QLabel("Image reference (optional)"))
        image_row = QHBoxLayout()
        self.image_label = QLabel("No image selected")
        self.image_label.setObjectName("Muted")
        self.image_label.setWordWrap(True)
        image_btn = QPushButton("Choose Image"); image_btn.setObjectName("Secondary")
        image_btn.clicked.connect(self._choose_image)
        clear_btn = QPushButton("Clear"); clear_btn.setObjectName("Secondary")
        clear_btn.clicked.connect(self._clear_image)
        image_row.addWidget(image_btn); image_row.addWidget(clear_btn)
        ll.addLayout(image_row); ll.addWidget(self.image_label)
        self.image_preview = QLabel("Image preview")
        self.image_preview.setAlignment(Qt.AlignCenter)
        self.image_preview.setMinimumHeight(145)
        self.image_preview.setStyleSheet("background:#101722;border:1px dashed #45546a;border-radius:8px;")
        ll.addWidget(self.image_preview)

        ll.addWidget(QLabel("Creative direction"))
        self.style = self._combo(["Natural cinematic", "Photorealistic", "Stylized animation", "Documentary", "Sci-fi", "Fantasy", "Commercial"])
        self.mood = self._combo(["As appropriate to prompt", "Tense", "Hopeful", "Mysterious", "Dreamlike", "Energetic", "Melancholic"])
        self.camera = self._combo(["Motivated camera movement", "Static tripod", "Slow dolly", "Tracking shot", "Handheld", "Crane / aerial", "Close-up"])
        self.lighting = self._combo(["Cinematic natural lighting", "Golden hour", "Soft diffused", "Low-key dramatic", "Neon", "High-key studio"])
        self.audio = self._combo(["Natural synchronized audio", "Dialogue-forward", "Ambient soundscape", "Music-led", "Silent"])
        self.quality = self._combo(["High detail", "Maximum photorealism", "Clean stylized detail", "Film grain / texture"])
        for label, widget in [("Style", self.style), ("Mood", self.mood), ("Camera", self.camera),
                              ("Lighting", self.lighting), ("Audio", self.audio), ("Quality", self.quality)]:
            line = QHBoxLayout(); line.addWidget(QLabel(label)); line.addWidget(widget, 1); ll.addLayout(line)
        self.generate_button = QPushButton("Generate LTX-2 Prompt")
        self.generate_button.clicked.connect(self._generate)
        self.generate_button.setEnabled(False)
        ll.addWidget(self.generate_button)
        ll.addStretch()

        right = self._panel()
        rl = QVBoxLayout(right)
        rl.addWidget(QLabel("PROMPT OUTPUT"))
        self.tabs = QTabWidget()
        self.scene = QPlainTextEdit(); self.scene.setReadOnly(True)
        self.timeline = QPlainTextEdit(); self.timeline.setReadOnly(True)
        self.negative = QPlainTextEdit(); self.negative.setReadOnly(True)
        self.tabs.addTab(self.scene, "Scene Description")
        self.tabs.addTab(self.timeline, "Timestamped Sequence")
        self.tabs.addTab(self.negative, "Negative Prompt")
        rl.addWidget(self.tabs, 1)
        actions = QHBoxLayout()
        copy_scene = QPushButton("Copy Scene"); copy_scene.setObjectName("Secondary")
        copy_scene.clicked.connect(lambda: self._copy(self.scene.toPlainText()))
        copy_timeline = QPushButton("Copy Sequence"); copy_timeline.setObjectName("Secondary")
        copy_timeline.clicked.connect(lambda: self._copy(self.timeline.toPlainText()))
        copy_all = QPushButton("Copy All")
        copy_all.clicked.connect(self._copy_all)
        actions.addWidget(copy_scene); actions.addWidget(copy_timeline); actions.addStretch(); actions.addWidget(copy_all)
        rl.addLayout(actions)
        split.addWidget(left); split.addWidget(right); split.setSizes([470, 850])
        outer.addWidget(split, 1)

        footer = QFrame(); footer.setObjectName("Panel")
        fl = QVBoxLayout(footer)
        self.status = QLabel("Ready"); self.status.setObjectName("Muted")
        self.progress = QProgressBar(); self.progress.setRange(0, 0); self.progress.hide()
        fl.addWidget(self.status); fl.addWidget(self.progress)
        outer.addWidget(footer)
        self.setCentralWidget(root)

    def _panel(self):
        frame = QFrame(); frame.setObjectName("Panel")
        return frame

    def _combo(self, values):
        combo = QComboBox(); combo.addItems(values); return combo

    def _status(self, text):
        self.status.setText(text)

    def _busy(self, text):
        self._status(text); self.progress.show()
        self.generate_button.setEnabled(False); self.model_button.setEnabled(False)

    def _idle(self):
        self.progress.hide(); self.model_button.setEnabled(True)
        self.generate_button.setEnabled(self.llm is not None)

    def _toggle_model(self):
        if self.llm is not None:
            self.llm = None
            self.model_button.setText("Load Model")
            self.generate_button.setEnabled(False)
            self._status("Model unloaded.")
            return
        self._busy("Loading Qwen3-VL…")
        self.worker = Worker(load_model, settings)
        self.worker.done.connect(self._model_loaded)
        self.worker.failed.connect(self._failed)
        self.worker.start()

    def _model_loaded(self, model):
        self.llm = model; self.model_button.setText("Unload Model")
        self._idle(); self._status("Qwen3-VL loaded. Ready to generate.")

    def _choose_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select visual reference", "", "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        if not path: return
        self.image_path = path
        self.image_label.setText(Path(path).name)
        pix = QPixmap(path)
        self.image_preview.setPixmap(pix.scaled(420, 170, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def _clear_image(self):
        self.image_path = None
        self.image_label.setText("No image selected")
        self.image_preview.clear(); self.image_preview.setText("Image preview")

    def _generate(self):
        prompt = self.prompt.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Missing prompt", "Enter a video idea first."); return
        if not self.llm: return
        options = {"style": self.style.currentText(), "mood": self.mood.currentText(),
                   "camera": self.camera.currentText(), "lighting": self.lighting.currentText(),
                   "audio": self.audio.currentText(), "quality": self.quality.currentText()}
        self._busy("Architecting scene and validating timeline…")
        self.worker = Worker(create_prompt, self.llm, prompt, self.duration.value(), self.image_path, options)
        self.worker.done.connect(self._generated)
        self.worker.failed.connect(self._failed)
        self.worker.start()

    def _generated(self, result):
        self.scene.setPlainText(result["scene"])
        self.timeline.setPlainText(result["timeline"])
        self.negative.setPlainText(result["negative"])
        self.tabs.setCurrentIndex(0)
        self._idle(); self._status("Prompt generated. Timeline validated.")

    def _failed(self, error):
        self._idle(); self._status("Operation failed.")
        QMessageBox.critical(self, "Prompt Master", error)

    def _copy(self, value):
        from PySide6.QtWidgets import QApplication
        QApplication.clipboard().setText(value)
        self._status("Copied to clipboard.")

    def _copy_all(self):
        content = (f"Scene Description:\n{self.scene.toPlainText()}\n\n"
                   f"Timestamped Sequence:\n{self.timeline.toPlainText()}\n\n"
                   f"Negative Prompt:\n{self.negative.toPlainText()}")
        self._copy(content)
