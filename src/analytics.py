"""
Analytics Module
ROI (Polygon Region of Interest) ve centroid-based bölge analizi için temel yapı.
"""

import cv2
import numpy as np

class Analytics:
    def __init__(self, roi_polygons=None):
        # roi_polygons: [ [(x1,y1), (x2,y2), ...], ... ]
        self.roi_polygons = roi_polygons or []

    @staticmethod
    def get_centroid(bbox):
        x, y, w, h = bbox
        return (int(x + w/2), int(y + h/2))

    @staticmethod
    def is_point_in_polygon(point, polygon):
        contour = np.array(polygon, dtype=np.int32)
        return cv2.pointPolygonTest(contour, point, False) >= 0

    def analyze_regions(self, tracks):
        region_counts = {i: 0 for i in range(len(self.roi_polygons))}
        for track in tracks:
            centroid = self.get_centroid(track['bbox'])
            for i, polygon in enumerate(self.roi_polygons):
                if self.is_point_in_polygon(centroid, polygon):
                    region_counts[i] += 1
        return region_counts

    def draw_rois(self, frame):
        for polygon in self.roi_polygons:
            pts = np.array(polygon, np.int32).reshape((-1,1,2))
            cv2.polylines(frame, [pts], isClosed=True, color=(0,0,255), thickness=2)