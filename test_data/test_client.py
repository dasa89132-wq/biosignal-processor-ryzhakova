import requests
import matplotlib.pyplot as plt

URL = "http://127.0.0.1:8000/analyze"
FS = 250.0

with open("test_data/raw_signal.txt", "rb") as f:
    resp = requests.post(URL, params={"fs": FS}, files={"file": ("raw_signal.txt", f, "text/plain")})

resp.raise_for_status()
data = resp.json()

print("Status:", data["status"])
print("Features:", data["calculated_features"])
print("R-peaks count:", len(data["detected_events"]))

raw = data["raw_signal"]
filtered = data["filtered_signal"]
peaks = data["detected_events"]

fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
axes[0].plot(raw, label="Исходный сигнал")
axes[0].set_title("Raw ECG")
axes[0].legend()

axes[1].plot(filtered, label="Фильтрованный сигнал (0.5–40 Гц)")
axes[1].scatter(peaks, [filtered[i] for i in peaks], color="red", zorder=5, label="R-пики")
axes[1].set_title("Filtered ECG + R-peaks")
axes[1].legend()

plt.tight_layout()
plt.savefig("test_data/ecg_result.png", dpi=150)
plt.show()