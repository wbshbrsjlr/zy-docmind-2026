# @file : core/http_client.py
import httpx
import json


class LoggingHttpClient(httpx.Client):
    def send(self, request, *args, **kwargs):
        print(f"🔗 请求 URL: {request.url}")
        if request.content:
            try:
                body_json = json.loads(request.content)
                print("📤 请求体 (JSON):")
                print(json.dumps(body_json, indent=2, ensure_ascii=False))
            except:
                print("📤 请求体 (文本):", request.content.decode())
        return super().send(request, *args, **kwargs)