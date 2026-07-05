#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
算法入口模块
控制循环流程起始
"""

import json
import time
import threading
from typing import Optional, List

from ..core import load_config, load_config_total

from ..services import LoggerService
from ..services import RedisService
from ..services import AlertService

from ..core import AlgorithmProcessor
from ..core import AlgorithmConfigValidator
from ..core import AlgorithmDetector
from ..manager import WindowManager


class Application:

    def __init__(self, algorithm_config, device_id: str, algorithms: List[str], start_frame: int = 1):

        self.algorithms = algorithms

        self.device_id = device_id

        self.algorithm_config = algorithm_config

        self.logger = LoggerService.get_logger(__name__)

        self.config = load_config()

        self.config_total = load_config_total()

        self.start_frame = start_frame

        self.redis_service = RedisService(self.config_total["redis"])

        self.alert_service = AlertService(self.config_total["alert"], self.logger)

        self.validator = AlgorithmConfigValidator(self.algorithm_config, self.logger, self.algorithms, self.device_id)
        

        self.processor = AlgorithmProcessor(self.algorithm_config, self.logger, self.device_id)

    def run(self, stop_event: Optional[threading.Event] = None, start_time: float = 0.0):

        max_process_loops = self.config["max_process_loops"]

        self.redis_service.ping()


        alg_required_config, required_algorithms = self.validator.validate()

        # self.logger.info(f"[{self.device_id}] Required algorithms config: {alg_required_config}")

        self.logger.info(f"[{self.device_id}] Start process loop, device_id={self.device_id}, algorithm={required_algorithms}")
        # while True:
        for loop in range(max_process_loops):
            if stop_event and stop_event.is_set():
                self.logger.info(f"[{self.device_id}] Stop event received, exiting {required_algorithms} loop")
                break

            try:
                detector = AlgorithmDetector(
                device_id=self.device_id,
                start_frame=self.start_frame,
                redis_service=self.redis_service,
                processor=self.processor,
                alert_service=self.alert_service,
                required_algorithms=required_algorithms,
                retry_config=self.config.get("retry",{}),
                algorithm_config=self.algorithm_config,
                alg_required_config = alg_required_config,
                logger=self.logger
            )
                result = detector.process(stop_event)
                if result is None:
                    break
                self.logger.info(
                    f"[{self.device_id}] {json.dumps(result, ensure_ascii=False, indent=2)}"
                )

            except Exception as e:

                self.logger.exception(f"[{self.device_id}] {e}")

                time.sleep(0.5)

        WindowManager.clear_state(self.device_id)
        self.logger.info(f"[{self.device_id}] {required_algorithms} Loop finished, cost time={time.time()-start_time}, clear window state")
