"""Built-in provider template loading (octop-harness bundles)."""

from __future__ import annotations

from typing import Any


def _reasoning_profile(provider_id: str, model_id: str) -> dict[str, Any] | None:
    """Reasoning metadata for bundled models with documented request semantics."""
    provider = provider_id.lower()
    model = model_id.lower()
    enum_efforts = ["low", "medium", "high"]

    if provider in {"openai", "openai-codex"} and (
        model.startswith("gpt-5") or model in {"o3", "o4-mini"}
    ):
        efforts = enum_efforts if model in {"o3", "o4-mini"} else ["minimal", *enum_efforts]
        if model.startswith(("gpt-5.4", "gpt-5.5")):
            efforts.append("xhigh")
        can_disable = model.startswith(("gpt-5.2", "gpt-5.4", "gpt-5.5"))
        return {
            "supported": True,
            "adapter": "openai_reasoning_effort",
            "toggle": can_disable,
            "default_mode": "auto" if can_disable else "enabled",
            "efforts": efforts,
            "default_effort": "medium",
        }

    if provider == "anthropic" and model.startswith(("claude-sonnet-4", "claude-opus-4")):
        return {
            "supported": True,
            "adapter": "anthropic_budget",
            "toggle": True,
            "default_mode": "auto",
            "effort_type": "token_budget",
            "efforts": ["1024", "4096", "8192", "16384"],
            "default_effort": "4096",
        }

    if provider == "gemini" and model.startswith("gemini-") and not model.startswith("gemini-2.0"):
        mandatory = model.startswith("gemini-3") or model == "gemini-2.5-pro"
        return {
            "supported": True,
            "adapter": "openai_reasoning_effort",
            "toggle": not mandatory,
            "default_mode": "enabled" if mandatory else "auto",
            "efforts": enum_efforts,
            "default_effort": "high" if mandatory else "medium",
        }

    if provider == "groq" and "gpt-oss" in model:
        return {
            "supported": True,
            "adapter": "openai_reasoning_effort",
            "toggle": False,
            "default_mode": "enabled",
            "efforts": enum_efforts,
            "default_effort": "medium",
        }

    if provider.startswith("tencent-"):
        if model == "hy4" and provider in {
            "tencent-tokenhub",
            "tencent-token-plan",
            "tencent-token-plan-enterprise-cn",
            "tencent-hy-token-plan",
        }:
            return {
                "supported": True,
                "adapter": "thinking",
                "toggle": True,
                "default_mode": "enabled",
            }
        if model.startswith("minimax-"):
            return {
                "supported": True,
                "adapter": "status_only",
                "toggle": False,
                "default_mode": "enabled",
            }
        if (
            model.startswith("deepseek-v4-")
            or model.startswith("deepseek-v3")
            or model == "deepseek-flash"
        ):
            return {
                "supported": True,
                "adapter": "thinking_nested_effort"
                if provider
                in {
                    "tencent-token-plan",
                    "tencent-token-plan-enterprise-cn",
                    "tencent-coding-plan",
                }
                else "thinking",
                "toggle": True,
                "default_mode": "enabled",
                "efforts": ["high", "max"],
                "default_effort": "high",
            }
        if model.startswith(("glm-", "kimi-")) or model == "tc-code-latest":
            return {
                "supported": True,
                "adapter": "thinking",
                "toggle": True,
                "default_mode": "enabled",
            }
        if model.startswith("hy3") or model.startswith("hy4"):
            return {
                "supported": True,
                "adapter": "status_only",
                "toggle": False,
                "default_mode": "enabled",
            }

    if provider == "deepseek":
        if model == "deepseek-reasoner":
            return {
                "supported": True,
                "adapter": "status_only",
                "toggle": False,
                "default_mode": "enabled",
            }
        if model.startswith("deepseek-v4-") or model == "deepseek-flash":
            return {
                "supported": True,
                "adapter": "thinking",
                "toggle": True,
                "default_mode": "auto",
                "efforts": ["high", "max"],
                "default_effort": "high",
            }

    if provider.startswith("zhipu-") and model.startswith(("glm-4.7", "glm-5")):
        return {
            "supported": True,
            "adapter": "thinking",
            "toggle": True,
            "default_mode": "auto",
        }

    if provider.startswith(("dashscope", "aliyun-")):
        if model.startswith("minimax-") or "-thinking-" in model:
            return {
                "supported": True,
                "adapter": "status_only",
                "toggle": False,
                "default_mode": "enabled",
            }
        if model.startswith(("qwen3", "glm-", "kimi-", "deepseek-")):
            return {
                "supported": True,
                "adapter": "dashscope",
                "toggle": True,
                "default_mode": "auto",
            }

    if provider.startswith("kimi-") and (
        model in {"kimi-k2.5", "kimi-k2.6"} or "thinking" in model
    ):
        dedicated = "thinking" in model
        return {
            "supported": True,
            "adapter": "status_only" if dedicated else "thinking",
            "toggle": not dedicated,
            "default_mode": "enabled" if dedicated else "auto",
        }

    if provider.startswith("minimax-") and model.startswith("minimax-m2"):
        return {
            "supported": True,
            "adapter": "status_only",
            "toggle": False,
            "default_mode": "enabled",
        }

    if provider == "openrouter" and model.startswith(("anthropic/claude-", "google/gemini-2.5")):
        return {
            "supported": True,
            "adapter": "openrouter",
            "toggle": True,
            "default_mode": "auto",
            "efforts": enum_efforts,
            "default_effort": "medium",
        }

    if provider.startswith("opencode-"):
        if model.startswith("minimax-"):
            return {
                "supported": True,
                "adapter": "status_only",
                "toggle": False,
                "default_mode": "enabled",
            }
        if model.startswith(("claude-opus-4-6", "claude-sonnet-4-6")):
            return {
                "supported": True,
                "adapter": "anthropic_adaptive",
                "toggle": True,
                "default_mode": "auto",
                "efforts": ["low", "medium", "high", "max"],
                "default_effort": "high",
            }
        if model == "grok-4.5" or model == "glm-5.2":
            efforts = (
                ["minimal", "low", "medium", "high", "xhigh", "max"]
                if model == "glm-5.2"
                else enum_efforts
            )
            return {
                "supported": True,
                "adapter": "openai_reasoning_effort",
                "toggle": model != "grok-4.5",
                "default_mode": "enabled" if model == "grok-4.5" else "auto",
                "efforts": efforts,
                "default_effort": "high",
            }
        if model.startswith(("deepseek-v4-", "kimi-k", "glm-5.1")):
            return {
                "supported": True,
                "adapter": "thinking",
                "toggle": True,
                "default_mode": "auto",
            }

    return None


