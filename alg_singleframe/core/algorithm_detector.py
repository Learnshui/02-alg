#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理摄像头算法检测的主流程
1.获取算法计算路径，计算窗口状态
2.获取数据、检查帧数据连续性
3.进入算法计算路径核验模块（帧内、帧间计算）

"""
import json
import time

from ..manager import WindowManager


class AlgorithmDetector:

    def __init__(
            self,
            device_id,
            start_frame,
            redis_service,
            processor,
            alert_service,
            required_algorithms,
            retry_config,
            algorithm_config,
            alg_required_config,
            logger
    ):

        self.start_frame = start_frame

        self.device_id = device_id

        self.redis_service = redis_service

        self.processor = processor

        self.alert_service = alert_service

        self.retry_config = retry_config

        self.required_algorithms = required_algorithms

        self.algorithm_config = algorithm_config

        self.alg_required_config = alg_required_config

        self.logger = logger

    def process(self, stop_event=None):

        self.logger.info("=" * 50)

        self.logger.info(f"[{self.device_id}] Start algorithms {self.required_algorithms}")

        window_start = WindowManager.get_state(self.device_id, self.start_frame)
        self.logger.info(f"[{self.device_id}] Get frame start:{window_start}")

        window_end = window_start

        frames = []

        max_retries = self.retry_config.get("max_retries", 5)

        retry_interval = self.retry_config.get("retry_interval", 2)

        for retry in range(max_retries):
            if stop_event and stop_event.is_set():
                self.logger.info(f"[{self.device_id}] Stop event received, exiting {self.required_algorithms} loop")
                return None

            frames = self.redis_service.get_frames(self.device_id, window_start, window_end)

            if frames:
                break
            self.logger.warning(f"[{self.device_id}] Get frames failed, retry {retry+1}/{max_retries}")
            time.sleep(retry_interval)
        total_satisfied_config = {}
        # self.required_algorithms = self.required_algorithms*3
        segment_satisfied = False
        if frames:
            
            for i in range(len(self.required_algorithms)):
                
                segment_satisfied, matched_box, fdfs = self.processor.evaluate_segment(frames, self.alg_required_config[self.required_algorithms[i]], self.required_algorithms[i])
            
                self.logger.info(f"[{self.device_id}] Algorithm={self.required_algorithms[i]}, segment_satisfied={segment_satisfied}")

                if segment_satisfied:
                    total_satisfied_config[self.required_algorithms[i]] = matched_box
        else:
            self.logger.warning(f"[{self.device_id}] Get frames failed, skip")
        
        window_start =  window_end + 1

        self.logger.info(f"[{self.device_id}] Get window_start:{window_start}")
        
        if total_satisfied_config:

            self.logger.warning(f"[{self.device_id}] ALERT TRIGGERED")

            payload = self.alert_service.send(self.device_id, total_satisfied_config, fdfs)

            WindowManager.set_state(self.device_id, window_start)

            return payload

        WindowManager.set_state(self.device_id, window_start)

        return {
            "status": "continue",
            "window_start": window_start,
            "segment_satisfied": segment_satisfied
        }
