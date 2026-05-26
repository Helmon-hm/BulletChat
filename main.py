
import sys
import threading
import time
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
import random
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QTimer
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor
from config import load_config, save_config
from llm_client import LLMClient
from screen_capture import ScreenCapture
from danmaku_window import DanmakuWindow
from control_panel import ControlPanel, SettingsDialog


class DanmakuWorker(QObject):
    danmakus_ready = pyqtSignal(list)
    error_occurred = pyqtSignal(str)

    def __init__(self, llm_client: LLMClient, screen_capture: ScreenCapture, config: dict):
        super().__init__()
        self.llm_client = llm_client
        self.screen_capture = screen_capture
        self.config = config
        self.styles = config.get("danmaku_styles", ["humorous"])
        self.is_running = False
        self.thread = None

    def start(self):
        if self.is_running:
            return
        self.is_running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.is_running = False

    def set_styles(self, styles: list):
        self.styles = styles

    def _run_loop(self):
        while self.is_running:
            try:
                screenshot = self.screen_capture.capture()
                if screenshot:
                    danmakus = self.llm_client.generate_danmakus(
                        screenshot, self.styles
                    )
                    if danmakus:
                        self.danmakus_ready.emit(danmakus)
            except Exception as e:
                self.error_occurred.emit(str(e))
            time.sleep(self.config["capture_interval"] / 1000)


class MainApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

        self.config = load_config()

        self.llm_client = LLMClient(
            self.config["api_key"],
            self.config["api_endpoint"],
            self.config.get("model", "gpt-4-vision-preview"),
            self.config.get("api_type", "openai_chat")
        )
        self.llm_client.config = self.config

        self.screen_capture = ScreenCapture(self.config["screen_region"])

        self.danmaku_window = DanmakuWindow()
        self.danmaku_window.set_danmaku_speed(self.config["danmaku_speed"])
        self.danmaku_window.set_font_size(self.config["font_size"])
        self.danmaku_window.set_max_danmakus(self.config["max_danmakus"])
        self.danmaku_window.set_area(self.config.get("danmaku_area", "full"))
        self.danmaku_window.hide()

        self.control_panel = ControlPanel()
        self.control_panel.toggle_danmaku.connect(self.toggle_danmaku)
        self.control_panel.change_style.connect(self.change_style)
        self.control_panel.open_settings.connect(self.open_settings)
        self.control_panel.minimize_to_tray.connect(self.minimize_to_tray)

        self.settings_dialog = None
        self.danmaku_queue = []

        self.danmaku_timer = QTimer(self.app)
        self.danmaku_timer.timeout.connect(self._process_danmaku_queue)
        self.danmaku_timer.setInterval(random.randint(500, 1500))

        self.worker = DanmakuWorker(self.llm_client, self.screen_capture, self.config)
        self.worker.danmakus_ready.connect(self.on_danmakus_ready)
        self.worker.error_occurred.connect(self.on_error)

        self.setup_tray()

        self.control_panel.show()

    def _create_tray_icon(self):
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor(0, 0, 0, 0))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#7c3aed"))
        painter.setPen(QColor("#2563eb"))
        painter.drawRoundedRect(2, 2, 28, 28, 6, 6)
        painter.setPen(QColor("white"))
        font = painter.font()
        font.setPixelSize(16)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "D")
        painter.end()
        return QIcon(pixmap)

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self.app)
        self.tray_icon.setIcon(self._create_tray_icon())

        menu = QMenu()

        show_action = menu.addAction("显示面板")
        show_action.triggered.connect(self.show_control_panel)

        toggle_action = menu.addAction("开始/停止弹幕")
        toggle_action.triggered.connect(self.toggle_danmaku_from_tray)

        quit_action = menu.addAction("退出")
        quit_action.triggered.connect(self.quit_app)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.setToolTip("游戏弹幕生成器")
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_control_panel()

    def show_control_panel(self):
        self.control_panel.show()
        self.control_panel.raise_()
        self.control_panel.activateWindow()

    def toggle_danmaku_from_tray(self):
        self.control_panel.toggle_start()

    def toggle_danmaku(self, enabled: bool):
        if enabled:
            self.danmaku_window.show()
            self.worker.start()
        else:
            self.worker.stop()
            self.danmaku_timer.stop()
            self.danmaku_queue.clear()
            self.danmaku_window.hide()
            self.danmaku_window.clear_all()
        self.control_panel.update_danmaku_count(len(self.danmaku_window.danmakus))

    def change_style(self, styles: list):
        self.worker.set_styles(styles)

    def on_danmakus_ready(self, danmakus: list):
        self.danmaku_queue.extend(danmakus)
        if not self.danmaku_timer.isActive():
            self.danmaku_timer.start()

    def _process_danmaku_queue(self):
        if self.danmaku_queue:
            if not self.danmaku_window.has_available_track():
                self.danmaku_timer.setInterval(random.randint(800, 2000))
                return
            text = self.danmaku_queue.pop(0)
            self.danmaku_window.add_danmaku(text)
            self.control_panel.update_danmaku_count(len(self.danmaku_window.danmakus))
            if self.danmaku_queue:
                self.danmaku_timer.setInterval(random.randint(2000, 5000))
            else:
                self.danmaku_timer.stop()
        else:
            self.danmaku_timer.stop()

    def on_error(self, error_msg: str):
        print(f"Error: {error_msg}")

    def open_settings(self):
        if not self.settings_dialog:
            self.settings_dialog = SettingsDialog(self.config)
            self.settings_dialog.config_saved.connect(self.on_config_saved)
        self.settings_dialog.show()
        self.settings_dialog.raise_()
        self.settings_dialog.activateWindow()

    def on_config_saved(self, config: dict):
        self.config = config
        self.llm_client = LLMClient(
            config["api_key"],
            config["api_endpoint"],
            config.get("model", "gpt-4-vision-preview"),
            config.get("api_type", "openai_chat")
        )
        self.llm_client.config = self.config
        self.worker.llm_client = self.llm_client
        self.worker.config = config
        self.worker.styles = config.get("danmaku_styles", ["humorous"])
        self.screen_capture.set_region(
            config["screen_region"]["x"],
            config["screen_region"]["y"],
            config["screen_region"]["width"],
            config["screen_region"]["height"]
        )
        self.danmaku_window.set_danmaku_speed(config["danmaku_speed"])
        self.danmaku_window.set_font_size(config["font_size"])
        self.danmaku_window.set_max_danmakus(config["max_danmakus"])
        self.danmaku_window.set_area(config.get("danmaku_area", "full"))
        self.control_panel.update_config(config)

    def minimize_to_tray(self):
        self.control_panel.hide()

    def quit_app(self):
        self.worker.stop()
        self.app.quit()

    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    app = MainApp()
    app.run()