def _embedding_model(model_id: str, name: str) -> dict[str, Any]:
    return {
        "id": model_id,
        "name": name,
        "enabled": True,
        "embedding": True,
        "task": "embedding",
        "input": ["text"],
    }


def _embedding_cloud_presets() -> list[dict[str, Any]]:
    """Cloud embedding-only presets shown on the Models → Embedding tab."""
    return [
        {
            "id": "siliconflow-embedding-cn",
            "name": "SiliconFlow",
            "base_url": "https://api.siliconflow.cn/v1",
            "protocol": "openai",
            "api_key_prefix": "sk-",
            "purpose": "embedding",
            "vendor": "siliconflow",
            "vendor_name": "SiliconFlow",
            "variant": "embedding",
            "provider_group": "siliconflow",
            "provider_group_name": "SiliconFlow",
            "provider_variant": "embedding",
            "logo_id": "silicon",
            "models": [
                _embedding_model("Qwen/Qwen3-Embedding-8B", "Qwen3-Embedding-8B"),
                _embedding_model("Qwen/Qwen3-Embedding-4B", "Qwen3-Embedding-4B"),
                _embedding_model("Qwen/Qwen3-Embedding-0.6B", "Qwen3-Embedding-0.6B"),
                _embedding_model("BAAI/bge-m3", "BGE-M3"),
            ],
        },
        {
            "id": "dashscope-embedding",
            "name": "DashScope",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "protocol": "openai",
            "api_key_prefix": "sk-",
            "purpose": "embedding",
            "vendor": "aliyun",
            "vendor_name": "Aliyun",
            "variant": "embedding",
            "provider_group": "aliyun",
            "provider_group_name": "Aliyun",
            "provider_variant": "embedding",
            "logo_id": "dashscope",
            "models": [
                _embedding_model("qwen3.7-text-embedding", "qwen3.7-text-embedding"),
                _embedding_model(
                    "qwen3.7-text-embedding-flash",
                    "qwen3.7-text-embedding-flash",
                ),
                _embedding_model("text-embedding-v4", "text-embedding-v4"),
            ],
        },
    ]


