"""
Database Module
SQLite ile veri saklama işlemleri için temel yapı.
"""

import sqlite3
import json

class Database:
    def __init__(self, db_path='results.db'):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.create_tables()

    def create_tables(self):
        c = self.conn.cursor()
        # Ana tracking verisi
        c.execute('''CREATE TABLE IF NOT EXISTS tracking_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT,
            frame_no INTEGER,
            track_id INTEGER,
            x INTEGER,
            y INTEGER,
            w INTEGER,
            h INTEGER,
            confidence REAL,
            timestamp TEXT
        )''')
        # Bölge analizi verisi
        c.execute('''CREATE TABLE IF NOT EXISTS region_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT,
            frame_no INTEGER,
            track_id INTEGER,
            region_id INTEGER,
            timestamp TEXT
        )''')
        # Yoğunluk verisi
        c.execute('''CREATE TABLE IF NOT EXISTS density_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT,
            frame_no INTEGER,
            region_id INTEGER,
            person_count INTEGER,
            timestamp TEXT
        )''')
        self.conn.commit()

    def insert_tracking(self, video_id, frame_no, track):
        c = self.conn.cursor()
        x, y, w, h = track['bbox']
        c.execute('''INSERT INTO tracking_data (video_id, frame_no, track_id, x, y, w, h, confidence, timestamp)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (video_id, frame_no, track['id'], x, y, w, h, track.get('conf', 1.0), track.get('timestamp', '')))
        self.conn.commit()

    def insert_region(self, video_id, frame_no, track_id, region_id, timestamp=''):
        c = self.conn.cursor()
        c.execute('''INSERT INTO region_analysis (video_id, frame_no, track_id, region_id, timestamp)
                     VALUES (?, ?, ?, ?, ?)''',
                  (video_id, frame_no, track_id, region_id, timestamp))
        self.conn.commit()

    def insert_density(self, video_id, frame_no, region_id, person_count, timestamp=''):
        c = self.conn.cursor()
        c.execute('''INSERT INTO density_data (video_id, frame_no, region_id, person_count, timestamp)
                     VALUES (?, ?, ?, ?, ?)''',
                  (video_id, frame_no, region_id, person_count, timestamp))
        self.conn.commit()

    def close(self):
        self.conn.close()