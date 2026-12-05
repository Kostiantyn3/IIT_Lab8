import json
import os
import time
import pika
import telebot

BOT_TOKEN = os.getenv("CONSUMER_TOKEN")
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = "coffee_orders"

bot = telebot.TeleBot(BOT_TOKEN)
order_counter = 0


def connect_rabbitmq():
    while True:
        try:
            return pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST)
            )
        except pika.exceptions.AMQPConnectionError:
            print("Очікування запуску RabbitMQ (повтор через 3 сек)...")
            time.sleep(3)


def callback(ch, method, properties, body):
    global order_counter
    order_counter += 1
    data = json.loads(body.decode("utf-8"))
    print(f"[Consumer] Готуємо замовлення #{order_counter}: {data}")

    time.sleep(5)

    reply = (
        f"✅ Замовлення #{order_counter} готове!\n"
        f"Клієнт: @{data['username']} (ID: {data['user_id']})\n"
        f"Позиція: {data['order']}\n"
        f"Прийнято о: {data['time']}"
    )
    bot.send_message(data["user_id"], reply)
    ch.basic_ack(delivery_tag=method.delivery_tag)
    print(f"[Consumer] Замовлення #{order_counter} видано (ACK відправлено).")


if __name__ == "__main__":
    connection = connect_rabbitmq()
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
    print("Бот-консюмер підключився до RabbitMQ і чекає замовлень...")
    channel.start_consuming()
