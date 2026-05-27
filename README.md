# App Store Server

Це реалізація серверної частини на Python/Flask з трьома рівнями:
- Рівень доступу до даних (ORM + CSV)
- Бізнес-логіка
- Презентаційний рівень (Flask REST API / Swagger)

## Структура



## Strategy pattern: консоль vs Kafka

Додано реалізацію паттерну "Стратегія" у `output_strategies.py` і запусковий скрипт `run_output.py`.

- Щоб виводити в консоль (за замовчуванням): створіть копію `config.json.example` → `config.json` і встановіть

```json
{"output": "console"}
```

- Щоб переключитися на Kafka — змініть конфіг (без змін у коді):

```json
{
	"output": "kafka",
	"kafka": {"bootstrap_servers": "localhost:9092", "topic": "apps"}
}
```

Запуск локально (консоль):
```bash
python3 run_output.py --csv data/app_data.csv --limit 10
```

Запуск з Kafka (потрібен працюючий брокер):
```bash
# переконайтесь, що kafka доступна на localhost:9092
python3 run_output.py --csv data/app_data.csv
```

## Docker + Kafka інструкція (локально)

Один із простих способів підняти Kafka локально — використати `docker-compose`.

1) Запустіть Kafka та Zookeeper

```bash
docker compose -f docker-compose.kafka.yml up -d
```

2) Перевірте, що брокер слухає на `localhost:9092`.

3) Налаштуйте `config.json` як показано вище (output: "kafka").

4) Запустіть `run_output.py` — повідомлення будуть відправлені в вказаний topic.

Примітка: образи `bitnami/kafka` включають Zookeeper-інтеграцію. Для production-рішення розгляньте офіційні або Confluent образи та окремі налаштування безпеки.

```bash
cd /Users/yarynalevko/Desktop/doc
python3 -m pip install -r requirements.txt
```

## Генерація даних

```bash
python3 data_generator.py --output data/app_data.csv --rows 1200
```

## Запуск сервера

```bash
python3 app.py
```

API буде доступний за адресою `http://127.0.0.1:5000/`.
Swagger UI доступний на кореневому шляху `/`.

## Ендпоінти

- `GET /health` — перевірка живучості.
- `POST /apps/load` — завантаження даних із CSV у базу.
- `GET /apps` — перелік усіх додатків.
- `GET /apps/<app_id>` — деталі конкретного додатку.
