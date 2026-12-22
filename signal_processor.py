import numpy as np
from scipy.signal import butter, filtfilt, find_peaks
from config import (
    DEFAULT_FS,
    LOWCUT_HZ,
    HIGHCUT_HZ,
    FILTER_ORDER,
    MIN_RR_SEC,
    RR_BIN_SEC,
)


def filter_signal(raw_data: np.ndarray, fs: float, **kwargs) -> np.ndarray:
    """Полосовой фильтр Баттерворта (0.5–40 Гц) с нуль-фазовой фильтрацией."""
    data = np.asarray(raw_data, dtype=float)
    if data.size < 15:
        return data.copy()

    nyquist = 0.5 * fs
    low = LOWCUT_HZ / nyquist
    high = min(HIGHCUT_HZ / nyquist, 0.99)
    if not (0 < low < high < 1):
        return data.copy()

    b, a = butter(FILTER_ORDER, [low, high], btype="band")
    padlen = min(3 * max(len(a), len(b)), data.size - 1)
    if padlen <= 0:
        return data.copy()
    return filtfilt(b, a, data, padlen=padlen)


def detect_events(filtered_data: np.ndarray, fs: float, **kwargs) -> list:
    """Поиск индексов R-пиков на отфильтрованном сигнале ЭКГ."""
    data = np.asarray(filtered_data, dtype=float)
    if data.size == 0:
        return []

    min_distance = max(1, int(round(MIN_RR_SEC * fs)))
    max_val = float(np.max(data))
    height_threshold = max_val * 0.4 if max_val > 0 else None

    peaks, _ = find_peaks(data, distance=min_distance, height=height_threshold)
    return [int(p) for p in peaks]


def extract_features(filtered_data: np.ndarray, event_indices: list, fs: float) -> dict:
    """Расчет Mo, AMo (%) и индекса напряжения Баевского SI (у.е.) по RR-интервалам."""
    data = np.asarray(filtered_data, dtype=float)
    features = {
        "mean_amplitude": float(np.mean(data)) if data.size else 0.0,
        "std_amplitude": float(np.std(data)) if data.size else 0.0,
        "r_peaks_count": int(len(event_indices)),
        "Mo_sec": None,
        "AMo_percent": None,
        "SI": None,
    }

    if len(event_indices) < 3 or fs <= 0:
        return features

    peaks = np.asarray(event_indices, dtype=float)
    rr_sec = np.diff(peaks) / fs
    rr_sec = rr_sec[rr_sec > 0]
    if rr_sec.size < 2:
        return features

    delta_x = float(np.max(rr_sec) - np.min(rr_sec))
    bin_width = RR_BIN_SEC
    bins = np.arange(np.min(rr_sec), np.max(rr_sec) + bin_width, bin_width)
    if bins.size < 2:
        bins = np.array([np.min(rr_sec), np.max(rr_sec) + bin_width])

    counts, edges = np.histogram(rr_sec, bins=bins)
    max_idx = int(np.argmax(counts))
    mode_sec = float(0.5 * (edges[max_idx] + edges[max_idx + 1]))
    amo_percent = float((counts[max_idx] / rr_sec.size) * 100.0)

    if mode_sec > 0 and delta_x > 0:
        si = float(amo_percent / (2.0 * mode_sec * delta_x))
    else:
        si = None

    features.update(
        {
            "mean_hr_bpm": float(60.0 / np.mean(rr_sec)),
            "delta_x_sec": delta_x,
            "Mo_sec": mode_sec,
            "AMo_percent": amo_percent,
            "SI": si,
        }
    )
    return features


def process_biosignal(raw_signal_list: list, fs: float = DEFAULT_FS) -> dict:
    """Центральный конвейер обработки ЭКГ."""
    raw_np = np.asarray(raw_signal_list, dtype=float)
    filtered_np = filter_signal(raw_np, fs)
    events = detect_events(filtered_np, fs)
    features = extract_features(filtered_np, events, fs)
    return {
        "raw_signal": raw_np.tolist(),
        "filtered_signal": filtered_np.tolist(),
        "detected_events": events,
        "calculated_features": features,
    }