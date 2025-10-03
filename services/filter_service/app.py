from fastapi import FastAPI
import pika, json, os, threading, time, psycopg2
from contextlib import asynccontextmanager

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = "filter_queue"

def update_task_status(task_id, status, result=None):
    try:
        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "postgres"),
            database=os.getenv("POSTGRES_DB", "db"),
            user=os.getenv("POSTGRES_USER", "user"),
            password=os.getenv("POSTGRES_PASSWORD", "password")
        )
        cur = conn.cursor()
        if result:
            cur.execute(
                "UPDATE core_task SET status = %s, payload = payload || %s WHERE task_id = %s",
                (status, json.dumps({"result": result}), task_id)
            )
        else:
            cur.execute(
                "UPDATE core_task SET status = %s WHERE task_id = %s",
                (status, task_id)
            )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[Filter] DB update failed: {e}")

def callback(ch, method, properties, body):
    message = json.loads(body)
    image_id = message.get("image_id")
    task_id = message.get("task_id")
    filter_type = message.get("filter", "grayscale")
    print(f"[Filter] Processing task {task_id}: applying {filter_type} to {image_id}")
    
    # Simulate processing
    result = {"filter_applied": filter_type, "processing_time": "1.2s", "quality": "high"}
    print(f"[Filter] Filter applied: {result}")
    
    # Update task status
    if task_id:
        update_task_status(task_id, "completed", result)
    
    ch.basic_ack(delivery_tag=method.delivery_tag)


def consume():
    print("[Filter] Starting consumer thread...")
    while True:
        try:
            print(f"[Filter] Connecting to RabbitMQ at {RABBITMQ_HOST}...")
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST)
            )
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
            print("[Filter] Waiting for messages...")
            channel.start_consuming()
        except Exception as e:
            print(f"[Filter] Connection failed: {e}. Retrying in 5 seconds...")
            time.sleep(5)


app = FastAPI(title="Filter Service")

# Start consumer thread immediately
print("[Filter] Starting consumer thread...")
threading.Thread(target=consume, daemon=True).start()


@app.get("/")
def root():
    return {"status": "Filter service running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

