#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
线程管理模块
管理 device_tasks 字典，线程创建、停止、状态检查
"""

import threading
import time
from typing import Dict, List, Optional, Any
from logger_manager import get_logger
from algorithm_dispatcher import AlgorithmDispatcher

logger = get_logger()

# Module-level dispatcher instance (stateless, reuse is safe)
_dispatcher = AlgorithmDispatcher()

# Lock for thread-safe access to device_tasks
_device_tasks_lock = threading.Lock()
device_tasks: Dict[str, Dict[str, Any]] = {}


def is_device_running(device_id: str) -> bool:
    with _device_tasks_lock:
        if device_id not in device_tasks:
            logger.debug(f"[{device_id}] not in device_tasks")
            return False

        task_info = device_tasks[device_id]
        threads = task_info.get("threads", [])

        if not threads:
            logger.debug(f"[{device_id}] no threads")
            del device_tasks[device_id]
            return False

        alive_count = sum(1 for t in threads if t.is_alive())
        if alive_count == 0:
            logger.debug(f"[{device_id}] all threads dead, cleaning up")
            del device_tasks[device_id]
            return False

        logger.debug(f"[{device_id}] {alive_count}/{len(threads)} threads alive")
        return True


def start_device_threads(
    device_id: str,
    threads_info: List[Dict[str, Any]],
    start_time: float = 0.0
) -> bool:
    logger.info(f"[{device_id}] Starting device with {len(threads_info)} thread(s)")

    with _device_tasks_lock:
        if device_id in device_tasks:
            logger.warning(f"[{device_id}] already exists in device_tasks")
            return False

    threads = []
    events = []

    for info in threads_info:
        stop_event = threading.Event()
        try:
            thread = _dispatcher.create_thread(info, stop_event, start_time)
            threads.append(thread)
            events.append(stop_event)
        except Exception as e:
            logger.error(f"[{device_id}] Failed to create thread for {info.get('name', 'unknown')}: {e}")
            for t, e in zip(threads, events):
                e.set()
            for t in threads:
                t.join(timeout=5)
            return False

    with _device_tasks_lock:
        device_tasks[device_id] = {
            "threads": threads,
            "events": events,
            "thread_info": threads_info
        }

    for thread in threads:
        thread.start()
        logger.info(f"[{device_id}] Thread started: {thread.name}")

    # 等待线程启动确认
    time.sleep(0.5)

    # 检查是否有线程启动失败
    dead_threads = []
    for thread in threads:
        if not thread.is_alive():
            dead_threads.append(thread.name)

    if dead_threads:
        logger.error(f"[{device_id}] Threads died immediately after start: {dead_threads}")
        # 清理已注册的线程信息
        with _device_tasks_lock:
            if device_id in device_tasks:
                del device_tasks[device_id]
        return False

    logger.info(f"[{device_id}] started successfully with {len(threads)} thread(s)")
    return True


def stop_device_threads(device_id: str) -> bool:
    logger.info(f"[{device_id}] Stopping device")

    with _device_tasks_lock:
        if device_id not in device_tasks:
            logger.warning(f"[{device_id}] not found in device_tasks")
            return False

        task_info = device_tasks[device_id]
        threads = task_info.get("threads", [])
        events = task_info.get("events", [])

        if not threads:
            logger.warning(f"[{device_id}] no threads")
            del device_tasks[device_id]
            return True

    logger.info(f"[{device_id}] Setting stop events for {len(events)} threads")
    for event in events:
        event.set()

    for thread in threads:
        logger.info(
        f"[{device_id}] Waiting thread exit: {thread.name}"
    )
        thread.join(timeout=10)
        if thread.is_alive():
            logger.warning(f"[{device_id}] Thread {thread.name} did not stop gracefully")

    with _device_tasks_lock:
        del device_tasks[device_id]
    logger.info(f"[{device_id}] stopped and removed from device_tasks")
    return True


def stop_all_devices() -> int:
    with _device_tasks_lock:
        count = len(device_tasks)
    logger.info(f"Stopping all devices, count: {count}")

    stopped_count = 0
    with _device_tasks_lock:
        device_ids = list(device_tasks.keys())

    for device_id in device_ids:
        if stop_device_threads(device_id):
            stopped_count += 1

    logger.info(f"Stopped {stopped_count} devices")
    return stopped_count


def get_device_status(device_id: str) -> Optional[Dict[str, Any]]:
    with _device_tasks_lock:
        if device_id not in device_tasks:
            return None

        task_info = device_tasks[device_id]
        threads = task_info.get("threads", [])
        alive_count = sum(1 for t in threads if t.is_alive())

        return {
            "device_id": device_id,
            "running": alive_count > 0,
            "total_threads": len(threads),
            "alive_threads": alive_count,
            "thread_names": [t.name for t in threads]
        }
