
# 游戏弹幕生成器

一款基于 PyQt6 的桌面工具，通过大模型视觉 API 实时识别游戏画面并生成互动弹幕，增强单人游戏的趣味性和沉浸感。

## 功能特点

- 实时屏幕捕获，自动识别游戏画面
- 对接 OpenAI 兼容格式及火山引擎 Responses API
- 4 种弹幕风格：幽默搞笑、严厉吐槽、技术大佬、萌新玩家
- 弹幕显示区域可选全屏或上半屏
- 弹幕逐条错落弹出，自然不扎堆
- 系统托盘支持，最小化后后台运行
- 配置自动持久化，重启即用

## 快速开始

### 从源码运行

```bash
pip install -r requirements.txt
python main.py
```

## 配置说明

点击"设置"按钮，在 API 设置标签页中填写：

| 配置项 | 说明 | 示例 |
|--------|------|------|
| API 类型 | OpenAI Chat 兼容格式 / 火山引擎 Responses | `火山引擎 Responses` |
| API 密钥 | 你的 API Key | `sk-xxx` / `ARK_API_KEY` |
| API 地址 | 请求端点 | `https://ark.cn-beijing.volces.com/api/v3/responses` |
| 模型名称 | 视觉模型 ID | `doubao-seed-1-6-251015` |

弹幕设置标签页：

| 配置项 | 说明 |
|--------|------|
| 显示区域 | 全屏显示 / 上半屏显示 |
| 捕获间隔 | 屏幕截图的间隔（毫秒） |
| 最大弹幕数 | 同时显示的最大弹幕数量 |
| 弹幕速度 | 弹幕滚动速度（1-10） |
| 字体大小 | 弹幕文字大小（12-48） |

## 使用流程

1. 启动程序，点击"开始弹幕"
2. 切换到正在玩的游戏窗口
3. 弹幕会自动根据游戏画面生成并显示在屏幕上
4. 点叉号或"最小化到托盘"可将主面板隐藏到托盘
5. 托盘右键菜单可快捷控制开关 / 退出程序

## 项目结构

```
BulletChat/
├── main.py              # 主程序入口
├── config.py            # 配置管理（持久化存储）
├── llm_client.py        # 大模型 API 客户端
├── screen_capture.py    # 屏幕捕获模块
├── danmaku_window.py    # 弹幕渲染窗口
├── control_panel.py     # 控制面板与设置界面
├── requirements.txt     # Python 依赖
├── GameDanmaku.spec     # PyInstaller 打包配置
└── dist/
    └── GameDanmaku.exe  # 打包好的可执行文件
```

## 技术栈

- Python 3.8+
- PyQt6 — GUI 框架
- Pillow — 屏幕捕获与图像处理
- Requests — HTTP API 调用
- pystray — 系统托盘
- pywin32 — Windows 系统接口
- PyInstaller — 打包为 exe

## 注意事项

- 需要有效的视觉模型 API 才能正常工作
- 建议合理设置捕获间隔，避免 API 调用过于频繁
- exe 首次启动时解压需要几秒钟，请耐心等待
