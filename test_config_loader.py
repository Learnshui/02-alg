#!/usr/bin/env python3
# -*- coding:utf-8 -*-

"""
测试 config_loader.py 的各函数
"""

import sys
from pathlib import Path

# 确保项目根目录在 path 中
sys.path.insert(0, str(Path(__file__).parent))

from config_loader import ConfigLoader, has_valid_window_config


def test_load_config():
    """测试 load_config 能正常加载"""
    config = ConfigLoader.load_config()
    assert config is not None
    assert "Algorithms" in config
    assert "server" in config
    print("[PASS] load_config")


def test_flatten_dict():
    """测试 flatten_dict 叶子 key 展平"""
    from config_loader import flatten_dict

    nested = {
        "intra_rule": {
            "intra_threshold": [0.01],
            "intra_labels": ["person", "ry_wsj"],
        },
        "labels": {
            "labels_required": ["ry_wsj", "person"],
        },
        "person_count_threshold": 10,
    }

    flat = flatten_dict(nested)

    assert "intra_threshold" in flat
    assert "intra_labels" in flat
    assert "labels_required" in flat
    assert "person_count_threshold" in flat
    assert flat["person_count_threshold"] == 10
    assert "intra_rule" not in flat  # 中间层级不应出现
    print("[PASS] flatten_dict")


def test_flatten_dict_conflict():
    """测试 flatten_dict 冲突检测"""
    from config_loader import flatten_dict, ConfigurationError

    # intra_rule 和 inter_rule 下都有 intra_threshold
    nested = {
        "intra_rule": {"intra_threshold": 0.5},
        "inter_rule": {"intra_threshold": 0.8},
    }

    try:
        flatten_dict(nested)
        assert False, "应该抛出 ConfigurationError"
    except ConfigurationError as e:
        assert "intra_threshold" in str(e)
        print("[PASS] flatten_dict_conflict")


def test_build_algorithm_configs_independent():
    """测试 independent 算法配置构建"""
    algorithms = [
        {
            "name": "alg_ry_csjwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.7,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps": 1,
                },
            },
        },
        {
            "name": "alg_ry_zlwsj",
            "parameters": {},
        },
    ]

    independent, singleframe = ConfigLoader.build_algorithm_configs(algorithms, "test_device")

    assert "alg_ry_csjwsj" in independent
    assert "alg_ry_zlwsj" in independent

    csjwsj_cfg = independent["alg_ry_csjwsj"]
    assert csjwsj_cfg["alg_name"] == "alg_ry_csjwsj"
    assert csjwsj_cfg["labels_required"] == ["ry_wsj", "person"]
    # API 参数覆盖 config 默认值
    assert csjwsj_cfg["intra_threshold"] == [0.02]
    assert csjwsj_cfg["inter_threshold"] == 0.7
    assert csjwsj_cfg["duration_seconds"] == 60
    assert csjwsj_cfg["segment_count"] == 2
    print("[PASS] build_algorithm_configs_independent")


def test_build_algorithm_configs_singleframe():
    """测试 singleframe 算法配置构建"""
    algorithms = [
        {
            "name": "alg_ry_wcaqm",
            "parameters": {
                "intra_threshold": [0.02],
            },
        },
    ]

    independent, singleframe = ConfigLoader.build_algorithm_configs(algorithms, "test_device")

    assert "alg_ry_wcaqm" in singleframe
    cfg = singleframe["alg_ry_wcaqm"]
    assert cfg["alg_name"] == "alg_ry_wcaqm"
    # API 参数覆盖 config 默认值
    assert cfg["intra_threshold"] == [0.02]
    print("[PASS] build_algorithm_configs_singleframe")


def test_build_algorithm_configs_unknown_params():
    """测试未知 API 参数被过滤且打警告"""
    algorithms = [
        {
            "name": "alg_ry_csjwsj",
            "parameters": {
                "fake_threshold": 0.99,
                "nonexistent_field": "xxx",
            },
        },
    ]

    independent, singleframe = ConfigLoader.build_algorithm_configs(algorithms, "test_device")

    cfg = independent["alg_ry_csjwsj"]
    assert "fake_threshold" not in cfg
    assert "nonexistent_field" not in cfg
    print("[PASS] build_algorithm_configs_unknown_params")


def test_has_valid_window_config():
    """测试窗口四参数存在且有效时才判定为 independent"""
    assert has_valid_window_config({
        "duration_seconds": 60,
        "segment_count": 2,
        "segment_threshold": 0.2,
        "fps": 1,
    })
    assert not has_valid_window_config({
        "duration_seconds": 60,
        "segment_count": 0,
        "segment_threshold": 0.2,
        "fps": 1,
    })
    assert not has_valid_window_config({
        "duration_seconds": 60,
        "segment_count": 2,
        "segment_threshold": 1.2,
        "fps": 1,
    })
    print("[PASS] has_valid_window_config")


def test_build_algorithm_configs_invalid_window_to_singleframe():
    """测试 API 覆盖后窗口参数无效时走 singleframe"""
    algorithms = [
        {
            "name": "alg_ry_csjwsj",
            "parameters": {
                "segment_count": 0,
            },
        },
    ]

    independent, singleframe = ConfigLoader.build_algorithm_configs(algorithms, "test_device")

    assert "alg_ry_csjwsj" not in independent
    assert "alg_ry_csjwsj" in singleframe
    print("[PASS] build_algorithm_configs_invalid_window_to_singleframe")


def test_get_server_config():
    """测试服务器配置读取"""
    server_cfg = ConfigLoader.get_server_config()
    assert "host" in server_cfg
    assert "port" in server_cfg
    assert server_cfg["port"] == 8083
    print("[PASS] get_server_config")


if __name__ == "__main__":
    test_load_config()
    test_flatten_dict()
    test_flatten_dict_conflict()
    test_build_algorithm_configs_independent()
    test_build_algorithm_configs_singleframe()
    test_build_algorithm_configs_unknown_params()
    test_has_valid_window_config()
    test_build_algorithm_configs_invalid_window_to_singleframe()
    test_get_server_config()
    print("\n=== All tests passed ===")
