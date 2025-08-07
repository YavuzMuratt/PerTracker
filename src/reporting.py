"""
Reporting Module
Veritabanı istatistiklerini video_id bazında CSV olarak raporlar ve matplotlib ile görselleştirir.
"""

import sqlite3
import pandas as pd
import os
import matplotlib.pyplot as plt

REPORTS_DIR = 'reports'
os.makedirs(REPORTS_DIR, exist_ok=True)

DB_PATH = 'results.db'

def get_all_video_ids(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT DISTINCT video_id FROM density_data", conn)
    conn.close()
    return df['video_id'].tolist()

def export_region_unique_persons_csv(db_path=DB_PATH, video_id=None):
    conn = sqlite3.connect(db_path)
    query = "SELECT * FROM region_analysis"
    if video_id:
        query += f" WHERE video_id = '{video_id}'"
    region_df = pd.read_sql_query(query, conn)
    conn.close()
    if region_df.empty:
        print(f"Bölge analizi verisi yok. ({video_id})")
        return
    unique_persons_per_region = region_df.groupby('region_id')['track_id'].nunique().sort_index()
    df_out = unique_persons_per_region.reset_index()
    df_out.columns = ['region_id', 'unique_person_count']
    df_out['region_label'] = df_out['region_id'].apply(lambda i: f'ROI {i}' if i != -1 else 'ROI Dışında')
    suffix = f"_{video_id}" if video_id else ""
    csv_path = os.path.join(REPORTS_DIR, f'region_unique_persons{suffix}.csv')
    df_out.to_csv(csv_path, index=False)
    print(f"Bölge bazında unique kişi sayısı raporu: {csv_path}")
    return csv_path

def export_density_csv(db_path=DB_PATH, video_id=None):
    conn = sqlite3.connect(db_path)
    query = "SELECT * FROM density_data"
    if video_id:
        query += f" WHERE video_id = '{video_id}'"
    density_df = pd.read_sql_query(query, conn)
    conn.close()
    if density_df.empty:
        print(f"Yoğunluk verisi yok. ({video_id})")
        return
    suffix = f"_{video_id}" if video_id else ""
    csv_path = os.path.join(REPORTS_DIR, f'density_data{suffix}.csv')
    density_df.to_csv(csv_path, index=False)
    print(f"Frame-bölge yoğunluk raporu: {csv_path}")
    return csv_path

def export_person_tracking_csv(db_path=DB_PATH, video_id=None):
    conn = sqlite3.connect(db_path)
    query = "SELECT * FROM tracking_data"
    if video_id:
        query += f" WHERE video_id = '{video_id}'"
    tracking_df = pd.read_sql_query(query, conn)
    conn.close()
    if tracking_df.empty:
        print(f"Kişi takibi verisi yok. ({video_id})")
        return
    suffix = f"_{video_id}" if video_id else ""
    csv_path = os.path.join(REPORTS_DIR, f'person_tracking{suffix}.csv')
    tracking_df.to_csv(csv_path, index=False)
    print(f"Kişi takibi raporu: {csv_path}")
    return csv_path

def plot_csv(csv_path, kind='bar', x=None, y=None, title=None, xlabel=None, ylabel=None):
    df = pd.read_csv(csv_path)
    plt.figure(figsize=(10,6))
    if kind == 'bar':
        plt.bar(df[x], df[y])
    elif kind == 'line':
        plt.plot(df[x], df[y])
    elif kind == 'hist':
        plt.hist(df[y], bins=20)
    plt.title(title or csv_path)
    plt.xlabel(xlabel or x)
    plt.ylabel(ylabel or y)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    video_ids = get_all_video_ids()
    for vid in video_ids:
        region_csv = export_region_unique_persons_csv(video_id=vid)
        density_csv = export_density_csv(video_id=vid)
        person_csv = export_person_tracking_csv(video_id=vid)
        # Örnek görselleştirme
        if region_csv:
            plot_csv(region_csv, kind='bar', x='region_label', y='unique_person_count',
                     title=f'Bölge Bazında Farklı Kişi (Unique) Sayısı - {vid}', xlabel='Bölge', ylabel='Kişi Sayısı')
        if density_csv:
            df = pd.read_csv(density_csv)
            for region_id in df['region_id'].unique():
                region_df = df[df['region_id'] == region_id]
                label = f'ROI {region_id}' if region_id != -1 else 'ROI Dışında'
                plt.plot(region_df['frame_no'], region_df['person_count'], label=label)
            plt.title(f'Bölge Bazında Zaman Serisi Yoğunluk - {vid}')
            plt.xlabel('Frame Numarası')
            plt.ylabel('Kişi Sayısı')
            plt.legend()
            plt.tight_layout()
            plt.show()