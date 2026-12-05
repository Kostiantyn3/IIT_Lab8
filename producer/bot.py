import json
import os
from datetime import datetime
import pika
import telebot

BOT_TOKEN = os.getenv("PRODUCER_TOKEN")
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = "coffee_orders"

bot = telebot.TeleBot(BOT_TOKEN)


def send_to_queue(payload: dict):
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=json.dumps(payload, ensure_ascii=False),
        properties=pika.BasicProperties(delivery_mode=2),
    )
    connection.close()


@bot.message_handler(commands=["start"])
def start_handler(message):
    bot.reply_to(
        message,
        "☕ Вітаємо у кав'ярні!\nНапишіть назву напою або страви, "
        "і я передам замовлення на кухню через RabbitMQ.",
    )


@bot.message_handler(func=lambda m: True)
def order_handler(message):
    username = message.from_user.username or message.from_user.first_name
    payload = {
        "user_id": message.from_user.id,
        "username": username,
        "order": message.text,
        "time": datetime.now().strftime("%H:%M:%S"),
    }
    send_to_queue(payload)
    print(f"[Producer] Відправлено в чергу: {payload}")
    bot.reply_to(
        message,
        f"🧾 Замовлення «{message.text}» прийнято та передано в чергу RabbitMQ!",
    )


if __name__ == "__main__":
    print("Бот-продюсер запущено...")
    bot.infinity_polling()
