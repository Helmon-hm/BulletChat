
import base64
import io
import json
import random
from typing import List, Optional
from PIL import Image
import requests
from config import get_style_prompt


class LLMClient:
    def __init__(self, api_key: str, api_endpoint: str = "https://api.openai.com/v1/chat/completions",
                 model: str = "gpt-4-vision-preview", api_type: str = "openai_chat"):
        self.api_key = api_key
        self.api_endpoint = api_endpoint
        self.model = model
        self.api_type = api_type
        self.config = None
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })

    def image_to_base64(self, image: Image.Image) -> str:
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG", quality=70)
        return base64.b64encode(buffered.getvalue()).decode("utf-8")

    def _build_prompt(self, style: str, user_input: Optional[str] = None) -> str:
        system_prompt = get_style_prompt(self.config, style) if self.config else ""
        if not system_prompt:
            system_prompt = "请根据游戏画面生成弹幕。"
        user_content = f"{system_prompt}\n\n"
        if user_input:
            user_content += f"用户说: {user_input}\n\n"
        user_content += "请根据游戏画面生成弹幕，用JSON格式返回，格式：{\"danmakus\": [\"弹幕1\", \"弹幕2\", ...]}"
        return user_content

    def _build_openai_chat_payload(self, image_base64: str, prompt: str) -> dict:
        return {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                                "detail": "low"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 500,
            "temperature": 0.8
        }

    def _build_volc_responses_payload(self, image_base64: str, prompt: str) -> dict:
        return {
            "model": self.model,
            "input": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_image",
                            "image_url": f"data:image/jpeg;base64,{image_base64}"
                        },
                        {
                            "type": "input_text",
                            "text": prompt
                        }
                    ]
                }
            ]
        }

    def _parse_openai_chat_response(self, result: dict) -> List[str]:
        content = result["choices"][0]["message"]["content"]
        return self._extract_danmakus(content)

    def _parse_volc_responses_response(self, result: dict) -> List[str]:
        output = result.get("output", [])
        for item in output:
            if item.get("type") == "message":
                for content_item in item.get("content", []):
                    if content_item.get("type") == "output_text":
                        return self._extract_danmakus(content_item.get("text", ""))
        for item in output:
            if isinstance(item, dict):
                if "content" in item:
                    for c in item["content"]:
                        if isinstance(c, dict) and "text" in c:
                            return self._extract_danmakus(c["text"])
                if "text" in item:
                    return self._extract_danmakus(item["text"])
        return self._extract_danmakus(str(result))

    def _extract_danmakus(self, content: str) -> List[str]:
        try:
            data = json.loads(content)
            return data.get("danmakus", [])
        except:
            lines = [line.strip() for line in content.split('\n') if line.strip()]
            filtered = [l for l in lines if not l.startswith('{') and not l.startswith('```')]
            return filtered[:5] if filtered else lines[:5]

    def generate_danmakus(self, image: Image.Image, styles: List[str], user_input: Optional[str] = None) -> List[str]:
        if not self.api_key:
            return ["请先配置API密钥！"]
        if not styles:
            return ["请选择弹幕风格！"]

        style = random.choice(styles)

        try:
            image_base64 = self.image_to_base64(image)
            prompt = self._build_prompt(style, user_input)

            if self.api_type == "volc_responses":
                payload = self._build_volc_responses_payload(image_base64, prompt)
                parse_fn = self._parse_volc_responses_response
            else:
                payload = self._build_openai_chat_payload(image_base64, prompt)
                parse_fn = self._parse_openai_chat_response

            response = self.session.post(self.api_endpoint, json=payload, timeout=60)
            if response.status_code >= 400:
                print(f"API错误 {response.status_code}: {response.text[:500]}")
            response.raise_for_status()
            result = response.json()

            return parse_fn(result)

        except Exception as e:
            print(f"生成弹幕出错: {e}")
            return self._get_fallback_danmakus(style)

    def _get_fallback_danmakus(self, style: str) -> List[str]:
        fallbacks = {
            "humorous": [
                "666", "秀啊！", "这波操作我给满分", "厉害厉害", "666666"
            ],
            "strict": [
                "这操作有点下饭", "菜", "就这？", "需要练练", "加油吧"
            ],
            "expert": [
                "这个时机把握得不错", "操作很稳", "细节处理得好", "学到了"
            ],
            "newbie": [
                "哇！好厉害", "这是什么操作", "太牛了", "我也想这样"
            ]
        }
        return fallbacks.get(style, ["666", "厉害！", "加油"])
