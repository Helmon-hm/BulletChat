
import random
from PyQt6.QtWidgets import QWidget, QLabel
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QPoint, QTimer
from PyQt6.QtGui import QFont
from config import DANMAKU_COLORS


class DanmakuItem(QLabel):
    def __init__(self, text: str, color: str, parent=None):
        super().__init__(text, parent)
        self.color = color
        self.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 24px;
                font-weight: bold;
                background: transparent;
            }}
        """)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)


class DanmakuWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.danmakus = []
        self.danmaku_speed = 3
        self.font_size = 24
        self.max_danmakus = 10
        self.area = "full"
        self.tracks = []
        self.track_occupied = {}
        self.track_height = 40
        self.min_gap = 300
        self.init_ui()

    def init_ui(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        screen_geometry = self.screen().availableGeometry()
        self.setGeometry(screen_geometry)
        self.init_tracks()

    def init_tracks(self):
        height = self.height()
        if self.area == "upper_half":
            height = height // 2
        num_tracks = max(1, height // self.track_height)
        self.tracks = [{'y': i * self.track_height} for i in range(num_tracks)]
        self.track_occupied = {i: False for i in range(len(self.tracks))}

    def add_danmaku(self, text: str, color: str = None):
        if color is None:
            color = random.choice(DANMAKU_COLORS)
        if len(self.danmakus) >= self.max_danmakus:
            return
        danmaku = DanmakuItem(text, color, self)
        danmaku.setFont(QFont("Microsoft YaHei", self.font_size, QFont.Weight.Bold))
        danmaku.adjustSize()
        track_idx = self._find_available_track(danmaku)
        if track_idx is None:
            danmaku.deleteLater()
            return
        track = self.tracks[track_idx]
        self.track_occupied[track_idx] = True
        danmaku.track_idx = track_idx
        danmaku.move(self.width(), track['y'])
        danmaku.show()
        animation = QPropertyAnimation(danmaku, b"pos")
        anim_duration = max(2000, (self.width() + danmaku.width()) * 40 // self.danmaku_speed)
        animation.setDuration(anim_duration)
        animation.setStartValue(danmaku.pos())
        animation.setEndValue(QPoint(-danmaku.width() - 50, track['y']))
        animation.setEasingCurve(QEasingCurve.Type.Linear)
        animation.finished.connect(lambda: self._on_danmaku_finished(danmaku))
        animation.start()
        self.danmakus.append((danmaku, animation))

    def _find_available_track(self, incoming_danmaku):
        free = [idx for idx in range(len(self.tracks)) if not self.track_occupied[idx]]
        if free:
            return random.choice(free)
        recyclable = []
        for idx in range(len(self.tracks)):
            for danmaku, _ in self.danmakus:
                if getattr(danmaku, 'track_idx', -1) == idx:
                    right_edge = danmaku.x() + danmaku.width()
                    if right_edge < self.width() - self.min_gap:
                        recyclable.append(idx)
                    break
        if recyclable:
            chosen = random.choice(recyclable)
            self.track_occupied[chosen] = False
            return chosen
        return None

    def has_available_track(self):
        for idx in range(len(self.tracks)):
            if not self.track_occupied[idx]:
                return True
        for idx in range(len(self.tracks)):
            for danmaku, _ in self.danmakus:
                if getattr(danmaku, 'track_idx', -1) == idx:
                    if danmaku.x() + danmaku.width() < self.width() - self.min_gap:
                        return True
                    break
        return False

    def _on_danmaku_finished(self, danmaku):
        self.remove_danmaku(danmaku)

    def find_available_track(self):
        return None

    def remove_danmaku(self, danmaku):
        for i, (d, a) in enumerate(self.danmakus):
            if d == danmaku:
                track_idx = getattr(d, 'track_idx', -1)
                if track_idx >= 0 and track_idx < len(self.track_occupied):
                    self.track_occupied[track_idx] = False
                danmaku.deleteLater()
                self.danmakus.pop(i)
                break

    def set_danmaku_speed(self, speed: int):
        self.danmaku_speed = max(1, min(10, speed))

    def set_font_size(self, size: int):
        self.font_size = max(12, min(48, size))

    def set_max_danmakus(self, max_count: int):
        self.max_danmakus = max(1, min(50, max_count))

    def set_area(self, area: str):
        self.area = area
        self.init_tracks()

    def clear_all(self):
        for danmaku, animation in self.danmakus:
            animation.stop()
            danmaku.deleteLater()
        self.danmakus.clear()
        self.track_occupied = {i: False for i in range(len(self.tracks))}

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.init_tracks()
