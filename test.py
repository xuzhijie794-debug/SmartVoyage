"""手动检查和风天气连接。直接执行本文件时才会发起外部请求。"""
import requests

from config import Config


if __name__ == "__main__":
    conf = Config()
    if not conf.weather_api_key or not conf.weather_api_host:
        raise SystemExit("请先配置 QWEATHER_API_HOST 和 QWEATHER_API_KEY")
    response = requests.get(
        f"https://{conf.weather_api_host}/v7/weather/3d",
        headers={"X-QW-Api-Key": conf.weather_api_key},
        params={"location": conf.weather_city_codes["成都"]},
        timeout=15,
    )
    print("HTTP", response.status_code)
    response.raise_for_status()
    print("预报天数", len(response.json().get("daily", [])))
