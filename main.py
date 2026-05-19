import os
import sys
import time
import threading
from datetime import datetime
import uvicorn
from fastapi import FastAPI
import psutil
import requests
import flet as ft

# ==========================================
# 1. JARVIS BEYİN (FastAPI Sunucusu)
# ==========================================
app = FastAPI(title="JARVIS Core API")

@app.get("/jarvis/status")
def get_system_status():
    battery = psutil.sensors_battery()
    battery_percent = battery.percent if battery else "Bilinmiyor"
    is_plugged = battery.power_plugged if battery else "Bilinmiyor"
    
    cpu_usage = psutil.cpu_percent(interval=None) # .exe içinde donma yapmaması için interval=None
    ram_usage = psutil.virtual_memory().percent
    
    current_time = datetime.now().strftime("%H:%M:%S")
    current_date = datetime.now().strftime("%Y-%m-%d")

    return {
        "status": "Online",
        "system_info": {
            "time": current_time,
            "date": current_date,
            "battery_percent": battery_percent,
            "is_plugged": is_plugged,
            "cpu_usage": f"%{cpu_usage}",
            "ram_usage": f"%{ram_usage}"
        }
    }

def run_backend():
    # .exe içinde log karmaşası olmaması için log_level'ı 'error' yapıyoruz
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")

# ==========================================
# 2. JARVIS ARAYÜZ (Flet Arayüzü)
# ==========================================
def main_ui(page: ft.Page):
    page.title = "JARVIS OS - Windows"
    page.window_width = 380
    page.window_height = 480
    page.window_resizable = False
    page.theme_mode = ft.ThemeMode.DARK
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    
    # Şık bir JARVIS Tasarımı
    title = ft.Text("JARVIS SYSTEM", size=26, color=ft.colors.CYAN_ACCENT, weight=ft.FontWeight.BOLD)
    status_dot = ft.Text("● Çevrimdışı", color=ft.colors.RED, size=12)
    
    time_text = ft.Text("Saat: --:--:--", size=16, weight=ft.FontWeight.W_500)
    battery_text = ft.Text("Pil: Yükleniyor...", size=16)
    cpu_text = ft.Text("CPU Kullanımı: %0", size=16)
    ram_text = ft.Text("RAM Kullanımı: %0", size=16)
    
    page.add(
        ft.Container(
            content=ft.Column([
                title,
                status_dot,
                ft.Divider(color=ft.colors.CYAN_900),
                ft.Row([ft.Icon(ft.icons.ACCESS_TIME, color=ft.colors.CYAN), time_text], alignment=ft.MainAxisAlignment.START),
                ft.Row([ft.Icon(ft.icons.BATTERY_CHARGING_FULL, color=ft.colors.CYAN), battery_text], alignment=ft.MainAxisAlignment.START),
                ft.Row([ft.Icon(ft.icons.DEVELOPER_BOARD, color=ft.colors.CYAN), cpu_text], alignment=ft.MainAxisAlignment.START),
                ft.Row([ft.Icon(ft.icons.MEMORY, color=ft.colors.CYAN), ram_text], alignment=ft.MainAxisAlignment.START),
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=30,
            border_radius=15,
            border=ft.border.all(1, ft.colors.CYAN_700),
            gradient=ft.LinearGradient(
                begin=ft.alignment.top_left,
                end=ft.alignment.bottom_right,
                colors=[ft.colors.BLUE_GREY_900, ft.colors.BLACK]
            )
        )
    )

    def update_data():
        # Backend'in ayağa kalkması için kısa bir süre bekle
        time.sleep(1.5)
        while True:
            try:
                response = requests.get("http://127.0.0.1:8000/jarvis/status", timeout=1).json()
                info = response["system_info"]
                
                status_dot.value = "● Çevrimiçi (Core Aktif)"
                status_dot.color = ft.colors.GREEN_ACCENT
                
                time_text.value = f"Saat: {info['time']}"
                plugged_status = "Şarjda" if info['is_plugged'] == True else "Pilde"
                battery_text.value = f"Pil: %{info['battery_percent']} ({plugged_status})"
                cpu_text.value = f"CPU Kullanımı: {info['cpu_usage']}"
                ram_text.value = f"RAM Kullanımı: {info['ram_usage']}"
            except Exception:
                status_dot.value = "● Core Bağlantı Hatası"
                status_dot.color = ft.colors.RED
                
            try:
                page.update()
            except Exception:
                break # Pencere kapatıldıysa döngüden çık
            time.sleep(1)

    threading.Thread(target=update_data, daemon=True).start()

# ==========================================
# 3. BAŞLATICI (ENTRY POINT)
# ==========================================
if __name__ == "__main__":
    # Backend'i ayrı bir thread'de başlat
    threading.Thread(target=run_backend, daemon=True).start()
    
    # Flet arayüzünü başlat
    ft.app(target=main_ui)