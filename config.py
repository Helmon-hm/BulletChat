
import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".bulletchat"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_STYLES = {
    "humorous": "幽默搞笑",
    "strict": "严厉吐槽",
    "expert": "技术大佬",
    "newbie": "萌新玩家"
}

DEFAULT_STYLE_PROMPTS = {
    "humorous": "你是一个幽默风趣的游戏解说员，用轻松搞笑的语气评论游戏画面，使用网络热词和梗，让弹幕充满乐趣。生成3-5条短弹幕。",
    "strict": "你是一个严厉的游戏评论家，用挑剔的眼光评论游戏画面，指出玩家的不足，语气犀利但不失趣味。生成3-5条短弹幕。",
    "expert": "你是一个技术精湛的游戏大佬，从专业角度分析游戏画面，给出技术点评和建议。生成3-5条短弹幕。",
    "newbie": "你是一个萌新玩家，用好奇、惊讶的语气评论游戏画面，表达对游戏的真实感受。生成3-5条短弹幕。"
}

DEFAULT_CONFIG = {
    "api_key": "",
    "api_endpoint": "https://api.openai.com/v1/chat/completions",
    "api_type": "openai_chat",
    "model": "gpt-4-vision-preview",
    "danmaku_styles": ["humorous"],
    "danmaku_area": "full",
    "custom_styles": {},
    "capture_interval": 5000,
    "max_danmakus": 10,
    "danmaku_speed": 3,
    "font_size": 24,
    "screen_region": {
        "x": 0,
        "y": 0,
        "width": 1920,
        "height": 1080
    }
}

API_TYPES = {
    "openai_chat": "OpenAI Chat (兼容格式)",
    "volc_responses": "火山引擎 Responses"
}

AREA_OPTIONS = {
    "full": "全屏显示",
    "upper_half": "上半屏显示"
}

BUILTIN_STYLE_KEYS = {"humorous", "strict", "expert", "newbie"}

DANMAKU_COLORS = [
    "#FFFFFF", "#A8D8EA", "#FFD3B6", "#C1E1C1",
    "#F8E8A6", "#D4A5D9", "#B8D4E3", "#F5C6CB",
    "#D5E8D4", "#FFE5CA"
]

def get_all_styles(config):
    styles = dict(DEFAULT_STYLES)
    custom = config.get("custom_styles", {})
    for k, v in custom.items():
        styles[k] = v.get("name", k)
    return styles

def get_style_prompt(config, style_key):
    custom = config.get("custom_styles", {})
    if style_key in custom:
        return custom[style_key].get("prompt", "")
    return DEFAULT_STYLE_PROMPTS.get(style_key, DEFAULT_STYLE_PROMPTS.get("humorous", ""))

def load_config():
    if not CONFIG_DIR.exists():
        CONFIG_DIR.mkdir(parents=True)
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG.copy())
        return DEFAULT_CONFIG.copy()
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
            result = DEFAULT_CONFIG.copy()
            result.update(config)
            return result
    except Exception:
        return DEFAULT_CONFIG.copy()

def save_config(config):
    if not CONFIG_DIR.exists():
        CONFIG_DIR.mkdir(parents=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
