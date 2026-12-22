from fastapi import FastAPI, UploadFile, File, HTTPException, Query
import uvicorn
from signal_processor import process_biosignal

app = FastAPI(
    title="Universal Bio-Signal Processing Server",
    description="REST API для фильтрации и анализа ЭКГ (вариант 20).",
)


@app.post("/analyze", summary="Обработать загруженный файл сигнала")
async def analyze_signal(
    file: UploadFile = File(..., description="Файл .txt или .csv с отсчетами сигнала"),
    fs: float = Query(250.0, description="Частота дискретизации сигнала в Гц"),
):
    if not file.filename or not file.filename.endswith((".txt", ".csv")):
        raise HTTPException(status_code=400, detail="Разрешены только .txt и .csv")

    try:
        contents = await file.read()
        lines = contents.decode("utf-8").strip().splitlines()
        raw_signal = [float(line.strip()) for line in lines if line.strip()]
        if not raw_signal:
            raise ValueError("Файл пуст или не содержит чисел")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Ошибка парсинга: {exc}")

    result = process_biosignal(raw_signal, fs=fs)
    return {"status": "success", "fs": fs, **result}


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)