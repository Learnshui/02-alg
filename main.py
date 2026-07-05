#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
算法任务调度主服务
Flask Web API，5个接口：start_device、stop_device、start_all、stop_all、status
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify
from gevent.pywsgi import WSGIServer
from logger_manager import get_logger
from thread_manager import (
    is_device_running,
    start_device_threads,
    stop_device_threads,
    stop_all_devices,
    get_device_status
)
from algorithm_dispatcher import AlgorithmDispatcher
from config_loader import ConfigLoader

app = Flask(__name__)
logger = get_logger()

ERROR_CODES = {
    "SUCCESS": 200,
    "ALREADY_RUNNING": 300,
    "NOT_RUNNING": 301,
    "BAD_REQUEST": 400,
    "THREAD_START_FAILED": 500,
    "STOP_FAILED": 501
}


def make_response(code: int, msg) -> tuple:
    """
    统一响应格式封装

    Args:
        code: 业务码
        msg: 消息
        data: 可选数据
        http_status: 可选HTTP状态码，默认根据code映射

    Returns:
        (Response, http_status)
    """
    body = {"code": code, "msg": msg}
    
    # HTTP状态码映射：业务码>=400或特殊码时使用对应HTTP状态码
    if code >= 500:
        status = 500
    elif code == 400:
        status = 400
    elif code <= 301:
        status = 200
    else:
        status = 200

    return jsonify(body), status


@app.route("/start_device", methods=["POST"])
def start_device():
    data = None
    try:
        start_time = time.time()
        data = request.get_json()
        if not data:
            logger.warning("[start_device] No JSON body")
            return make_response(ERROR_CODES["BAD_REQUEST"], "No JSON body")

        device_id = data.get("device_id", "")
        if not device_id:
            logger.warning("[start_device] Missing device_id")
            return make_response(ERROR_CODES["BAD_REQUEST"], "Missing device_id")

        logger.info(f"[start_device] Received start request for {device_id}")

        algorithms = data.get("algorithms", "")
        if not algorithms:
            logger.warning(f"[{device_id}] Missing algorithms")
            return make_response(ERROR_CODES["BAD_REQUEST"], "Missing algorithms")

        start_frame = data.get("start_frame", 1)
        if not isinstance(start_frame, int) or start_frame < 0:
            logger.warning(f"[{device_id}] Invalid start_frame: {start_frame}")
            return make_response(ERROR_CODES["BAD_REQUEST"], "Invalid start_frame, must be non-negative integer")

        if is_device_running(device_id):
            logger.info(f"[{device_id}] already running")
            return make_response(ERROR_CODES["ALREADY_RUNNING"], f"{device_id} is already running")

        dispatcher = AlgorithmDispatcher()
        threads_info = dispatcher.dispatch(algorithms, device_id, start_frame)

        if not threads_info:
            logger.warning(f"[{device_id}] No valid threads to start")
            return make_response(ERROR_CODES["BAD_REQUEST"], "No valid threads to start")

        success = start_device_threads(device_id, threads_info, start_time)

        if not success:
            logger.error(f"[{device_id}] Failed to start device")
            return make_response(ERROR_CODES["THREAD_START_FAILED"], f"{device_id} start failed")

        logger.info(f"[{device_id}] started successfully")
        return make_response(ERROR_CODES["SUCCESS"], f"{device_id} started successfully")

    except Exception as e:
        device_id = data.get("device_id", "") if data else ""
        logger.exception(f"[{device_id}] start_device error: {e}")
        return make_response(ERROR_CODES["BAD_REQUEST"], str(e))


@app.route("/stop_device", methods=["POST"])
def stop_device():
    data = None
    try:
        data = request.get_json()
        if not data:
            logger.warning("[stop_device] No JSON body")
            return make_response(ERROR_CODES["BAD_REQUEST"], "No JSON body")

        device_id = data.get("device_id", "")
        if not device_id:
            logger.warning("[stop_device] Missing device_id")
            return make_response(ERROR_CODES["BAD_REQUEST"], "Missing device_id")

        logger.info(f"[stop_device] Received stop request for {device_id}")

        if not is_device_running(device_id):
            logger.info(f"[{device_id}] not running")
            return make_response(ERROR_CODES["NOT_RUNNING"], f"{device_id} not running")

        success = stop_device_threads(device_id)

        if not success:
            logger.error(f"[{device_id}] Failed to stop device")
            return make_response(ERROR_CODES["STOP_FAILED"], f"{device_id} stop failed")

        logger.info(f"[{device_id}] stopped successfully")
        return make_response(ERROR_CODES["SUCCESS"], f"{device_id} stopped successfully")

    except Exception as e:
        device_id = data.get("device_id", "") if data else ""
        logger.exception(f"[{device_id}] stop_device error: {e}")
        return make_response(ERROR_CODES["BAD_REQUEST"], str(e))


