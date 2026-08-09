import customtkinter as ctk
import requests
import json
from datetime import datetime

# API ключ OpenWeatherMap
API_KEY = "f3dd81823f6aa93c46cdace9918d191d"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

class WeatherWidget(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Настройка окна
        self.title("Погода")
        self.geometry("400x500")
        self.resizable(False, False)
        
        # Настройка темы
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Основной фрейм
        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)
        
        # Заголовок
        self.title_label = ctk.CTkLabel(
            self.main_frame, 
            text="🌤️ Погода в мире", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.pack(pady=(20, 10))
        
        # Поле ввода города
        self.city_entry = ctk.CTkEntry(
            self.main_frame,
            placeholder_text="Введите название города",
            width=300,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.city_entry.pack(pady=10)
        self.city_entry.bind("<Return>", lambda e: self.get_weather())
        
        # Кнопка поиска
        self.search_button = ctk.CTkButton(
            self.main_frame,
            text="🔍 Найти",
            command=self.get_weather,
            width=300,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.search_button.pack(pady=10)
        
        # Фрейм для результатов
        self.result_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        self.result_frame.pack(pady=20, padx=10, fill="both", expand=True)
        
        # Город
        self.city_label = ctk.CTkLabel(
            self.result_frame,
            text="Город: --",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.city_label.pack(pady=5)
        
        # Температура
        self.temp_label = ctk.CTkLabel(
            self.result_frame,
            text="Температура: --°C",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        self.temp_label.pack(pady=5)
        
        # Описание погоды
        self.desc_label = ctk.CTkLabel(
            self.result_frame,
            text="Описание: --",
            font=ctk.CTkFont(size=14)
        )
        self.desc_label.pack(pady=5)
        
        # Влажность
        self.humidity_label = ctk.CTkLabel(
            self.result_frame,
            text="Влажность: --%",
            font=ctk.CTkFont(size=14)
        )
        self.humidity_label.pack(pady=5)
        
        # Ветер
        self.wind_label = ctk.CTkLabel(
            self.result_frame,
            text="Ветер: -- м/с",
            font=ctk.CTkFont(size=14)
        )
        self.wind_label.pack(pady=5)
        
        # Время обновления
        self.time_label = ctk.CTkLabel(
            self.result_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.time_label.pack(pady=10)
        
        # Статус бар
        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="orange"
        )
        self.status_label.pack(pady=5)
        
        # Сохраняем последний город для автообновления
        self.last_city = ""
        
        # Запускаем автообновление каждые 5 минут (300000 мс)
        self.after(300000, self.auto_update)
    
    def auto_update(self):
        """Автообновление погоды для последнего запрошенного города"""
        if self.last_city:
            self.city_entry.delete(0, 'end')
            self.city_entry.insert(0, self.last_city)
            self.get_weather(is_auto_update=True)
        # Планируем следующее обновление через 5 минут
        self.after(300000, self.auto_update)
    
    def get_weather(self, is_auto_update=False):
        city = self.city_entry.get().strip()
        
        if not city:
            if not is_auto_update:
                self.status_label.configure(text="⚠️ Введите название города", text_color="orange")
            return
        
        # Сохраняем город для автообновления
        self.last_city = city
        
        try:
            # Запрос к API
            params = {
                'q': city,
                'appid': API_KEY,
                'units': 'metric',
                'lang': 'ru'
            }
            
            response = requests.get(BASE_URL, params=params, timeout=10)
            data = response.json()
            
            if response.status_code == 200:
                # Обновление информации
                city_name = data['name']
                country = data['sys']['country']
                temp = round(data['main']['temp'])
                feels_like = round(data['main']['feels_like'])
                description = data['weather'][0]['description'].capitalize()
                humidity = data['main']['humidity']
                wind_speed = round(data['wind']['speed'], 1)
                
                # Обновление меток
                self.city_label.configure(text=f"📍 {city_name}, {country}")
                self.temp_label.configure(text=f"{temp}°C (ощущается как {feels_like}°C)")
                self.desc_label.configure(text=f"☁️ {description}")
                self.humidity_label.configure(text=f"💧 Влажность: {humidity}%")
                self.wind_label.configure(text=f"💨 Ветер: {wind_speed} м/с")
                
                current_time = datetime.now().strftime("%H:%M:%S")
                self.time_label.configure(text=f"Обновлено: {current_time}")
                self.status_label.configure(text="✅ Успешно!", text_color="green")
            else:
                error_msg = data.get('message', 'Ошибка при получении данных')
                self.status_label.configure(text=f"❌ Ошибка: {error_msg}", text_color="red")
                self.clear_results()
                
        except requests.exceptions.Timeout:
            self.status_label.configure(text="❌ Превышено время ожидания", text_color="red")
        except requests.exceptions.RequestException as e:
            self.status_label.configure(text=f"❌ Ошибка соединения: {str(e)}", text_color="red")
        except Exception as e:
            self.status_label.configure(text=f"❌ Ошибка: {str(e)}", text_color="red")
    
    def clear_results(self):
        self.city_label.configure(text="Город: --")
        self.temp_label.configure(text="Температура: --°C")
        self.desc_label.configure(text="Описание: --")
        self.humidity_label.configure(text="Влажность: --%")
        self.wind_label.configure(text="Ветер: -- м/с")
        self.time_label.configure(text="")

if __name__ == "__main__":
    app = WeatherWidget()
    app.mainloop()
