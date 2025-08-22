import psycopg2
import json
import boto3
import requests
from kafka import KafkaProducer

# Postgres config
DB_CONFIG = {
    "dbname": "creditintel",
    "user": "creditintel",
    "password": "creditintel",
    "host": "db",
    "port": 5432,
}

# MinIO config
MINIO_ENDPOINT = "http://minio:9000"
MINIO_ACCESS = "minio"
MINIO_SECRET = "minio123"
BUCKET_NAME = "credit-data"

# Qdrant config
QDRANT_URL = "http://qdrant:6333"

# Redpanda config
KAFKA_BROKER = "redpanda:9092"
TOPIC = "credit-events"

def etl_job():
    # 1. Insert dummy record in Postgres
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS credit_scores(id SERIAL PRIMARY KEY, name TEXT, score INT)")
    cur.execute("INSERT INTO credit_scores(name, score) VALUES(%s, %s) RETURNING id", ("Alice", 750))
    record_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()

    # 2. Store JSON in MinIO
    s3 = boto3.client("s3", endpoint_url=MINIO_ENDPOINT, aws_access_key_id=MINIO_ACCESS, aws_secret_access_key=MINIO_SECRET)
    try:
        s3.create_bucket(Bucket=BUCKET_NAME)
    except:
        pass
    data = {"id": record_id, "name": "Alice", "score": 750}
    s3.put_object(Bucket=BUCKET_NAME, Key=f"{record_id}.json", Body=json.dumps(data))

    # 3. Push vector to Qdrant
    vector = [0.75, 0.25, 0.60]  # dummy vector
    requests.put(f"{QDRANT_URL}/collections/credit_vectors", json={"vectors": {"size": 3, "distance": "Cosine"}})
    requests.put(f"{QDRANT_URL}/collections/credit_vectors/points?wait=true",
                 json={"points": [{"id": record_id, "vector": vector, "payload": data}]})

    # 4. Publish event to Redpanda
    producer = KafkaProducer(bootstrap_servers=[KAFKA_BROKER], value_serializer=lambda v: json.dumps(v).encode("utf-8"))
    producer.send(TOPIC, data)
    producer.flush()

if __name__ == "__main__":
    etl_job()
    print("ETL job finished successfully ✅")
