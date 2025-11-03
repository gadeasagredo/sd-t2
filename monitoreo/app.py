import pika
import json

def callback(ch, method, properties, body):
    data = json.loads(body)
    print(f"[monitoreo] Evento recibido: {data}")

def main():
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()
    channel.queue_declare(queue='notificaciones')

    channel.basic_consume(queue='notificaciones', on_message_callback=callback, auto_ack=True)
    print('[monitoreo] Esperando mensajes...')
    channel.start_consuming()

if __name__ == '__main__':
    main()
