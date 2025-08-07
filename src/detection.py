"""
Detection Module
YOLOv8 ile insan tespiti için güncellenmiş yapı.
"""

from ultralytics import YOLO
import numpy as np

class Detector:
    def __init__(self, model_path='model.pt'):
        self.model = YOLO(model_path)

    def detect(self, frame):
        results = self.model(frame, imgsz=640)
        detections = []
        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])
                if cls != 0:  # Sadece 'person'
                    continue
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf = float(box.conf[0])
                detections.append({'bbox': (x1, y1, x2 - x1, y2 - y1), 'conf': conf})
        return detections