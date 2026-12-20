import json
import os

import pika

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
QUEUE_NAME = "notifications"


def publish_event(event: dict):
    print(f"[API] Отправляем событие в RabbitMQ: {event}")
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE_NAME)
        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=json.dumps(event),
        )
        connection.close()
        print("[API] Событие отправлено в очередь")
    except Exception as e:
        print(f"[API] Не получилось отправить событие: {e}")
