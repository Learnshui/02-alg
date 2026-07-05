#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
窗口状态管理模块

管理子窗口状态和帧连续性检查
"""

from typing import Dict, List

class WindowManager:

    _window_cache: Dict[str, int] = {}

    @classmethod
    def get_state(
            cls,
            device_id: str,
            start_frame: int = 1
    ) -> int:
        """
        从全局变量获取窗口状态

        Args:
            device_id: 摄像头 ID
            start_frame: 开始帧，默认 1

        Returns:
            int: window_start
        """
        if device_id not in cls._window_cache:
            cls._window_cache[device_id] = start_frame
        return cls._window_cache[device_id]

    @classmethod
    def set_state(
            cls,
            device_id: str,
            window_start: int
    ) -> None:
        """
        更新全局变量中的窗口状态

        Args:
            device_id: 摄像头 ID
            window_start: 窗口起始帧
        """
        cls._window_cache[device_id] = window_start

    @classmethod
    def clear_state(cls, device_id: str) -> None:
        """
        清理指定摄像头的窗口状态缓存

        Args:
            device_id: 摄像头 ID
        """
        if device_id in cls._window_cache:
            del cls._window_cache[device_id]
