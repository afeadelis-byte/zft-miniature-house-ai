
import os
import time
import requests
from pathlib import Path

API_KEY = os.environ["XAI_API_KEY"]
BASE_URL = "https://api.x.ai/v1"

# Membaca prompt miniatur rumah
prompt = Path("prompts/house_prompts.txt").read_text(
    encoding="utf-8"
)

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

# Meminta Grok membuat video vertikal 15 detik
response = requests.post(
    f"{BASE_URL}/videos/generations",
    headers=headers,
    json={
        "model": "grok-imagine-video-1.5-lite",
        "prompt": prompt,
        "duration": 15,
        "aspect_ratio": "9:16",
        "resolution": "480p",
    },
    timeout=60,
)
response.raise_for_status()

request_id = response.json()["request_id"]
print("Permintaan video terkirim:", request_id)

# Menunggu video selesai
video_url = None

for attempt in range(120):
    result = requests.get(
        f"{BASE_URL}/videos/{request_id}",
        headers=headers,
        timeout=60,
    )
    result.raise_for_status()
    data = result.json()

    if data["status"] == "done":
        video_url = data["video"]["url"]
        break

    if data["status"] == "failed":
        raise RuntimeError(f"Grok gagal membuat video: {data}")

    print("Video sedang dibuat...")
    time.sleep(5)

if not video_url:
    raise TimeoutError("Video belum selesai setelah 10 menit.")

# Mengunduh video
video = requests.get(video_url, timeout=180)
video.raise_for_status()

Path("output").mkdir(exist_ok=True)
Path("output/miniature_house.mp4").write_bytes(video.content)

print("BERHASIL: Video tersimpan di output/miniature_house.mp4")

