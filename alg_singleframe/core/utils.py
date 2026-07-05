#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块

提供基础工具函数，包括：
- IOA 计算
- 框合并
- 框按标签分组
- YAML 配置加载
"""

from typing import Dict, List, Tuple
import os
import yaml


def expand_env_vars(value):
    if isinstance(value, dict):
        return {key: expand_env_vars(item) for key, item in value.items()}
    if isinstance(value, list):
        return [expand_env_vars(item) for item in value]
    if isinstance(value, str):
        return os.path.expandvars(value)
    return value


def compute_ioa(box1: Dict, box2: Dict) -> float:
    """
    计算两个框的伪 IOA

    Args:
        box1: 第一个框，格式 {"name": str, "location": [x1, y1, x2, y2]}
        box2: 第二个框，格式 {"name": str, "location": [x1, y1, x2, y2]}

    Returns:
        float: IOA 值（使用最小面积做分母）
    """
    loc1 = box1["location"]
    loc2 = box2["location"]

    x1 = max(loc1[0], loc2[0])
    y1 = max(loc1[1], loc2[1])
    x2 = min(loc1[2], loc2[2])
    y2 = min(loc1[3], loc2[3])

    intersection = max(0, x2 - x1) * max(0, y2 - y1)

    area1 = max(0, loc1[2] - loc1[0]) * max(0, loc1[3] - loc1[1])
    area2 = max(0, loc2[2] - loc2[0]) * max(0, loc2[3] - loc2[1])
    min_area = min(area1, area2)

    return intersection / min_area if min_area > 0 else 0


def merge_box(box1: Dict, box2: Dict) -> List[int]:
    """
    合并两个框，取并集范围

    Args:
        box1: 第一个框
        box2: 第二个框

    Returns:
        List[int]: 合并后的框 [x1, y1, x2, y2]
    """
    loc1 = box1["location"]
    loc2 = box2["location"]

    return [
        min(loc1[0], loc2[0]),
        min(loc1[1], loc2[1]),
        max(loc1[2], loc2[2]),
        max(loc1[3], loc2[3]),
    ]


def group_boxes_by_name(boxes: List[Dict]) -> Dict[str, List[Dict]]:
    """
    将框列表按标签名分组

    Args:
        boxes: 框列表 [{"name": str, "location": [x1, y1, x2, y2]}, ...]

    Returns:
        Dict[str, List[Dict]]: 按标签名分组的字典
    """
    grouped = {}
    for box in boxes:
        name = box["name"]
        grouped.setdefault(name, []).append(box)
    return grouped


def load_config(config_filename: str = "config.yaml") -> dict:
    """
    加载 YAML 配置文件

    Args:
        config_filename: 配置文件名称，默认 "config.yaml"

    Returns:
        dict: 配置内容
    """
    config_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        config_filename
    )

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        return expand_env_vars(yaml.safe_load(f))
    

def load_config_total(config_filename: str = "config.yaml") -> dict:
    """
    加载 YAML 配置文件

    Args:
        config_filename: 配置文件名称，默认 "config.yaml"

    Returns:
        dict: 配置内容
    """
    config_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        config_filename
    )

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        return expand_env_vars(yaml.safe_load(f))
