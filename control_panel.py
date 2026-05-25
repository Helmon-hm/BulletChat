
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QComboBox, QGroupBox, QFormLayout, QLineEdit,
    QSpinBox, QTabWidget, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from config import STYLES, API_TYPES, AREA_OPTIONS, load_config, save_config


class ControlPanel(QWidget):
    toggle_danmaku = pyqtSignal(bool)
    change_style = pyqtSignal(str)
    open_settings = pyqtSignal()
    minimize_to_tray = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.is_running = False
        self.init_ui()

    def closeEvent(self, event):
        event.ignore()
        self.minimize_to_tray.emit()

    def init_ui(self):
        self.setWindowTitle("游戏弹幕生成器")
        self.setFixedSize(400, 500)

        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        title_label = QLabel("游戏弹幕生成器")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont("Microsoft YaHei", 20, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2563eb;")
        layout.addWidget(title_label)

        status_group = QGroupBox("状态")
        status_layout = QVBoxLayout()
        self.status_label = QLabel("状态: 未运行")
        self.status_label.setStyleSheet("color: #666; font-size: 14px;")
        self.danmaku_count_label = QLabel("弹幕数量: 0")
        self.danmaku_count_label.setStyleSheet("color: #666; font-size: 14px;")
        status_layout.addWidget(self.status_label)
        status_layout.addWidget(self.danmaku_count_label)
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)

        control_group = QGroupBox("控制")
        control_layout = QVBoxLayout()

        self.start_button = QPushButton("开始弹幕")
        self.start_button.setMinimumHeight(50)
        self.start_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #7c3aed);
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #8b5cf6);
            }
        """)
        self.start_button.clicked.connect(self.toggle_start)
        control_layout.addWidget(self.start_button)

        style_layout = QHBoxLayout()
        style_label = QLabel("弹幕风格:")
        self.style_combo = QComboBox()
        for key, name in STYLES.items():
            self.style_combo.addItem(name, key)
        self.style_combo.setCurrentText(STYLES.get(self.config["danmaku_style"], "幽默搞笑"))
        self.style_combo.currentTextChanged.connect(self.on_style_changed)
        style_layout.addWidget(style_label)
        style_layout.addWidget(self.style_combo)
        control_layout.addLayout(style_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        button_layout = QHBoxLayout()
        self.settings_button = QPushButton("设置")
        self.settings_button.setMinimumHeight(40)
        self.settings_button.clicked.connect(self.open_settings.emit)
        self.tray_button = QPushButton("最小化到托盘")
        self.tray_button.setMinimumHeight(40)
        self.tray_button.clicked.connect(self.minimize_to_tray.emit)
        button_layout.addWidget(self.settings_button)
        button_layout.addWidget(self.tray_button)
        layout.addLayout(button_layout)

        layout.addStretch()

        self.setLayout(layout)
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f0f4ff, stop:1 #e0e7ff);
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cbd5e1;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QPushButton {
                background: #e2e8f0;
                border: none;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
            QPushButton:hover {
                background: #cbd5e1;
            }
            QComboBox {
                padding: 8px;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                background: white;
            }
        """)

    def toggle_start(self):
        self.is_running = not self.is_running
        if self.is_running:
            self.start_button.setText("停止弹幕")
            self.start_button.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #ef4444, stop:1 #dc2626);
                    color: white;
                    font-size: 16px;
                    font-weight: bold;
                    border-radius: 10px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #f87171, stop:1 #ef4444);
                }
            """)
            self.status_label.setText("状态: 运行中")
            self.status_label.setStyleSheet("color: #16a34a; font-size: 14px; font-weight: bold;")
        else:
            self.start_button.setText("开始弹幕")
            self.start_button.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #2563eb, stop:1 #7c3aed);
                    color: white;
                    font-size: 16px;
                    font-weight: bold;
                    border-radius: 10px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #3b82f6, stop:1 #8b5cf6);
                }
            """)
            self.status_label.setText("状态: 未运行")
            self.status_label.setStyleSheet("color: #666; font-size: 14px;")
        self.toggle_danmaku.emit(self.is_running)

    def on_style_changed(self):
        style_key = self.style_combo.currentData()
        self.config["danmaku_style"] = style_key
        save_config(self.config)
        self.change_style.emit(style_key)

    def update_danmaku_count(self, count: int):
        self.danmaku_count_label.setText(f"弹幕数量: {count}")

    def update_config(self, config: dict):
        self.config = config
        self.style_combo.setCurrentText(STYLES.get(config["danmaku_style"], "幽默搞笑"))


