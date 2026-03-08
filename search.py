import sys
from io import BytesIO
import requests
from PIL import Image
from dop_file import (geocode, get_coordinates, get_address,
                       haversine, format_distance, search_nearby)


if len(sys.argv) < 2:
    address_to_find = input("Введите адрес: ")
else:
    address_to_find = " ".join(sys.argv[1:])

toponym = geocode(address_to_find)

if not toponym:
    print("Адрес не найден!")
    sys.exit(1)

lon, lat = get_coordinates(toponym)
address = get_address(toponym)

pharmacy = search_nearby(lon, lat, "аптека")

if not pharmacy:
    print("Аптека не найдена!")
    sys.exit(1)

ph_lon, ph_lat = pharmacy["geometry"]["coordinates"]
ph_name = pharmacy["properties"].get("name", "Неизвестно")
ph_address = pharmacy["properties"].get("description", "Адрес не указан")

ph_hours = "Не указано"
meta = pharmacy["properties"].get("CompanyMetaData", {})
if meta:
    hours_list = meta.get("Hours", {}).get("Availabilities", [])
    if hours_list:
        h = hours_list[0]
        if "TwentyFourHours" in h and h["TwentyFourHours"]:
            ph_hours = "Круглосуточно"
        elif "Intervals" in h:
            intervals = []
            for interval in h["Intervals"]:
                fr = interval.get("from", "")
                to = interval.get("to", "")
                intervals.append(f"{fr}-{to}")
            ph_hours = ", ".join(intervals)

distance = haversine(lon, lat, ph_lon, ph_lat)

print(f"Название: {ph_name}")
print(f"Адрес: {ph_address}")
print(f"Время работы: {ph_hours}")
print(f"Расстояние: {format_distance(distance)}")
print(f"Координаты: {ph_lon}, {ph_lat}")

min_lon = min(lon, ph_lon)
max_lon = max(lon, ph_lon)
min_lat = min(lat, ph_lat)
max_lat = max(lat, ph_lat)

center_lon = (min_lon + max_lon) / 2
center_lat = (min_lat + max_lat) / 2

spn_lon = (max_lon - min_lon) * 1.5
spn_lat = (max_lat - min_lat) * 1.5
spn_lon = max(spn_lon, 0.005)
spn_lat = max(spn_lat, 0.005)

markers = f"{lon},{lat},pm2rdl~{ph_lon},{ph_lat},pm2bll"

map_params = {
    "ll": f"{center_lon},{center_lat}",
    "spn": f"{spn_lon},{spn_lat}",
    "pt": markers,
    "apikey": "f3a0fe3a-b07e-4840-a1da-06f18b2ddf13"
}

response = requests.get("https://static-maps.yandex.ru/v1", params=map_params)

if not response:
    print(f"Ошибка карты: {response.status_code}")
    sys.exit(1)

im = BytesIO(response.content)
opened_image = Image.open(im)
opened_image.show()