
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QComboBox, QCheckBox, QGroupBox, QFormLayout, QLineEdit,
    QSpinBox, QTabWidget, QMessageBox, QScrollArea, QTextEdit,
    QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from config import (
    get_all_styles, get_style_prompt, DEFAULT_STYLE_PROMPTS,
    BUILTIN_STYLE_KEYS, API_TYPES, AREA_OPTIONS, load_config, save_config
)


class ControlPanel(QWidget):
    toggle_danmaku = pyqtSignal(bool)
    change_style = pyqtSignal(list)
    open_settings = pyqtSignal()
    minimize_to_tray = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.is_running = False
        self.style_checkboxes = {}
        self.init_ui()

    def closeEvent(self, event):
        event.ignore()
        self.minimize_to_tray.emit()

    def init_ui(self):
        self.setWindowTitle("游戏弹幕生成器")
        self.setFixedSize(420, 580)

        layout = QVBoxLayout()
        layout.setSpacing(15)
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
        control_layout.setSpacing(10)

        self.start_button = QPushButton("开始弹幕")
        self.start_button.setMinimumHeight(45)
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

        style_label = QLabel("弹幕风格（可多选）:")
        style_label.setStyleSheet("font-weight: bold; margin-top: 5px;")
        control_layout.addWidget(style_label)

        self.style_widget = QWidget()
        self.style_flow = QVBoxLayout()
        self.style_flow.setSpacing(4)
        self.style_flow.setContentsMargins(5, 0, 5, 0)
        self.style_widget.setLayout(self.style_flow)
        self._rebuild_style_checkboxes()
        control_layout.addWidget(self.style_widget)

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
            QCheckBox {
                font-size: 13px;
            }
        """)

    def _rebuild_style_checkboxes(self):
        for cb in self.style_checkboxes.values():
            cb.deleteLater()
        self.style_checkboxes.clear()
        while self.style_flow.count():
            item = self.style_flow.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        styles = get_all_styles(self.config)
        selected = self.config.get("danmaku_styles", ["humorous"])
        for key in sorted(styles.keys()):
            name = styles[key]
            cb = QCheckBox(name)
            cb.setChecked(key in selected)
            cb.stateChanged.connect(self._on_style_checkbox_changed)
            cb.style_key = key
            self.style_checkboxes[key] = cb
            self.style_flow.addWidget(cb)

    def _on_style_checkbox_changed(self):
        selected = []
        for key, cb in self.style_checkboxes.items():
            if cb.isChecked():
                selected.append(key)
        if len(selected) == 0:
            for key, cb in self.style_checkboxes.items():
                cb.setChecked(True)
            selected.append("humorous")
            return
        self.config["danmaku_styles"] = selected
        save_config(self.config)
        self.change_style.emit(selected)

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

    def update_danmaku_count(self, count: int):
        self.danmaku_count_label.setText(f"弹幕数量: {count}")

    def update_config(self, config: dict):
        self.config = config
        self._rebuild_style_checkboxes()


class StyleEditDialog(QWidget):
    saved = pyqtSignal(str, str, str)

    def __init__(self, style_key: str = "", style_name: str = "", style_prompt: str = "", is_builtin: bool = False):
        super().__init__()
        self.style_key = style_key
        self.is_builtin = is_builtin
        self.init_ui(style_name, style_prompt)

    def init_ui(self, style_name: str, style_prompt: str):
        self.setWindowTitle("编辑风格")
        self.setFixedSize(400, 420)
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        hint_text = "编辑内置风格" if self.is_builtin else "编辑自定义风格"
        if style_name:
            hint_text += f": {style_name}"
        hint_label = QLabel(hint_text)
        hint_label.setStyleSheet("font-size: 12px; color: #666;")
        layout.addWidget(hint_label)

        name_layout = QFormLayout()
        self.name_input = QLineEdit(style_name)
        name_layout.addRow("风格名称:", self.name_input)
        layout.addLayout(name_layout)

        prompt_label = QLabel("提示词:")
        prompt_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(prompt_label)
        self.prompt_input = QTextEdit()
        self.prompt_input.setPlainText(style_prompt)
        self.prompt_input.setMinimumHeight(200)
        layout.addWidget(self.prompt_input)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("保存")
        save_btn.setStyleSheet("""
            QPushButton {
                background: #2563eb; color: white; border-radius: 6px;
                padding: 8px 20px; font-weight: bold;
            }
            QPushButton:hover { background: #3b82f6; }
        """)
        save_btn.clicked.connect(self._save)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.close)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)
        self.setStyleSheet("background: #f8fafc;")

    def _save(self):
        name = self.name_input.text().strip()
        prompt = self.prompt_input.toPlainText().strip()
        if not name:
            QMessageBox.warning(self, "提示", "风格名称不能为空！")
            return
        if not prompt:
            QMessageBox.warning(self, "提示", "提示词不能为空！")
            return
        self.saved.emit(self.style_key, name, prompt)
        self.close()


class SettingsDialog(QWidget):
    config_saved = pyqtSignal(dict)

    def __init__(self, config: dict):
        super().__init__()
        self.config = config.copy()
        self._style_edit_dialog = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("设置")
        self.setFixedSize(480, 700)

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

        style_tab = QWidget()
        style_tab_layout = QVBoxLayout()
        style_tab_layout.setSpacing(8)

        self.style_list_widget = QWidget()
        self.style_list_layout = QVBoxLayout()
        self.style_list_layout.setSpacing(4)
        self.style_list_layout.setContentsMargins(0, 0, 0, 0)
        self.style_list_widget.setLayout(self.style_list_layout)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.style_list_widget)
        scroll.setStyleSheet("QScrollArea { border: 1px solid #e2e8f0; border-radius: 6px; background: white; }")
        style_tab_layout.addWidget(scroll)

        style_btn_layout = QHBoxLayout()
        add_btn = QPushButton("添加风格")
        add_btn.setStyleSheet("background: #16a34a; color: white; border-radius: 6px; padding: 8px; font-weight: bold;")
        add_btn.clicked.connect(self._add_style)
        style_btn_layout.addWidget(add_btn)
        style_tab_layout.addLayout(style_btn_layout)
        style_tab.setLayout(style_tab_layout)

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
        tabs.addTab(style_tab, "风格管理")
        tabs.addTab(screen_tab, "屏幕区域")

        layout.addWidget(tabs)

        button_layout = QHBoxLayout()
        save_button = QPushButton("保存所有设置")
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
                padding: 10px 16px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #2563eb;
                color: white;
            }
            QLineEdit, QSpinBox, QComboBox, QTextEdit {
                padding: 8px;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                background: white;
            }
        """)

        self._rebuild_style_list()

    def _rebuild_style_list(self):
        while self.style_list_layout.count():
            item = self.style_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        styles = get_all_styles(self.config)
        custom_styles = self.config.get("custom_styles", {})

        for key in sorted(styles.keys()):
            name = styles[key]
            is_builtin = key in BUILTIN_STYLE_KEYS
            prompt = get_style_prompt(self.config, key)

            row = QWidget()
            row_layout = QHBoxLayout()
            row_layout.setContentsMargins(8, 4, 8, 4)
            row_layout.setSpacing(8)

            badge = "内置" if is_builtin else "自定义"
            badge_color = "#2563eb" if is_builtin else "#16a34a"
            info_label = QLabel(f"{name}")
            info_label.setStyleSheet(f"font-size: 13px; font-weight: bold;")
            badge_label = QLabel(badge)
            badge_label.setStyleSheet(f"""
                background: {badge_color}; color: white; font-size: 11px;
                border-radius: 4px; padding: 2px 6px;
            """)
            row_layout.addWidget(info_label)
            row_layout.addWidget(badge_label)
            row_layout.addStretch()

            edit_btn = QPushButton("编辑")
            edit_btn.setFixedWidth(50)
            edit_btn.setStyleSheet("background: #2563eb; color: white; border-radius: 4px; padding: 4px; font-size: 12px;")
            edit_btn.clicked.connect(lambda checked, k=key, n=name, p=prompt, b=is_builtin: self._edit_style(k, n, p, b))
            row_layout.addWidget(edit_btn)

            if not is_builtin:
                del_btn = QPushButton("删除")
                del_btn.setFixedWidth(50)
                del_btn.setStyleSheet("background: #ef4444; color: white; border-radius: 4px; padding: 4px; font-size: 12px;")
                del_btn.clicked.connect(lambda checked, k=key: self._delete_style(k))
                row_layout.addWidget(del_btn)

            row.setLayout(row_layout)
            self.style_list_layout.addWidget(row)

    def _add_style(self):
        dialog = StyleEditDialog(style_key="", style_name="", style_prompt="")
        dialog.saved.connect(self._on_style_added)
        dialog.show()
        self._style_edit_dialog = dialog

    def _edit_style(self, style_key, style_name, style_prompt, is_builtin):
        dialog = StyleEditDialog(style_key, style_name, style_prompt, is_builtin)
        dialog.saved.connect(self._on_style_edited)
        dialog.show()
        self._style_edit_dialog = dialog

    def _on_style_added(self, style_key, name, prompt):
        import uuid
        new_key = f"custom_{uuid.uuid4().hex[:8]}"
        custom_styles = self.config.get("custom_styles", {})
        custom_styles[new_key] = {"name": name, "prompt": prompt}
        self.config["custom_styles"] = custom_styles
        current_selected = self.config.setdefault("danmaku_styles", ["humorous"])
        if new_key not in current_selected:
            current_selected.append(new_key)
        self._rebuild_style_list()

    def _on_style_edited(self, style_key, name, prompt):
        if style_key in BUILTIN_STYLE_KEYS:
            custom_styles = self.config.get("custom_styles", {})
            style_name = DEFAULT_STYLE_PROMPTS.get(style_key, {})
            custom_styles[style_key] = {"name": name if name else "自定义内置", "prompt": prompt}
            self.config["custom_styles"] = custom_styles
        else:
            custom_styles = self.config.get("custom_styles", {})
            if style_key in custom_styles:
                custom_styles[style_key]["name"] = name
                custom_styles[style_key]["prompt"] = prompt
                self.config["custom_styles"] = custom_styles
        self._rebuild_style_list()

    def _delete_style(self, style_key):
        reply = QMessageBox.question(self, "确认删除", f"确定要删除这个自定义风格吗？",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply != QMessageBox.StandardButton.Yes:
            return
        custom_styles = self.config.get("custom_styles", {})
        if style_key in custom_styles:
            del custom_styles[style_key]
        self.config["custom_styles"] = custom_styles
        selected = self.config.get("danmaku_styles", [])
        if style_key in selected:
            selected.remove(style_key)
            if not selected:
                selected = ["humorous"]
            self.config["danmaku_styles"] = selected
        self._rebuild_style_list()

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
