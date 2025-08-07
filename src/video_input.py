"""
Video Input Module
RTSP veya video dosyasından görüntü akışı almak için temel yapı.
"""

import cv2

class VideoInput:
    def __init__(self, source):
        self.source = source
        self.cap = None

    def open(self):
        self.cap = cv2.VideoCapture(self.source)
        if not self.cap.isOpened():
            raise ValueError(f"Kaynak açılamadı: {self.source}")

    def read_frame(self):
        if self.cap is None:
            raise RuntimeError("Video kaynağı açık değil.")
        ret, frame = self.cap.read()
        if not ret:
            return None
        return frame

    def release(self):
        if self.cap:
            self.cap.release()