import asyncio
import json
import os

import aio_pika
import websockets

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
QUEUE_NAME = "notifications"
WEBSOCKET_PORT = 8000

clients = []


def make_notification(event: dict) -> str:
    if event["event"] == "lesson_created":
        return f"Создано новое занятие на {event['start_time']}"
    if event["event"] == "lesson_deleted":
        return f"Занятие на {event['start_time']} отменено"
    if event["event"] == "lesson_paid":
        if event["paid"]:
            return f"Ученик {event['student_id']} оплатил занятие {event['lesson_id']}"
        return f"Оплата ученика {event['student_id']} за занятие {event['lesson_id']} снята"
    return f"Неизвестное событие: {event}"


async def send_to_clients(text: str):
    print(f"[Notification] Отправляем уведомление {len(clients)} клиентам")
    for client in clients:
        try:
            await client.send(text)
        except Exception:
            print("[Notification] Не получилось отправить клиенту")


async def websocket_handler(websocket):
    clients.append(websocket)
    print(f"[Notification] Клиент подключился, всего клиентов: {len(clients)}")
    try:
        await websocket.wait_closed()
    finally:
        clients.remove(websocket)
        print(f"[Notification] Клиент отключился, всего клиентов: {len(clients)}")


async def connect_to_rabbitmq():
    while True:
        try:
            return await aio_pika.connect_robust(host=RABBITMQ_HOST)
        except aio_pika.exceptions.AMQPConnectionError:
            print("[Notification] RabbitMQ ещё не готов, пробуем снова через 3 секунды")
            await asyncio.sleep(3)


async def listen_rabbitmq():
    connection = await connect_to_rabbitmq()
    print("[Notification] Подключились к RabbitMQ")
    channel = await connection.channel()
    queue = await channel.declare_queue(QUEUE_NAME)

    async with queue.iterator() as messages:
        async for message in messages:
            async with message.process():
                event = json.loads(message.body)
                print(f"[Notification] Получено событие из RabbitMQ: {event}")
                text = make_notification(event)
                print(f"[Notification] Сформировано уведомление: {text}")
                await send_to_clients(text)


async def main():
    async with websockets.serve(websocket_handler, "", WEBSOCKET_PORT):
        print(f"WebSocket-сервер запущен на порту {WEBSOCKET_PORT}")
        await listen_rabbitmq()


if __name__ == "__main__":
    asyncio.run(main())
