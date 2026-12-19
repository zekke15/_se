
"""Groq SDK Chat Completions adapter and deterministic offline demo.

Install:
    python -m pip install groq

Environment:
    LLM_API_KEY
    LLM_MODEL
    LLM_BASE_URL (optional)
"""

import json
import os
import re


class APIError(RuntimeError):
    """Safe-to-display API error."""


class APIClient:
    def __init__(self, api_key=None, base_url=None, model=None, timeout=30):
        self.api_key = api_key or os.getenv("LLM_API_KEY", "")
        self.base_url = (
            base_url
            or os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
        ).rstrip("/")
        self.model = model or os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
        self.timeout = timeout

        if not self.api_key:
            raise ValueError("請先設定 LLM_API_KEY，或使用 --demo")

        if not self.base_url.startswith("https://"):
            raise ValueError("遠端 API 必須使用 HTTPS")

        try:
            from groq import Groq
        except ImportError as exc:
            raise ValueError(
                "缺少 groq 套件：請執行 python -m pip install groq"
            ) from exc

        # Use the official Groq SDK.
        # Default URL is handled automatically by Groq.
        client_options = {
            "api_key": self.api_key,
            "timeout": self.timeout,
            "max_retries": 1,
        }

        if self.base_url != "https://api.groq.com/openai/v1":
            client_options["base_url"] = self.base_url

        self.client = Groq(**client_options)

    def complete(self, messages, tools):
        try:
            params = {
                "model": self.model,
                "messages": messages,
            }

            if tools:
                params["tools"] = tools
                params["tool_choice"] = "auto"

            response = self.client.chat.completions.create(**params)

            msg = response.choices[0].message

            result = {
                "role": "assistant",
                "content": msg.content,
            }

            if msg.tool_calls:
                result["tool_calls"] = [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments,
                        },
                    }
                    for call in msg.tool_calls
                ]

            return result

        except Exception as exc:
            status = getattr(exc, "status_code", None)

            if status is not None:
                if status == 400:
                    hint = "請求格式錯誤，請檢查 messages 與 tools"
                elif status == 401:
                    hint = "API Key 無效或已撤銷"
                elif status == 403:
                    hint = "伺服器拒絕請求，請檢查網路或 API 權限"
                elif status == 404:
                    hint = "模型或 API 端點不存在，請檢查 LLM_MODEL"
                elif status == 429:
                    hint = "達到 API 速率或額度限制"
                else:
                    hint = "請檢查 Groq 控制台及請求設定"

                raise APIError(
                    f"Groq API HTTP {status}：{hint} "
                    f"（{type(exc).__name__}）"
                ) from exc

            raise APIError(
                f"Groq 連線或回應失敗：{type(exc).__name__}"
            ) from exc


class DemoClient:
    """Rule-based offline mock; does not call a real LLM."""

    def complete(self, messages, tools):
        last = messages[-1]

        if last["role"] == "tool":
            return {
                "role": "assistant",
                "content": "工具執行結果：" + str(last["content"]),
            }

        user = next(
            (
                m["content"]
                for m in reversed(messages)
                if m["role"] == "user"
            ),
            "",
        )

        m = re.search(
            r"(?:計算|calculate)\s*[:：]?\s*([0-9+*/().%\s-]+)",
            user,
            re.I,
        )

        if m:
            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "demo-1",
                        "type": "function",
                        "function": {
                            "name": "calculator",
                            "arguments": json.dumps({
                                "expression": m.group(1).strip()
                            }),
                        },
                    }
                ],
            }

        if "字數" in user or "word count" in user.lower():
            text = (
                user.split("：", 1)[-1]
                if "：" in user
                else user
            )

            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "demo-2",
                        "type": "function",
                        "function": {
                            "name": "word_count",
                            "arguments": json.dumps({"text": text}),
                        },
                    }
                ],
            }

        if "時間" in user or "time" in user.lower():
            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "demo-3",
                        "type": "function",
                        "function": {
                            "name": "utc_time",
                            "arguments": "{}",
                        },
                    }
                ],
            }

        return {
            "role": "assistant",
            "content": (
                "[離線示範] 我收到："
                + str(user)
                + "。使用 API 模式可由真正的 LLM 規劃工具。"
            ),
        }


# Compatibility with existing imports
GroqClient = APIClient