class SettingsDialog(QWidget):
    config_saved = pyqtSignal(dict)

    def __init__(self, config: dict):
        super().__init__()
        self.config = config.copy()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("设置")
        self.setFixedSize(450, 700)

        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        tabs = QTabWidget()

        api_tab = QWidget()
        api_layout = QFormLayout()
        self.api_type_combo = QComboBox()
        for key, name in API_TYPES.items():
            self.api_type_combo.addItem(name, key)
        current_type = self.config.get("api_type", "openai_chat")
        self.api_type_combo.setCurrentText(API_TYPES.get(current_type, API_TYPES["openai_chat"]))
        self.api_key_input = QLineEdit(self.config["api_key"])
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_endpoint_input = QLineEdit(self.config["api_endpoint"])
        self.api_model_input = QLineEdit(self.config.get("model", "gpt-4-vision-preview"))
        api_layout.addRow("API类型:", self.api_type_combo)
        api_layout.addRow("API密钥:", self.api_key_input)
        api_layout.addRow("API地址:", self.api_endpoint_input)
        api_layout.addRow("模型名称:", self.api_model_input)
        api_tab.setLayout(api_layout)

        danmaku_tab = QWidget()
        danmaku_layout = QFormLayout()
        self.area_combo = QComboBox()
        for key, name in AREA_OPTIONS.items():
            self.area_combo.addItem(name, key)
        current_area = self.config.get("danmaku_area", "full")
        self.area_combo.setCurrentText(AREA_OPTIONS.get(current_area, AREA_OPTIONS["full"]))
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1000, 30000)
        self.interval_spin.setSingleStep(1000)
        self.interval_spin.setValue(self.config["capture_interval"])
        self.interval_spin.setSuffix(" 毫秒")
        self.max_danmakus_spin = QSpinBox()
        self.max_danmakus_spin.setRange(1, 50)
        self.max_danmakus_spin.setValue(self.config["max_danmakus"])
        self.speed_spin = QSpinBox()
        self.speed_spin.setRange(1, 10)
        self.speed_spin.setValue(self.config["danmaku_speed"])
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(12, 48)
        self.font_size_spin.setValue(self.config["font_size"])
        danmaku_layout.addRow("显示区域:", self.area_combo)
        danmaku_layout.addRow("捕获间隔:", self.interval_spin)
        danmaku_layout.addRow("最大弹幕数:", self.max_danmakus_spin)
        danmaku_layout.addRow("弹幕速度:", self.speed_spin)
        danmaku_layout.addRow("字体大小:", self.font_size_spin)
        danmaku_tab.setLayout(danmaku_layout)

        screen_tab = QWidget()
        screen_layout = QFormLayout()
        self.x_spin = QSpinBox()
        self.x_spin.setRange(0, 9999)
        self.x_spin.setValue(self.config["screen_region"]["x"])
        self.y_spin = QSpinBox()
        self.y_spin.setRange(0, 9999)
        self.y_spin.setValue(self.config["screen_region"]["y"])
        self.width_spin = QSpinBox()
        self.width_spin.setRange(100, 9999)
        self.width_spin.setValue(self.config["screen_region"]["width"])
        self.height_spin = QSpinBox()
        self.height_spin.setRange(100, 9999)
        self.height_spin.setValue(self.config["screen_region"]["height"])
        screen_layout.addRow("X坐标:", self.x_spin)
        screen_layout.addRow("Y坐标:", self.y_spin)
        screen_layout.addRow("宽度:", self.width_spin)
        screen_layout.addRow("高度:", self.height_spin)
        screen_tab.setLayout(screen_layout)

        tabs.addTab(api_tab, "API设置")
        tabs.addTab(danmaku_tab, "弹幕设置")
        tabs.addTab(screen_tab, "屏幕区域")

        layout.addWidget(tabs)

        button_layout = QHBoxLayout()
        save_button = QPushButton("保存")
        save_button.setMinimumHeight(40)
        save_button.setStyleSheet("""
            QPushButton {
                background: #2563eb;
                color: white;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #3b82f6;
            }
        """)
        save_button.clicked.connect(self.save_config)
        cancel_button = QPushButton("取消")
        cancel_button.setMinimumHeight(40)
        cancel_button.clicked.connect(self.close)
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)

        self.setLayout(layout)
        self.setStyleSheet("""
            QWidget {
                background: #f8fafc;
            }
            QTabWidget::pane {
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                background: white;
            }
            QTabBar::tab {
                background: #e2e8f0;
                padding: 10px 20px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #2563eb;
                color: white;
            }
            QLineEdit, QSpinBox, QComboBox {
                padding: 8px;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                background: white;
            }
        """)

    def save_config(self):
        self.config["api_type"] = self.api_type_combo.currentData()
        self.config["api_key"] = self.api_key_input.text()
        self.config["api_endpoint"] = self.api_endpoint_input.text()
        self.config["model"] = self.api_model_input.text()
        self.config["danmaku_area"] = self.area_combo.currentData()
        self.config["capture_interval"] = self.interval_spin.value()
        self.config["max_danmakus"] = self.max_danmakus_spin.value()
        self.config["danmaku_speed"] = self.speed_spin.value()
        self.config["font_size"] = self.font_size_spin.value()
        self.config["screen_region"] = {
            "x": self.x_spin.value(),
            "y": self.y_spin.value(),
            "width": self.width_spin.value(),
            "height": self.height_spin.value()
        }
        save_config(self.config)
        self.config_saved.emit(self.config)
        QMessageBox.information(self, "成功", "配置已保存！")
        self.close()
