#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
算法入口模块
控制循环流程起始
"""

import json
import time
import threading

from ..core import load_config, load_config_total
from typing import Optional
from ..services import LoggerService
from ..services import RedisService
from ..services import AlertService

from ..core import AlgorithmProcessor
from ..core import AlgorithmConfigValidator
from ..core import AlgorithmDetector
from ..manager import WindowManager


class Application:

    def __init__(self, algorithm_config, device_id: str, start_frame: int = 1):

        self.device_id = device_id

        self.start_frame = start_frame
        self.algorithm_config = algorithm_config

        self.logger = LoggerService.get_logger(__name__)

        self.config = load_config()

        self.config_total = load_config_total()

        self.redis_service = RedisService(self.config_total["redis"])

        self.alert_service = AlertService(self.config_total["alert"], self.logger)

        validator = AlgorithmConfigValidator(algorithm_config, self.logger, self.device_id)

        self.has_intra, self.has_inter = validator.validate()

        self.processor = AlgorithmProcessor(self.algorithm_config, self.logger, self.device_id)

    def run(self, stop_event: Optional[threading.Event] = None, start_time: float = 0.0):

        max_process_loops = self.config["max_process_loops"]

        self.redis_service.ping()

        alg_name = self.algorithm_config["alg_name"]


        detector = AlgorithmDetector(
            device_id=self.device_id,
            start_frame=self.start_frame,
            redis_service=self.redis_service,
            processor=self.processor,
            alert_service=self.alert_service,
            retry_config=self.config.get("retry",{}),
            algorithm_config=self.algorithm_config,
            has_intra=self.has_intra,
            has_inter=self.has_inter,
            logger=self.logger
        )
        self.logger.info(f"[{self.device_id}] Start process loop, algorithm={alg_name}, has_intra={self.has_intra}, has_inter={self.has_inter}, start_frame={self.start_frame}")

        for loop in range(max_process_loops):
        # while True:
            if stop_event and stop_event.is_set():
                self.logger.info(f"[{self.device_id}] Stop event received, exiting {alg_name} loop")
                break

            try:

                result = detector.process(stop_event)
                if result is None:
                    break
                self.logger.info(
                     f"[{self.device_id}] {json.dumps(result, ensure_ascii=False, indent=2)}"
                )

            except Exception as e:

                self.logger.exception(f"[{self.device_id}] {e}")

                time.sleep(0.5)
        end_time = time.time()
        
        WindowManager.clear_state(self.device_id)
        self.logger.info(f"[{self.device_id}] {alg_name} loop Finished, cost {end_time - start_time} seconds, clear window state")


