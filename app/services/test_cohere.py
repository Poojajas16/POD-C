import requests

API_KEY = "sk-cohere-hMH3bmqvrif8lz7EG0Uh1mTDjd5FiAMewd8UefO1"

url = "https://api.cohere.ai/v1/chat"
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}
payload = {
    "model": "command-r-08-2024",
    "message": "Hello Cohere!"
}

response = requests.post(url, headers=headers, json=payload)
print("Status:", response.status_code)
print("Response:", response.json())