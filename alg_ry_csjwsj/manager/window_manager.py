#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
窗口状态管理模块

管理子窗口状态和帧连续性检查
"""

from typing import Dict, List, Tuple

class WindowManager:

    _window_cache: Dict[str, Tuple[int, int]] = {}

    @classmethod
    def get_state(
            cls,
            device_id: str,
            start_frame: int = 1
    ) -> Tuple[int, int]:
        """
        从全局变量获取窗口状态

        Args:
            device_id: 摄像头 ID
            start_frame: 起始帧号

        Returns:
            Tuple[int, int]: (window_start, window_subnum)
        """
        if device_id not in cls._window_cache:
            cls._window_cache[device_id] = (start_frame, 0)
        return cls._window_cache[device_id]

    @classmethod
    def set_state(
            cls,
            device_id: str,
            window_start: int,
            window_subnum: int
    ) -> None:
        """
        更新全局变量中的窗口状态

        Args:
            device_id: 摄像头 ID
            window_start: 窗口起始帧
            window_subnum: 连续满足条件的子窗口数
        """
        cls._window_cache[device_id] = (window_start, window_subnum)

    @classmethod
    def clear_state(cls, device_id: str) -> None:
        """
        清理指定摄像头的窗口状态缓存

        Args:
            device_id: 摄像头 ID
        """
        if device_id in cls._window_cache:
            del cls._window_cache[device_id]

    @staticmethod
    def check_continuity(
            frames: List[Dict],
            expected_start: int,
            segment_frames: int,
            logger,
            device_id: str
    ) -> Tuple[bool, int]:
        """
        检查帧列表的连续性

        Args:
            frames: 帧列表
            expected_start: 期望的起始帧号
            segment_frames: 期望的帧数量
            logger: 日志记录器
            device_id: 摄像头 ID    

        Returns:
            Tuple[bool, int]: (是否连续, 下一窗口起始帧号)
        """
        if not frames:

            logger.warning(f"[{device_id}] No frames found")

            return False, expected_start + segment_frames - 1

        expected_frame = expected_start

        for frame in frames:

            frameno = frame["frameno"]

            if frameno != expected_frame:

                logger.warning(f"[{device_id}] Frame break at {expected_frame}")

                return False, expected_frame

            expected_frame += 1

        if len(frames) != segment_frames:

            logger.warning(f"[{device_id}] Insufficient frames {len(frames)}/{segment_frames}")

            return False, expected_frame

        return True, expected_frame - 1