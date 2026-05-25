
from PIL import ImageGrab
from typing import Optional, Tuple


class ScreenCapture:
    def __init__(self, region: Optional[dict] = None):
        self.region = region

    def capture(self) -> Optional[ImageGrab.Image]:
        try:
            if self.region:
                bbox = (
                    self.region["x"],
                    self.region["y"],
                    self.region["x"] + self.region["width"],
                    self.region["y"] + self.region["height"]
                )
                return ImageGrab.grab(bbox=bbox)
            else:
                return ImageGrab.grab()
        except Exception as e:
            print(f"屏幕捕获出错: {e}")
            return None

    def set_region(self, x: int, y: int, width: int, height: int):
        self.region = {
            "x": x, "y": y, "width": width, "height": height}

    def get_screen_size(self) -> Tuple[int, int]:
        try:
            screenshot = ImageGrab.grab()
            return screenshot.size
        except:
            return (1920, 1080)
