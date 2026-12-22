# Biosignal Processor — Вариант 20 (ЭКГ)

REST API на FastAPI для фильтрации ЭКГ (полосовой фильтр Баттерворта 0.5–40 Гц), детекции R-пиков и расчета показателей Баевского (`Mo`, `AMo`, `SI`).

## Запуск
```bat
git checkout dev
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py