# ML Hackathon: Telecom Data & AI (МТС)

Учебная практика: ML Engineer — Predictive Network Degradation & Root Cause.

## Данные
Shanghai Telecom Six-Months Dataset (открытый).

## Структура
- src/load_data.py — загрузка и очистка xlsx → parquet.
- notebooks/01_eda.ipynb — разведочный анализ.
- notebooks/02_session.ipynb — задача 01: длительность сессии + следующая башня.
- notebooks/03_tower_load.ipynb — задача 02: загрузка вышек.
- notebooks/04_clustering.ipynb — задача 03: кластеризация пользователей.
- notebooks/04_anomaly_detection.ipynb — задача 04: аномалии в передвижениях.
- notebooks/05_tower_outage.ipynb — задача 05: деградация и простои вышек.

## Запуск
pip install -r requirements.txt
python src/load_data.py
jupyter notebook

## Результаты
outputs/metrics_*.json.
