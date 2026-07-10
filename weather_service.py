"""
Weather Service for AD.CONNECT Bot
Fetches weather data, generates business tips, and sends alerts
"""

import requests
import json
from datetime import datetime, timedelta
from config import BLOCKLISTED_DOMAINS
import google.generativeai as genai
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

# Free Weather API - Open-Meteo (no API key needed)
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

class WeatherService:
    """Handles weather data, business tips, and alerts"""
    
    def __init__(self):
        self.cache = {}  # Cache weather data for 30 mins
    
    def get_weather(self, latitude: float = -17.8252, longitude: float = 31.0335, city_name: str = "Harare"):
        """
        Fetch weather data for a location (Zimbabwe by default)
        Uses free Open-Meteo API
        """
        try:
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,rain_sum,wind_speed_10m_max",
                "timezone": "Africa/Harare",
                "forecast_days": 7
            }
            
            response = requests.get(WEATHER_API_URL, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            current = data.get('current', {})
            daily = data.get('daily', {})
            
            return {
                'city': city_name,
                'latitude': latitude,
                'longitude': longitude,
                'current': {
                    'temperature': current.get('temperature_2m'),
                    'condition': self._decode_weather_code(current.get('weather_code')),
                    'wind_speed': current.get('wind_speed_10m'),
                    'humidity': current.get('relative_humidity_2m')
                },
                'forecast': {
                    'max_temp': daily.get('temperature_2m_max', [None])[0],
                    'min_temp': daily.get('temperature_2m_min', [None])[0],
                    'rain': daily.get('rain_sum', [None])[0],
                    'wind': daily.get('wind_speed_10m_max', [None])[0],
                    'condition': self._decode_weather_code(daily.get('weather_code', [0])[0])
                },
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            return {'error': str(e), 'city': city_name}
    
    def _decode_weather_code(self, code):
        """Decode WMO weather code to human-readable condition"""
        if code is None:
            return "Unknown"
        
        code = int(code)
        weather_codes = {
            0: "☀️ Clear",
            1: "🌤️ Mostly Clear",
            2: "⛅ Partly Cloudy",
            3: "☁️ Overcast",
            45: "🌫️ Foggy",
            48: "🌫️ Foggy with Frost",
            51: "🌧️ Light Drizzle",
            53: "🌧️ Moderate Drizzle",
            55: "🌧️ Heavy Drizzle",
            61: "🌧️ Light Rain",
            63: "🌧️ Moderate Rain",
            65: "⛈️ Heavy Rain",
            71: "❄️ Light Snow",
            73: "❄️ Moderate Snow",
            75: "❄️ Heavy Snow",
            80: "🌧️ Light Showers",
            81: "⛈️ Moderate Showers",
            82: "⛈️ Violent Showers",
            95: "⛈️ Thunderstorm",
            96: "⛈️ Thunderstorm with Hail",
            99: "⛈️ Thunderstorm with Hail"
        }
        return weather_codes.get(code, "🌤️ Variable")
    
    def generate_business_tip(self, weather_data: dict):
        """
        Generate business advice based on weather conditions
        Uses Gemini for creative, context-aware tips
        """
        if 'error' in weather_data:
            return "🌤️ No weather data available. Focus on online sales today!"
        
        try:
            model = genai.GenerativeModel("gemini-1.5-flash")
            
            current_condition = weather_data.get('current', {}).get('condition', 'Unknown')
            temp = weather_data.get('current', {}).get('temperature', 'N/A')
            rain = weather_data.get('forecast', {}).get('rain', 0)
            
            prompt = f"""You are a business advisor for African entrepreneurs.
Today's weather: {current_condition}, {temp}°C, Expected rain: {rain}mm

Give ONE short (1-2 sentences), practical business tip for traders/sellers based on this weather.
Include 1-2 relevant emojis. Examples:
- If rainy: suggest indoor activities, online sales, delivery services
- If hot: suggest cold drinks, hydration products, indoor delivery
- If sunny: suggest outdoor events, delivery services, photo-taking for ads

Make it encouraging and actionable!"""
            
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"💡 {self._fallback_business_tip(weather_data)}"
    
    def _fallback_business_tip(self, weather_data: dict):
        """Fallback business tip if Gemini fails"""
        condition = weather_data.get('current', {}).get('condition', '').lower()
        rain = weather_data.get('forecast', {}).get('rain', 0)
        
        if 'rain' in condition or rain > 5:
            return "🌧️ Rainy day? Perfect for online marketing, virtual meetings, and delivery services! Stay dry & productive!"
        elif 'clear' in condition or 'sunny' in condition:
            return "☀️ Beautiful day! Great for outdoor deliveries, photo shoots for your products, and outdoor events!"
        elif 'cloudy' in condition or 'overcast' in condition:
            return "⛅ Mild weather - good day for all activities! Mix indoor & outdoor sales. Stay visible!"
        else:
            return "🌤️ Check the forecast and plan your business accordingly. Flexibility is key!"
    
    def generate_morning_greeting(self, weather_data: dict, market_stats: dict = None):
        """
        Generate warm, encouraging morning message with weather & tips
        """
        if 'error' in weather_data:
            return "🌅 Good morning, AD.CONNECT traders! Ready to make it a great day?"
        
        temp = weather_data.get('current', {}).get('temperature', 'N/A')
        condition = weather_data.get('current', {}).get('condition', '🌤️ Pleasant')
        city = weather_data.get('city', 'Your city')
        
        time_now = datetime.now()
        greeting = "🌅" if time_now.hour < 9 else "☀️" if time_now.hour < 17 else "🌆"
        
        message = f"""{greeting} **GOOD MORNING, AD.CONNECT TRADERS!**

**Today's Weather in {city}:**
{condition} | {temp}°C

📊 **Market Brief:**
New sellers: {market_stats.get('new_sellers', 'Many') if market_stats else 'Many'}
Top product today: {market_stats.get('top_product', 'Various') if market_stats else 'Various'}
Active chats: {market_stats.get('active_chats', 'Busy') if market_stats else 'Busy'}

💡 **Today's Business Tip:**
{self.generate_business_tip(weather_data)}

🚀 **Let's go make sales today!**
Remember: @ads to post, @auto post my product to reach more buyers!"""
        
        return message
    
    def generate_weather_alert(self, weather_data: dict):
        """
        Generate emergency/caution alerts for extreme weather
        """
        if 'error' in weather_data:
            return None
        
        alerts = []
        
        condition = weather_data.get('current', {}).get('condition', '').lower()
        rain = weather_data.get('forecast', {}).get('rain', 0)
        wind = weather_data.get('forecast', {}).get('wind', 0)
        temp = weather_data.get('current', {}).get('temperature', 0)
        
        # Rain warning
        if rain > 20 or 'heavy rain' in condition or 'thunderstorm' in condition:
            alerts.append("⚠️ **Heavy Rain Alert**: Delivery services may be delayed. Consider covering products. Stay safe!")
        
        # Wind warning
        if wind > 40:
            alerts.append("⚠️ **Strong Wind Alert**: Secure outdoor displays. Be careful with deliveries. Safety first!")
        
        # Heat warning
        if temp > 35:
            alerts.append("🌡️ **Heat Alert**: Stay hydrated! Promote cold drinks & beverages. Warn customers about heat damage.")
        
        # Cold warning
        if temp < 5:
            alerts.append("❄️ **Cold Alert**: Promote warm products & services. Check on elderly customers & traders.")
        
        return "\n".join(alerts) if alerts else None
    
    def generate_evening_update(self, weather_data: dict, daily_stats: dict = None):
        """
        Generate evening recap with tomorrow's forecast
        """
        if 'error' in weather_data:
            return "🌆 Good evening! Wrap up and prepare for tomorrow!"
        
        tomorrow_temp_max = weather_data.get('forecast', {}).get('max_temp', 'N/A')
        tomorrow_condition = weather_data.get('forecast', {}).get('condition', '🌤️')
        
        message = f"""
🌆 **EVENING UPDATE**

**Tomorrow's Forecast:**
{tomorrow_condition}
High: {tomorrow_temp_max}°C

📈 **Today's Performance:**
Products posted: {daily_stats.get('products_posted', '?') if daily_stats else '?'}
Scams reported: {daily_stats.get('scams_reported', '0') if daily_stats else '0'}
Top seller: {daily_stats.get('top_seller', 'You!') if daily_stats else 'You!'}

🌙 Rest well! Tomorrow's another opportunity. Keep hustling! 💪
"""
        return message
    
    def get_multi_city_weather(self, cities: list):
        """
        Get weather for multiple cities (for cross-group promotion)
        cities = [
            {'name': 'Harare', 'lat': -17.8252, 'lon': 31.0335},
            {'name': 'Bulawayo', 'lat': -20.1500, 'lon': 28.5833}
        ]
        """
        results = {}
        for city in cities:
            results[city['name']] = self.get_weather(
                latitude=city['lat'],
                longitude=city['lon'],
                city_name=city['name']
            )
        return results

# Example usage
if __name__ == "__main__":
    service = WeatherService()
    
    # Get Harare weather
    weather = service.get_weather(city_name="Harare")
    print("Weather:", json.dumps(weather, indent=2))
    
    # Generate morning greeting
    greeting = service.generate_morning_greeting(weather, {'new_sellers': '12', 'top_product': 'Electronics'})
    print("\nMorning Greeting:")
    print(greeting)
    
    # Check for alerts
    alert = service.generate_weather_alert(weather)
    if alert:
        print("\nAlerts:")
        print(alert)
