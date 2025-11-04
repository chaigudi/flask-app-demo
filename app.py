from flask import Flask
import boto3
import os
import json

app = Flask(__name__)

@app.route('/')
def home():
    secret_name = os.getenv("SECRET_NAME")
    region_name = os.getenv("AWS_REGION", "ap-south-1")

    try:
        session = boto3.session.Session()
        client = session.client(service_name='secretsmanager', region_name=region_name)
        secret_value = client.get_secret_value(SecretId=secret_name)
        secret = json.loads(secret_value['SecretString'])
        return f"Flask App Working!<br>Username: {secret['username']}<br>Password: {secret['password']}"
    except Exception as e:
        return f"Error fetching secret: {str(e)}"

if __name__ == "__main__":
    # 🔥 IMPORTANT: Bind to 0.0.0.0 so Flask listens on all interfaces
    app.run(host="0.0.0.0", port=5000)
