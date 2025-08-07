"""
Ana Pipeline Scripti
Video input → Detection → Tracking → Analytics → Database
Modüler yapı kullanılarak temel akış.
"""

import cv2
from video_input import VideoInput
from detection import Detector
from tracking import Tracker
from analytics import Analytics
from db import Database
import numpy as np
import os

# Video kaynağı (örnek: data/test1.mp4)
VIDEO_PATH = 'data/test2.mp4'
video_id = os.path.basename(VIDEO_PATH)

# Global değişkenler ROI çizimi için
roi_points = []
roi_polygons = []

def roi_mouse_callback(event, x, y, flags, param):
    global roi_points
    if event == cv2.EVENT_LBUTTONDOWN:
        roi_points.append((x, y))
        print(f"ROI noktası eklendi: ({x}, {y})")

# Modül başlatma
video = VideoInput(VIDEO_PATH)
detector = Detector()
tracker = Tracker()
analytics = Analytics()
db = Database('results.db')

def main():
    video.open()
    frame_num = 1
    
    # İlk frame'i al ve ROI çizimi yap
    first_frame = video.read_frame()
    if first_frame is not None:
        print("ROI çizimi başlıyor... Pipeline penceresi üzerinde çizim yapabilirsin.")
        print("Sol tık ile nokta ekle, Enter ile ROI'yi tamamla, n ile yeni ROI, q ile bitir")
        
        # Pipeline penceresini oluştur ve mouse callback'i bağla
        cv2.namedWindow('Pipeline')
        cv2.setMouseCallback('Pipeline', roi_mouse_callback)
        
        while True:
            # Frame'i kopyala ve üzerine çizim yap
            current_disp = first_frame.copy()
            
            # Mevcut noktaları çiz
            if len(roi_points) > 0:
                for i in range(len(roi_points)-1):
                    cv2.line(current_disp, roi_points[i], roi_points[i+1], (0,0,255), 2)
                for pt in roi_points:
                    cv2.circle(current_disp, pt, 3, (0,255,0), -1)
            
            # Önceki ROI'leri çiz
            for polygon in roi_polygons:
                if len(polygon) > 2:
                    pts = np.array(polygon, np.int32).reshape((-1,1,2))
                    cv2.polylines(current_disp, [pts], isClosed=True, color=(255,0,0), thickness=2)
            
            # Talimatları ekrana yaz
            cv2.putText(current_disp, "Sol tık: nokta ekle", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
            cv2.putText(current_disp, "Enter: ROI tamamla", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
            cv2.putText(current_disp, "n: yeni ROI", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
            cv2.putText(current_disp, "q: bitir", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
            
            cv2.imshow('Pipeline', current_disp)
            key = cv2.waitKey(100) & 0xFF
            
            if key == 13 and len(roi_points) > 2:  # Enter
                roi_polygons.append(roi_points.copy())
                roi_points.clear()
                print(f"ROI {len(roi_polygons)} tamamlandı!")
            elif key == ord('n') and len(roi_points) > 2:  # yeni ROI
                roi_polygons.append(roi_points.copy())
                roi_points.clear()
                print(f"ROI {len(roi_polygons)} tamamlandı, yeni ROI başlatılıyor...")
            elif key == ord('q'):
                if len(roi_points) > 2:
                    roi_polygons.append(roi_points.copy())
                    print(f"Son ROI {len(roi_polygons)} kaydedildi!")
                break
        
        # ROI'leri analytics modülüne aktar
        analytics.roi_polygons = roi_polygons
        print(f"Toplam {len(analytics.roi_polygons)} ROI çizildi!")
    
    # Video işleme döngüsü
    while True:
        frame = video.read_frame()
        if frame is None:
            break
        # Detection
        detections = detector.detect(frame)
        print(f"Frame {frame_num}: {len(detections)} tespit")
        # Tespit edilen kutuları mavi çiz
        for det in detections:
            x1, y1, w, h = det['bbox']
            cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), (255,0,0), 2)
        # Tracking
        tracks = tracker.update(detections, frame=frame)
        # Takip edilen kutuları yeşil ve ID ile çiz
        for t in tracks:
            x1, y1, w, h = t['bbox']
            track_id = t['id']
            cv2.rectangle(frame, (x1, y1), (x1+w, y1+h), (0,255,0), 2)
            cv2.putText(frame, f'ID {track_id}', (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
            # --- Tracking verisini kaydet ---
            db.insert_tracking(video_id, frame_num, t)
        # Analytics - ROI analizi
        region_counts = analytics.analyze_regions(tracks)
        # ROI'leri çiz
        analytics.draw_rois(frame)
        # ROI'ye girmeyen kişi sayısını bul
        roi_ids = list(region_counts.keys())
        tracks_in_roi = set()
        for t in tracks:
            centroid = analytics.get_centroid(t['bbox'])
            in_any_roi = False
            for region_id, polygon in enumerate(analytics.roi_polygons):
                if analytics.is_point_in_polygon(centroid, polygon):
                    db.insert_region(video_id, frame_num, t['id'], region_id)
                    in_any_roi = True
            if not in_any_roi:
                db.insert_region(video_id, frame_num, t['id'], -1)
                tracks_in_roi.add(t['id'])
        # ROI dışında kalan kişi sayısı
        count_outside = 0
        for t in tracks:
            centroid = analytics.get_centroid(t['bbox'])
            in_any_roi = False
            for polygon in analytics.roi_polygons:
                if analytics.is_point_in_polygon(centroid, polygon):
                    in_any_roi = True
            if not in_any_roi:
                count_outside += 1
        # Bölge sayılarını ekrana yaz
        y_offset = 30
        for region_id, count in region_counts.items():
            cv2.putText(frame, f'ROI {region_id}: {count} kişi', (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)
            y_offset += 25
            # --- Yoğunluk verisini kaydet ---
            db.insert_density(video_id, frame_num, region_id, count)
        # ROI dışında kalanlar için yoğunluk kaydı
        cv2.putText(frame, f'ROI Dışında: {count_outside} kişi', (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,128,255), 2)
        db.insert_density(video_id, frame_num, -1, count_outside)
        cv2.imshow('Pipeline', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        frame_num += 1
    video.release()
    db.close()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()