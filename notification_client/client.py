import asyncio
from datetime import datetime

import websockets

URL = "ws://localhost:8001/"


async def main():
    while True:
        try:
            print(f"[Клиент] Подключаемся к {URL}")
            async with websockets.connect(URL) as websocket:
                print("[Клиент] Подключились, ждём уведомления...")
                while True:
                    text = await websocket.recv()
                    time = datetime.now().strftime("%H:%M:%S")
                    print(f"[Клиент] {time} Новое уведомление: {text}")
        except (OSError, websockets.exceptions.WebSocketException):
            print("[Клиент] Нет связи с сервисом уведомлений, пробуем снова через 3 секунды")
            await asyncio.sleep(3)


if __name__ == "__main__":
    asyncio.run(main())
