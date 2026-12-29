"""SmartVoyage 运行配置。系统环境变量优先于项目根目录的 .env。"""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


class Config:
    def __init__(self):
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        self.api_key = os.getenv("DASHSCOPE_API_KEY")
        self.model_name = os.getenv("MODEL_NAME", "qwen-plus")
        self.temperature = 0.1

        self.host = os.getenv("MYSQL_HOST", "localhost")
        self.user = os.getenv("MYSQL_USER", "smartvoyage")
        self.password = os.getenv("MYSQL_PASSWORD")
        self.database = os.getenv("MYSQL_DATABASE", "travel_rag")
        self.log_file = str(ROOT / "logs" / "app.log")

        self.intent = {
            "weather": "WeatherQueryAssistant",
            "flight": "TicketAssistant",
            "train": "TicketAssistant",
            "concert": "TicketAssistant",
            "order": "TicketAssistant",
            "car_rental": "TripAssistant",
            "tour_group": "TripAssistant",
            "insurance": "TripAssistant",
            "trip_order": "TripAssistant",
        }

        self.weather_source = os.getenv("WEATHER_SOURCE", "db")
        self.weather_api_key = os.getenv("QWEATHER_API_KEY")
        self.weather_api_host = os.getenv("QWEATHER_API_HOST", "")
        self.weather_base_url = f"https://{self.weather_api_host}/v7/weather/30d"
        self.weather_timezone = "Asia/Shanghai"
        self.weather_city_codes = {"北京": "101010100", "成都": "101270101"}
        self.weather_schedule_time = "01:00"

        self.milvus_host = os.getenv("MILVUS_HOST", "localhost")
        self.milvus_port = int(os.getenv("MILVUS_PORT", "19530"))
        self.tour_group_collection = os.getenv("TOUR_GROUP_COLLECTION", "tour_groups")
        self.embedding_url = f"{self.base_url}/embeddings"
        self.embedding_dim = 1024
