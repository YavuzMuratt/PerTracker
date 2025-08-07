"""
Tracking Module
DeepSORT ile kişi takibi için güncellenmiş yapı.
"""

from deep_sort_realtime.deepsort_tracker import DeepSort

class Tracker:
    def __init__(self):
        self.tracker = DeepSort(max_age=30)

    def update(self, detections, frame=None):
        # detections: [{'bbox': (x1, y1, w, h), 'conf': conf}, ...]
        ds_detections = []
        for det in detections:
            x1, y1, w, h = det['bbox']
            conf = det['conf']
            ds_detections.append(([x1, y1, w, h], conf, 'person'))
        tracks = self.tracker.update_tracks(ds_detections, frame=frame)
        results = []
        for track in tracks:
            if not track.is_confirmed():
                continue
            track_id = track.track_id
            ltrb = track.to_ltrb()
            x1, y1, x2, y2 = map(int, ltrb)
            results.append({'id': track_id, 'bbox': (x1, y1, x2 - x1, y2 - y1)})
        return results