#!/usr/bin/env python3
# -*- coding:utf-8 -*-

"""
算法调度模块

负责:
1. 根据配置生成线程任务
2. 创建算法执行线程
"""

import importlib
import threading

from typing import Dict, Any, List

from logger_manager import get_logger
from config_loader import ConfigLoader

logger = get_logger()

class AlgorithmDispatcher:

    def __init__(self):
        logger.info("AlgorithmDispatcher initialized")

    def dispatch(
        self,
        algorithms: List[Dict[str, Any]],
        device_id: str,
        start_frame: int
    ) -> List[Dict[str, Any]]:

        """
        生成算法线程任务
        Returns:
            [
                {
                    name,
                    type,
                    config,
                    device_id,
                    start_frame
                }
            ]
        """

        independent_configs, singleframe_configs = ConfigLoader.build_algorithm_configs(algorithms, device_id)

        threads_info = []

        # ======================
        # independent算法
        # ======================

        for alg_name, config in independent_configs.items():

            threads_info.append(
                {
                    "name": alg_name,
                    "type": "independent",
                    "config": config,
                    "device_id": device_id,
                    "start_frame": start_frame
                }
            )

            logger.info(f"[{device_id}] Prepare independent algorithm: {alg_name}")

        # ======================
        # singleframe共享线程
        # ======================

        if singleframe_configs:

            algorithms = list(singleframe_configs.keys())

            # singleframe_config = {
            #     "algorithms": algorithms,
            #     "configs": singleframe_configs}
            threads_info.append(
                {
                    "name": "alg_singleframe",
                    "type": "singleframe",
                    "config": singleframe_configs,
                    "device_id": device_id,
                    "start_frame": start_frame,
                    "algorithms": algorithms
                }
            )


            logger.info(f"[{device_id}] Prepare singleframe algorithms: {algorithms}")

        return threads_info



    @staticmethod
    def create_thread(thread_info: Dict[str, Any],stop_event: threading.Event,start_time: float = 0.0) -> threading.Thread:

        name = thread_info["name"]
        alg_type = thread_info["type"]
        device_id = thread_info["device_id"]

        # logger.info(f"[{device_id}] Creating thread for {alg_type}: {name}")

        try:

            module_path = "alg_singleframe.app.application" if alg_type == "singleframe" else f"{name}.app.application"


            module = importlib.import_module(module_path)

            Application = module.Application

            if alg_type == "singleframe":

                app = Application(
                    algorithm_config=thread_info["config"],
                    device_id=device_id,
                    algorithms=thread_info["algorithms"],
                    start_frame=thread_info["start_frame"]
                )

            else:

                app = Application(
                    algorithm_config=thread_info["config"],
                    device_id=device_id,
                    start_frame=thread_info["start_frame"]
                )

            def run():

                try:
                    app.run(stop_event, start_time)
                except Exception as e:

                    logger.exception(f"[{device_id}] {name} crashed:{e}")

            thread = threading.Thread(target=run, name=f"{device_id}_{name}")

            logger.info(f"[{device_id}] Thread created: {thread.name}")

            return thread

        except Exception as e:

            logger.exception(f"[{device_id}] Create thread failed for {name}:{e}")

            raise
