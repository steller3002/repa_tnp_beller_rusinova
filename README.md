# Запуск всей системы в Docker

Все компоненты запускаются в отдельных контейнерах одной командой:

```powershell
docker compose up --build
```

Настройки (БД и JWT) хранятся в файле `.env` в корне проекта. Docker Compose
передаёт их сервисам через `env_file`, а `DB_HOST` заменяет на `db` —
имя контейнера базы данных.

| Контейнер | Назначение | Порт на компьютере |
|---|---|---|
| `db` | PostgreSQL | 5432 |
| `adminer` | Веб-интерфейс для БД | 8080 |
| `auth` | Регистрация и вход, создаёт таблицы при запуске | через nginx |
| `students` | Ученики | через nginx |
| `lessons` | Занятия (API Service) | через nginx |
| `invitations` | Приглашения ассистентов | через nginx |
| `lesson-statistics` | gRPC-сервис статистики | — |
| `rabbitmq` | Очередь сообщений | 5672, 15672 |
| `notifications` | Notification Service и WebSocket | 8001 |
| `nginx` | Единая точка входа для API | 80 |

Контейнеры обращаются друг к другу по имени сервиса (`db`, `rabbitmq`,
`lesson-statistics:50051`) внутри общей сети, которую создаёт Docker Compose.

Данные PostgreSQL хранятся в томе `pgdata` и не пропадают после
`docker compose down`. Чтобы удалить и данные, выполните `docker compose down -v`.

Порядок запуска: сначала `db` и `rabbitmq`, затем `auth` (создаёт таблицы
и роли при запуске), после него остальные API-сервисы.

# Статистика занятий через gRPC

`GET /lessons/statistics` возвращает количество занятий репетитора,
общую и среднюю длительность в минутах.

FastAPI получает занятия из БД и отправляет их длительности в отдельный
gRPC-сервис. Тот считает статистику и возвращает её в FastAPI.
Этапы обработки выводятся в консоль обоих сервисов.

## Запуск

```powershell
docker compose up --build -d nginx
docker compose logs -f lessons lesson-statistics
```

FastAPI и gRPC работают в отдельных контейнерах и процессах.
Отправьте `GET http://localhost/lessons/statistics` с заголовком
`Authorization: Bearer <токен из /auth/login>`.

Для двух занятий на 60 и 90 минут ответ будет:

```json
{"lesson_count": 2, "total_minutes": 150.0, "average_minutes": 75.0}
```

## Основные файлы

- `lesson_statistics_service/statistics.proto` — интерфейс gRPC.
- `lesson_statistics_service/main.py` — сервер и расчёт статистики.
- `lessons_service/routes.py` — HTTP-запрос и вызов gRPC.

Файлы `statistics_pb2.py` и `statistics_pb2_grpc.py` генерируются автоматически.
После изменения `.proto` выполните из корня проекта:

```powershell
python -m pip install grpcio-tools==1.85.3
python -m grpc_tools.protoc -I . --python_out=. --grpc_python_out=. lesson_statistics_service/statistics.proto
```

# Уведомления через RabbitMQ и WebSocket

Когда репетитор создаёт или удаляет занятие или отмечает оплату, сервис
занятий (API Service) отправляет событие в очередь `notifications` в RabbitMQ.
Сервис уведомлений (Notification Service) читает эту очередь, превращает
событие в текст уведомления и рассылает его по WebSocket всем подключённым
клиентам. Клиент выводит уведомления в консоль.

```
пользователь -> lessons (API) -> RabbitMQ -> notifications -> WebSocket -> клиент
```

Это три отдельных процесса: `lessons` и `notifications` запускаются в контейнерах,
клиент запускается на компьютере.

## Запуск

```powershell
docker compose up --build -d nginx
docker compose logs -f lessons notifications
```

В другом терминале запустите клиент:

```powershell
python -m pip install websockets==15.0.1
python notification_client/client.py
```

Отправьте `POST http://localhost/lessons` с заголовком
`Authorization: Bearer <токен из /auth/login>` и телом:

```json
{"start_time": "2026-12-05T10:00:00", "end_time": "2026-12-05T11:00:00"}
```

В консоли будет видно, как проходит запрос:

```
lessons        | [API] Получен запрос на создание занятия
lessons        | [API] Занятие ... сохранено в БД
lessons        | [API] Отправляем событие в RabbitMQ: {...}
lessons        | [API] Событие отправлено в очередь
lessons        | [API] Возвращаем ответ пользователю
notifications  | [Notification] Получено событие из RabbitMQ: {...}
notifications  | [Notification] Сформировано уведомление: Создано новое занятие на 2026-12-05T10:00:00
notifications  | [Notification] Отправляем уведомление 1 клиентам
```

А у клиента:

```
[Клиент] 12:00:00 Новое уведомление: Создано новое занятие на 2026-12-05T10:00:00
```

Уведомления также приходят при `DELETE /lessons/{id}` и
`PUT /lessons/{id}/students/{student_id}/paid`.

Веб-интерфейс RabbitMQ: http://localhost:15672 (логин и пароль `guest`).

## Основные файлы

- `lessons_service/events.py` — отправка события в RabbitMQ.
- `notification_service/main.py` — чтение очереди и WebSocket-сервер.
- `notification_client/client.py` — клиент, который получает уведомления.
