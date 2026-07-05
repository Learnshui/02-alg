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
            retry_config,
            algorithm_config,
            has_intra,
            has_inter,
            logger
    ):

        self.device_id = device_id

        self.start_frame = start_frame

        self.redis_service = redis_service

        self.processor = processor

        self.alert_service = alert_service

        self.retry_config = retry_config

        self.algorithm_config = algorithm_config

        self.has_intra = has_intra

        self.has_inter = has_inter

        self.logger = logger

    def _calc_segment(self):

        if self.has_inter:

            segment_frames = (
                self.algorithm_config["duration_seconds"]
                * self.algorithm_config["fps"]
                // self.algorithm_config["segment_count"]
            )

            segment_count = (
                self.algorithm_config["segment_count"]
            )

        else:

            segment_frames = 1

            segment_count = 1

        return segment_frames, segment_count

    def process(self, stop_event=None):

        self.logger.info("=" * 50)

        window_start, window_subnum = WindowManager.get_state(self.device_id, self.start_frame)

        segment_frames, segment_count = self._calc_segment()

        window_end = window_start + segment_frames - 1

        self.logger.info(f"[{self.device_id}] window_enabled:{self.has_inter}, Window: [{window_start}, {window_end}], window_subnum={window_subnum}")


        frames = []

        is_continuous = False

        missing_frameno = 0

        max_retries = self.retry_config.get("max_retries", 5)

        retry_interval = self.retry_config.get("retry_interval", 5)

        for retry in range(max_retries):
            if stop_event and stop_event.is_set():
                self.logger.info(f"[{self.device_id}] Stop event received, exiting {self.algorithm_config['alg_name']} loop")
                return None

            frames = self.redis_service.get_frames(self.device_id, window_start, window_end)
            

            is_continuous, missing_frameno = WindowManager.check_continuity( frames, window_start, segment_frames, self.logger, self.device_id )

            if is_continuous:
                break
            self.logger.warning(f"[{self.device_id}] Retry {retry+1}/{max_retries},missing_frameno:{missing_frameno}")
            time.sleep(retry_interval)

        if not is_continuous:

            window_start = missing_frameno + 1
        
            window_subnum = 0

            WindowManager.set_state(self.device_id, window_start, window_subnum)
            
            self.logger.info(f"[{self.device_id}] Set window_start:{window_start}, window_subnum:{window_subnum}") 

            return {"status": "continue",
                    "message": "frames continuity timeout or insufficient"}

        segment_satisfied, matched_box, fdfs = self.processor.evaluate_segment(frames, self.has_intra, self.has_inter)

        if segment_satisfied:
            window_subnum += 1
        else:
            window_subnum = 0
        self.logger.info(f"[{self.device_id}] segment_satisfied={segment_satisfied}, window_subnum/segment_count={window_subnum}/{segment_count}")
        window_start =  window_end + 1

        if window_subnum >= segment_count:

            self.logger.warning(f"[{self.device_id}] {self.algorithm_config['alg_name']} ALERT TRIGGERED")

            payload = self.alert_service.send(self.device_id, matched_box, fdfs,  self.algorithm_config["alg_name"])

            WindowManager.set_state(self.device_id, window_start, 0)

            return payload

        WindowManager.set_state(self.device_id, window_start, window_subnum)

        return {
            "status": "continue",
            "window_start": window_start,
            "window_subnum": window_subnum,
            "segment_satisfied": segment_satisfied
        }
