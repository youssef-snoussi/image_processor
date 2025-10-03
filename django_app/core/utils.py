import pika, json, time
from django.conf import settings
from .models import Task


def publish_message(queue_name: str, message: dict, task_type: str):
    # Save to DB first
    task = Task.objects.create(
        task_type=task_type,
        payload=message,
        status="pending"
    )

    # Add task_id to message
    message["task_id"] = task.task_id

    retries = 3
    for attempt in range(retries):
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=settings.RABBITMQ["HOST"],
                    port=settings.RABBITMQ["PORT"],
                    credentials=pika.PlainCredentials(
                        settings.RABBITMQ["USER"], settings.RABBITMQ["PASSWORD"]
                    ),
                )
            )
            channel = connection.channel()
            channel.queue_declare(queue=queue_name, durable=True)
            channel.basic_publish(
                exchange="",
                routing_key=queue_name,
                body=json.dumps(message),
                properties=pika.BasicProperties(
                    delivery_mode=2  # make message persistent
                ),
            )
            connection.close()
            
            # Update task status
            task.status = "sent"
            task.save()
            return task
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(2)
            else:
                task.status = "failed"
                task.save()
                raise e

