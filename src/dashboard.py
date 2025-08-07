"""
Dashboard Module
Streamlit ile canlı ve geçmiş verilerin görselleştirilmesi.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
from datetime import datetime
import time

class Dashboard:
    def __init__(self, db_path='results.db'):
        self.db_path = db_path

    def get_tracking_data(self):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM tracking_data", conn)
        conn.close()
        if hasattr(self, 'selected_video'):
            df = df[df['video_id'] == self.selected_video]
        return df

    def get_density_data(self):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM density_data", conn)
        conn.close()
        if hasattr(self, 'selected_video'):
            df = df[df['video_id'] == self.selected_video]
        return df

    def get_region_analysis(self):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM region_analysis", conn)
        conn.close()
        if hasattr(self, 'selected_video'):
            df = df[df['video_id'] == self.selected_video]
        return df

    def run_dashboard(self):
        st.set_page_config(page_title="Gerçek Zamanlı Alan Analizi", layout="wide")
        st.title("Gerçek Zamanlı Alan Kullanım ve Yoğunluk Takibi")
        
        # Video seçimi
        all_density = self.get_density_data()
        if all_density.empty:
            st.info("Veri bulunamadı. Lütfen önce video işleyin.")
            return
        video_ids = all_density['video_id'].unique().tolist()
        selected_video = st.sidebar.selectbox("Video Seçin", video_ids)
        # Sidebar
        st.sidebar.header("Dashboard Kontrolleri")
        page = st.sidebar.selectbox("Sayfa Seçin", ["Genel Bakış", "Bölge Analizi", "Kişi Takibi", "Yoğunluk Grafikleri"])
        # Filtreli veri fonksiyonları
        self.selected_video = selected_video
        if page == "Genel Bakış":
            self.show_overview()
        elif page == "Bölge Analizi":
            self.show_region_analysis()
        elif page == "Kişi Takibi":
            self.show_person_tracking()
        elif page == "Yoğunluk Grafikleri":
            self.show_density_charts()

    def show_overview(self):
        st.header("Genel Bakış")
        
        # Son verileri al
        density_df = self.get_density_data()
        tracking_df = self.get_tracking_data()
        
        if density_df.empty or tracking_df.empty:
            st.info("Veri bulunamadı. Lütfen önce video işleyin.")
            return
        
        col1, col2, col3 = st.columns(3)
        with col1:
            total_frames = len(density_df['frame_no'].unique())
            st.metric("Toplam Frame", total_frames)
        with col2:
            total_persons = len(tracking_df['track_id'].unique())
            st.metric("Toplam Kişi", total_persons)
        with col3:
            max_density = density_df['person_count'].max()
            st.metric("Maksimum Yoğunluk", max_density)
        
        st.subheader("Zaman Serisinde Toplam Kişi Sayısı")
        st.caption("Her frame'de tespit edilen toplam kişi sayısının zaman içindeki değişimi. Bu grafik, alanın genel yoğunluğunun zamana göre nasıl değiştiğini gösterir.")
        total_persons_per_frame = density_df.groupby('frame_no')['person_count'].sum()
        fig = px.line(x=total_persons_per_frame.index, y=total_persons_per_frame.values, 
                     labels={'x': 'Frame Numarası', 'y': 'Toplam Kişi Sayısı'},
                     title="Frame Bazında Toplam Kişi Sayısı (Zaman Serisi)")
        st.plotly_chart(fig, use_container_width=True)
        # ROI dışında kalanlar için ek bilgi
        if -1 in density_df['region_id'].unique():
            st.info("'ROI Dışında' olarak gösterilen değerler, hiçbir çizili bölgeye girmeyen kişileri ifade eder.")

    def show_region_analysis(self):
        st.header("Bölge Analizi")
        
        region_df = self.get_region_analysis()
        density_df = self.get_density_data()
        
        if region_df.empty:
            st.info("Bölge analizi verisi bulunamadı.")
            return
        # Bölge bazında farklı kişi (unique) sayısı
        st.subheader("Bölge Bazında Farklı Kişi (Unique) Sayısı")
        st.caption("Her bölgeden geçen farklı kişi (unique track_id) sayısı. Bir kişi bir bölgede kaç frame görünürse görünsün sadece bir kez sayılır. 'ROI Dışında' olarak gösterilen değerler, hiçbir çizili bölgeye girmeyen kişileri ifade eder.")
        unique_persons_per_region = region_df.groupby('region_id')['track_id'].nunique().sort_index()
        region_labels = [f'ROI {i}' if i != -1 else 'ROI Dışında' for i in unique_persons_per_region.index]
        fig = px.bar(x=region_labels, y=unique_persons_per_region.values,
                    labels={'x': 'Bölge', 'y': 'Farklı Kişi (Unique) Sayısı'},
                    title="Bölge Bazında Farklı Kişi (Unique) Sayısı")
        st.plotly_chart(fig, use_container_width=True)
        # Bölge yoğunluk zaman serisi
        if not density_df.empty:
            st.subheader("Bölge Bazında Zaman Serisi Yoğunluk")
            st.caption("Her bölgedeki kişi sayısının zamana göre değişimi. 'ROI Dışında' olarak gösterilen değerler, hiçbir çizili bölgeye girmeyen kişileri ifade eder.")
            pivot_df = density_df.pivot(index='frame_no', columns='region_id', values='person_count').fillna(0)
            # Kolon isimlerini güncelle
            pivot_df.columns = [f'ROI {i}' if i != -1 else 'ROI Dışında' for i in pivot_df.columns]
            fig = go.Figure()
            for region_id in pivot_df.columns:
                fig.add_trace(go.Scatter(x=pivot_df.index, y=pivot_df[region_id], mode='lines', name=region_id))
            fig.update_layout(title="Bölge Bazında Kişi Sayısı Zaman Serisi",
                              xaxis_title="Frame Numarası", yaxis_title="Kişi Sayısı")
            st.plotly_chart(fig, use_container_width=True)

    def show_person_tracking(self):
        st.header("Kişi Takibi")
        
        tracking_df = self.get_tracking_data()
        
        if tracking_df.empty:
            st.info("Kişi takibi verisi bulunamadı.")
            return
        st.subheader("Kişi Hareket Analizi Tablosu")
        st.caption("Her kişi için ortalama ve standart sapma pozisyon, ilk ve son göründüğü frame ve toplam göründüğü frame sayısı.")
        person_movement = tracking_df.groupby('track_id').agg({
            'x': ['mean', 'std'],
            'y': ['mean', 'std'],
            'frame_no': ['min', 'max', 'count']
        }).round(2)
        st.dataframe(person_movement)

    def show_density_charts(self):
        st.header("Yoğunluk Grafikleri")
        
        density_df = self.get_density_data()
        
        if density_df.empty:
            st.info("Yoğunluk verisi bulunamadı.")
            return
        st.subheader("Frame ve Bölgeye Göre Yoğunluk Heatmap")
        st.caption("Her frame ve bölge için kişi sayısının yoğunluk haritası. 'ROI Dışında' olarak gösterilen değerler, hiçbir çizili bölgeye girmeyen kişileri ifade eder.")
        pivot_df = density_df.pivot(index='frame_no', columns='region_id', values='person_count').fillna(0)
        pivot_df.columns = [f'ROI {i}' if i != -1 else 'ROI Dışında' for i in pivot_df.columns]
        fig = px.imshow(pivot_df, title="Frame-Bölge Yoğunluk Heatmap",
                       labels={'x': 'Bölge', 'y': 'Frame Numarası', 'color': 'Kişi Sayısı'})
        st.plotly_chart(fig, use_container_width=True)
        st.subheader("Bölge Yoğunluk Dağılımı Histogramı")
        st.caption("Tüm bölgelerdeki kişi sayısının dağılımı. 'ROI Dışında' olarak gösterilen değerler, hiçbir çizili bölgeye girmeyen kişileri ifade eder.")
        fig = px.histogram(density_df, x='person_count', nbins=20,
                          title="Bölge Yoğunluk Dağılımı",
                          labels={'person_count': 'Kişi Sayısı'})
        st.plotly_chart(fig, use_container_width=True)

def main():
    dashboard = Dashboard()
    dashboard.run_dashboard()

if __name__ == "__main__":
    main()