@app.route("/start_all", methods=["POST"])
def start_all():
    data = None
    try:
        start_time = time.time()
        data = request.get_json()
        if not data:
            logger.warning("[start_all] No JSON body")
            return make_response(ERROR_CODES["BAD_REQUEST"], "No JSON body")

        devices = data.get("devices", [])
        if not devices:
            logger.warning("[start_all] No devices provided")
            return make_response(ERROR_CODES["BAD_REQUEST"], "No devices provided")

        logger.info(f"[start_all] Received start_all request for {len(devices)} devices")

        results = []
        success_count = 0
        fail_count = 0
        skip_count = 0

        for device in devices:
            device_id = device.get("device_id", "")
            algorithms = device.get("algorithms", [])
            start_frame = device.get("start_frame", 1)

            item_result = {"device_id": device_id}

            if not device_id:
                item_result["status"] = "skipped"
                item_result["reason"] = "missing device_id"
                skip_count += 1
                results.append(item_result)
                continue

            if not algorithms:
                item_result["status"] = "skipped"
                item_result["reason"] = "missing algorithms"
                skip_count += 1
                results.append(item_result)
                continue

            if is_device_running(device_id):
                item_result["status"] = "skipped"
                item_result["reason"] = "already running"
                skip_count += 1
                results.append(item_result)
                continue

            try:
                dispatcher = AlgorithmDispatcher()
                threads_info = dispatcher.dispatch(algorithms, device_id, start_frame)

                if not threads_info:
                    item_result["status"] = "failed"
                    item_result["reason"] = "No valid threads to start"
                    fail_count += 1
                    results.append(item_result)
                    continue

                success = start_device_threads(device_id, threads_info, start_time)
                if success:
                    item_result["status"] = "started"
                    success_count += 1
                else:
                    item_result["status"] = "failed"
                    item_result["reason"] = "thread start failed"
                    fail_count += 1

            except Exception as e:
                logger.exception(f"[{device_id}] start_all device error: {e}")
                item_result["status"] = "failed"
                item_result["reason"] = str(e)
                fail_count += 1

            results.append(item_result)

        summary = {
            "total": len(devices),
            "success": success_count,
            "failed": fail_count,
            "skipped": skip_count
        }

        logger.info(f"[start_all] completed: {summary}")

        if success_count != len(devices):
            return make_response(ERROR_CODES["THREAD_START_FAILED"], f"{fail_count} devices failed to start, summary: {summary}, results: {results}")
        else:
            return make_response(ERROR_CODES["SUCCESS"], f"{success_count} devices started successfully")

    except Exception as e:
        logger.exception(f"[start_all] start_all error: {e}")
        return make_response(ERROR_CODES["BAD_REQUEST"], str(e))


@app.route("/stop_all", methods=["POST"])
def stop_all():
    try:
        logger.info("[stop_all] Received stop_all request")
        stopped_count = stop_all_devices()
        logger.info(f"[stop_all] stop_all request completed, {stopped_count} devices stopped")
        return make_response(ERROR_CODES["SUCCESS"], f"{stopped_count} devices stopped successfully")

    except Exception as e:
        logger.exception(f"[stop_all] stop_all error: {e}")
        return make_response(ERROR_CODES["STOP_FAILED"], str(e))


@app.route("/status", methods=["GET"])
def status():
    device_id = request.args.get("device_id")
    if device_id:
        logger.info(f"[{device_id}] Received status request")
        info = get_device_status(device_id)
        if info:
            return make_response(ERROR_CODES["SUCCESS"], info)
        return make_response(ERROR_CODES["BAD_REQUEST"], "Device not found")

    from thread_manager import device_tasks
    logger.info("[status] Received status request for all devices")
    all_status = {cid: get_device_status(cid) for cid in device_tasks.keys()}
    return make_response(ERROR_CODES["SUCCESS"], all_status)


if __name__ == "__main__":
    logger.info("[main] Starting Algorithm Scheduler Service")
    try:
        server_config = ConfigLoader.get_server_config()
        host = server_config["host"]
        port = server_config["port"]
    except Exception as e:
        logger.exception("[main] load_config error: {e}")
        exit(1)

    logger.info(f"[main] Starting WSGI Server on {host}:{port}")
    http_server = WSGIServer((host, port), app)
    try:
        http_server.serve_forever()
    except KeyboardInterrupt:
        logger.info("[main] Shutting down...")
        http_server.stop()
