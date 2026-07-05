#!/usr/bin/env python3
# -*- coding:utf-8 -*-

"""
配置加载模块（重构版）

config.yaml (nested)
        │
        ▼
 flatten(default config)  ← 只保留叶子 key，丢弃路径
        │
flatten(api parameters)
        │
        ▼
 merge (api overrides default)
        │
        ▼
 filter unknown API keys (log warning)
        │
        ▼
 flat dict（输出）
"""

import os
import yaml

from pathlib import Path
from typing import Dict, Any, List

from logger_manager import get_logger

logger = get_logger()

WINDOW_KEYS = ("duration_seconds", "segment_count", "segment_threshold", "fps")


def expand_env_vars(value: Any) -> Any:
    """递归展开配置中的环境变量占位符。"""
    if isinstance(value, dict):
        return {key: expand_env_vars(item) for key, item in value.items()}
    if isinstance(value, list):
        return [expand_env_vars(item) for item in value]
    if isinstance(value, str):
        return os.path.expandvars(value)
    return value


def flatten_dict(nested: Dict) -> Dict[str, Any]:
    """
    将嵌套字典展平为叶子 key（丢弃层级路径）。
    如 {"intra_rule": {"intra_threshold": 0.5}} → {"intra_threshold": 0.5}
    若不同路径展平后产生相同 key，抛出 ConfigurationError。
    """
    items = {}

    for key, value in nested.items():
        if isinstance(value, dict):
            if value:
                nested_flat = flatten_dict(value)
                # 冲突检测
                overlap = set(items.keys()) & set(nested_flat.keys())
                if overlap:
                    raise ConfigurationError(
                        f"Flatten conflict on leaf key(s): {sorted(overlap)}"
                    )
                items.update(nested_flat)
        else:
            items[key] = value

    return items


class ConfigurationError(Exception):
    """配置冲突或格式错误"""
    pass


def has_valid_window_config(config: Dict[str, Any]) -> bool:
    """判断合并后的配置是否包含有效的窗口参数。"""
    if not all(key in config for key in WINDOW_KEYS):
        return False

    duration_seconds = config["duration_seconds"]
    segment_count = config["segment_count"]
    segment_threshold = config["segment_threshold"]
    fps = config["fps"]

    def is_number(value: Any) -> bool:
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    return (
        is_number(duration_seconds)
        and duration_seconds > 0
        and isinstance(segment_count, int)
        and not isinstance(segment_count, bool)
        and segment_count > 0
        and is_number(segment_threshold)
        and 0 <= segment_threshold <= 1
        and is_number(fps)
        and fps > 0
    )


class ConfigLoader:

    _config = None

    CONFIG_PATH = Path(__file__).parent / "config.yaml"

    @classmethod
    def load_config(cls):
        if cls._config is not None:
            return cls._config

        logger.info("[config] loading config")

        with open(cls.CONFIG_PATH, "r", encoding="utf-8") as f:
            cls._config = expand_env_vars(yaml.safe_load(f) or {})

        return cls._config

    @classmethod
    def build_algorithm_configs(cls, algorithms: List[Dict[str, Any]], device_id: str):

        config = cls.load_config()
        algorithm_configs = config.get("Algorithms", {})

        api_map = {item["name"]: item for item in algorithms}

        independent = {}
        singleframe = {}

        for alg_name, api in api_map.items():

            if alg_name not in algorithm_configs:
                logger.warning(f"[{device_id}] Algorithm {alg_name} not found")
                continue

            # 取 api 中的 parameters，若无则为空 dict
            api_params = api.get("parameters", {})

            # 展平
            flat_default = flatten_dict(algorithm_configs[alg_name])
            flat_api = flatten_dict(api_params)

            # 过滤：API 中存在但 config 中没有的 key，打印警告
            unknown_keys = set(flat_api.keys()) - set(flat_default.keys())
            if unknown_keys:
                logger.warning(
                    f"[config] Unknown API parameters filtered: {sorted(unknown_keys)}"
                )

            # 合并：API 覆盖 default
            flat_merged = {**flat_default, **{k: v for k, v in flat_api.items() if k in flat_default}}

            flat_merged["alg_name"] = alg_name

            if has_valid_window_config(flat_merged):
                independent[alg_name] = flat_merged
            else:
                singleframe[alg_name] = flat_merged

        return independent, singleframe

    @classmethod
    def get_server_config(cls) -> Dict[str, Any]:
        config = cls.load_config()
        server = config.get("server", {})
        return {
            "host": server.get("host", "0.0.0.0"),
            "port": server.get("port", 8083)
        }
