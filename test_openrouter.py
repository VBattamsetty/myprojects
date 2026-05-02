import os
from dotenv import load_dotenv
import requests

load_dotenv()
api_key = os.environ.get("DASHSCOPE_API_KEY")

r = requests.post(
    'https://openrouter.ai/api/v1/chat/completions',
    headers={'Authorization': f'Bearer {api_key}'},
    json={'model': 'qwen/qwen-plus', 'messages': [{'role': 'user', 'content': 'hello'}]}
)
print(r.status_code)
print(r.json())
