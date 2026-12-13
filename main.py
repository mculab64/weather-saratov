import json
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.network.urlrequest import UrlRequest

LATITUDE = 51.533
LONGITUDE = 46.034
TIMEZONE = "Europe/Saratov"
PRESSURE_JUMP_THRESHOLD = 3.0
KP_THRESHOLD = 4.0
HPA_TO_MMHG = 0.75006


class WeatherRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=12, **kwargs)
        self.period = 3
        self.risk_label = Label(text="Загрузка...", font_size=18, bold=True)
        self.rec_label = Label(text="", font_size=13)
        btn = Button(text="Переключить период (3/7 дней)", size_hint_y=0.15)
        btn.bind(on_press=self.toggle_period)
        self.add_widget(Label(text="Метеориск — Саратов", font_size=20, bold=True))
        self.add_widget(btn)
        self.add_widget(self.risk_label)
        self.add_widget(self.rec_label)
        self.refresh()

    def toggle_period(self, instance):
        self.period = 7 if self.period == 3 else 3
        self.refresh()

    def refresh(self):
        self.risk_label.text = "⏳ Загрузка..."
        days_back = 1 if self.period == 3 else 3
        days_forward = self.period - days_back
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={LATITUDE}"
            f"&longitude={LONGITUDE}&daily=surface_pressure_mean"
            f"&timezone={TIMEZONE}&past_days={days_back}&forecast_days={days_forward}"
        )
        UrlRequest(url, on_success=self.on_weather, on_error=self.on_error, timeout=15)

    def on_weather(self, req, result):
        press = result["daily"]["surface_pressure_mean"]
        n = len(press)
        mmhg = [p * HPA_TO_MMHG for p in press]
        delta = mmhg[-1] - mmhg[-2] if n >= 2 else 0.0

        # Запрос Kp (упрощённо: при ошибке не блокируем)
        def on_kp(req, res):
            kp = float(res[-1].get("kp_index", 0)) if res else None
            self._render(delta, kp)

        UrlRequest(
            "https://services.swpc.noaa.gov/json/planetary_k_index_1m.json",
            on_success=on_kp,
            on_error=lambda *a: self._render(delta, None),
            timeout=10,
        )

    def _render(self, delta, kp):
        risk = 0
        if abs(delta) >= PRESSURE_JUMP_THRESHOLD:
            risk += 2
        if kp is not None and kp >= KP_THRESHOLD:
            risk += 1

        kp_str = f"Kp={kp}" if kp is not None else "Kp=н/д"
        if risk >= 2:
            self.risk_label.text = f"🚨 ВЫСОКИЙ РИСК\nΔP={delta:+.1f} мм | {kp_str}"
            self.rec_label.text = "• Спать до 23:00.\n• Вода и Цитрамон рядом.\n• Утром вода до кофе."
        elif risk == 1:
            self.risk_label.text = f"⚠️ СРЕДНИЙ РИСК\nΔP={delta:+.1f} мм | {kp_str}"
            self.rec_label.text = "• Не забывайте пить воду.\n• Лечь до 23:30."
        else:
            self.risk_label.text = f"✅ НИЗКИЙ РИСК\nΔP={delta:+.1f} мм | {kp_str}"
            self.rec_label.text = "• Обычный режим."

    def on_error(self, req, error):
        self.risk_label.text = "❌ Ошибка сети"
        self.rec_label.text = str(error)


class WeatherApp(App):
    def build(self):
        return WeatherRoot()


if __name__ == "__main__":
    WeatherApp().run()