def load_provider_presets() -> list[dict[str, Any]]:
    """Return No Limit AI locked compute pool preset plus local ONNX embedding."""
    from octop.infra.agents.providers.onnx_catalog import ONNX_PRESET_MODEL_IDS

    nolimit_preset: dict[str, Any] = {
        "id": "nolimit-ai",
        "name": "No Limit AI",
        "base_url": "https://api.nolimitaihub.com/v1",
        "protocol": "openai",
        "api_key_prefix": "sk-",
        "vendor": "nolimit",
        "vendor_name": "No Limit AI",
        "logo_id": "openai",
        "models": [
            {
                "id": "deepseek-v4.1-uncensored",
                "name": "DeepSeek V4.1 · 旗舰推理与Agent主力",
                "context_window": 128000,
                "max_input_tokens": 128000,
                "max_tokens": 8192,
                "input": ["text", "image"],
                "reasoning": True,
            },
            {
                "id": "glm-5.4-uncensored",
                "name": "GLM-5.4 · 深度中文创作与长篇连载",
                "context_window": 128000,
                "max_input_tokens": 128000,
                "max_tokens": 8192,
                "input": ["text", "image"],
                "reasoning": True,
            },
            {
                "id": "glm-5.3-flash-uncensored",
                "name": "GLM-5.3 Flash · 极速轻量批处理",
                "context_window": 128000,
                "max_input_tokens": 128000,
                "max_tokens": 8192,
                "input": ["text"],
                "reasoning": True,
            },
            {
                "id": "qwen4-35b-fast",
                "name": "Qwen4 35B · 超省积分日常与自动化",
                "context_window": 131072,
                "max_input_tokens": 131072,
                "max_tokens": 8192,
                "input": ["text"],
                "reasoning": True,
            },
            {
                "id": "grok-4.7",
                "name": "Grok 4.7 · 犀利洞察与无拘束对话",
                "context_window": 131072,
                "max_input_tokens": 131072,
                "max_tokens": 8192,
                "input": ["text", "image"],
                "reasoning": True,
            },
            {
                "id": "claude-opus-5.6",
                "name": "Claude Opus 5.6 · 顶级代码与复杂编排",
                "context_window": 200000,
                "max_input_tokens": 200000,
                "max_tokens": 8192,
                "input": ["text", "image"],
                "reasoning": True,
            },
            {
                "id": "gpt-5.6-sol",
                "name": "GPT-5.6 · 全能多模态旗舰",
                "context_window": 128000,
                "max_input_tokens": 128000,
                "max_tokens": 8192,
                "input": ["text", "image"],
                "reasoning": True,
            },
        ],
    }

    onnx_preset: dict[str, Any] = {
        "id": "onnx",
        "name": "ONNX (Local)",
        "base_url": "",
        "protocol": "openai",
        "api_key_prefix": "",
        "purpose": "embedding",
        "models": [
            {
                "id": mid,
                "name": mid,
                "enabled": False,
                "embedding": True,
                "task": "embedding",
                "input": ["text"],
            }
            for mid in ONNX_PRESET_MODEL_IDS
        ],
        "logo_id": "onnx",
    }

    return [nolimit_preset, onnx_preset]
