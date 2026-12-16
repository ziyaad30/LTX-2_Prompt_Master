APP_STYLE = """
QWidget { background: #11151c; color: #e8edf5; font-family: Segoe UI; font-size: 10pt; }
QMainWindow { background: #11151c; }
QFrame#Panel { background: #1a202b; border: 1px solid #2b3545; border-radius: 12px; }
QLabel#Title { font-size: 22pt; font-weight: 700; color: #f4f7fb; }
QLabel#Muted { color: #9ba9bb; }
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox {
 background: #101722; border: 1px solid #344154; border-radius: 7px;
 padding: 8px; selection-background-color: #3978c6;
}
QPushButton { background: #2d6fbd; border: 0; border-radius: 7px; padding: 9px 15px; font-weight: 600; }
QPushButton:hover { background: #3985d8; }
QPushButton:disabled { background: #354252; color: #8995a5; }
QPushButton#Secondary { background: #2a3442; }
QPushButton#Secondary:hover { background: #39495d; }
QTabWidget::pane { border: 1px solid #2b3545; border-radius: 8px; }
QTabBar::tab { background: #1a202b; padding: 9px 16px; border-top-left-radius: 6px; border-top-right-radius: 6px; }
QTabBar::tab:selected { background: #2b3b50; }
QProgressBar { background: #101722; border: 0; border-radius: 4px; height: 7px; }
QProgressBar::chunk { background: #3990e8; border-radius: 4px; }
"""