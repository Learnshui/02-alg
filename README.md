# 算法任务调度与摄像头智能分析管理系统

## 项目概述

本项目实现算法任务调度主服务，负责摄像头算法任务的生命周期管理。

系统通过 Web API 接收摄像头和算法配置，根据不同算法类型自动创建对应线程，并调用具体算法程序执行。

## 目录结构

```
project
├── main.py                    # Flask API 入口
├── thread_manager.py          # 线程管理
├── algorithm_dispatcher.py    # 算法调度
├── config_loader.py           # 配置加载
├── logger_manager.py          # 日志管理
├── config.yaml                # 配置文件
├── requirements.txt           # 依赖
├── alg_ry_zlwsj/              # 走路玩手机
├── alg_ry_csjwsj/             # 长时间玩手机
└── alg_singleframe/           # 单帧共享算法
```

## API 接口

### 启动摄像头
```
POST /start_device
{
    "device_id": "device_001",
    "start_frame": 1,
    "algorithms": [
        {
            "name": "alg_ry_csjwsj",
            "parameters": {...}
        }
    ]
}
```
```json
# 启动摄像头示例
{
"device_id": "192.168.5.27",
    "start_frame": 1,
    "algorithms": [
        {
            "name": "alg_ry_csjwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.7,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps":1
                }
                }
        },
        {
            "name": "alg_ry_zlwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.5,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps":1
                }
            }
        },
        {
            "name": "alg_ry_wcgz",
            "parameters": {
                "intra_threshold": [0.02]
            }
        },
        {
            "name": "alg_ry_wpdkz",
            "parameters": {
                "intra_threshold": [0.01]
            }
        }
    ]
}
```

### 停止摄像头
```
POST /stop_device
{
    "device_id": "device_001"
}
```
```json
# 停止摄像头示例
{
    "device_id": "192.168.5.27"
}
```
### 启动所有摄像头
```
POST /start_all
{
    "devices": [
        {"device_id": "device_001", "algorithms": [...], "start_frame": 1},
        {"device_id": "device_002", "algorithms": [...], "start_frame": 1}
    ]
}
```
```json
# 启动所有摄像头示例
{
"devices": [
    {"device_id": "192.168.5.27",
    "start_frame": 1,
    "algorithms": [
        {
            "name": "alg_ry_csjwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.7,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps":1
                }
                }
        },
        {
            "name": "alg_ry_zlwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.5,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps":1
                }
            }
        },
        {
            "name": "alg_ry_wcgz",
            "parameters": {
                "intra_threshold": [0.02]
            }
        },
        {
            "name": "alg_ry_wpdkz",
            "parameters": {
                "intra_threshold": [0.01]
            }
        }
    ]},
    {"device_id": "192.168.5.28",

     "start_frame": 1,

     "algorithms": [
        {
            "name": "alg_ry_csjwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.7,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps":1
                }
                }
        },
        {
            "name": "alg_ry_zlwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.5,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps":1
                }
            }
        },
        {
            "name": "alg_ry_wcgz",
            "parameters": {
                "intra_threshold": [0.02]
            }
        },
        {
            "name": "alg_ry_wpdkz",
            "parameters": {
                "intra_threshold": [0.01]
            }
        }
    ]},
    {"device_id": "192.168.5.29",
    "start_frame": 1,
    "algorithms": [
        {
            "name": "alg_ry_csjwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.7,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps":1
                }
                }
        },
        {
            "name": "alg_ry_zlwsj",
            "parameters": {
                "intra_threshold": [0.02],
                "inter_threshold": 0.5,
                "window": {
                    "duration_seconds": 60,
                    "segment_count": 2,
                    "segment_threshold": 0.2,
                    "fps":1
                }
            }
        },
        {
            "name": "alg_ry_wcgz",
            "parameters": {
                "intra_threshold": [0.02]
            }
        },
        {
            "name": "alg_ry_wpdkz",
            "parameters": {
                "intra_threshold": [0.01]
            }
        }
    ]
    }
    ]
}

```

### 停止所有摄像头
```
POST /stop_all
```
### 查询摄像头状态

```
GET /status
```
```json
 /status 接口是 GET 请求，调用方式：
                                                                                                                    
  curl http://localhost:8083/status?device_id=192.168.5.27                                                                                                  
  或浏览器直接访问：
  http://localhost:8083/status?device_id=192.168.5.27
  查询所有设备
  curl http://localhost:8083/status
  返回示例

  {
      "code": 200,
      "data": {
          "192.168.5.27": {
              "device_id": "192.168.5.27",
              "running": true,
              "total_threads": 3,
              "alive_threads": 3,
              "thread_names": [
                  "192.168.5.27_alg_ry_csjwsj",
                  "192.168.5.27_alg_ry_zlwsj",
                  "192.168.5.27_alg_singleframe"
              ]
          }
      }
  }

  Python 调用示例:

  import requests

  # 单设备
  resp = requests.get("http://localhost:8083/status", params={"device_id": "192.168.5.27"})
  print(resp.json())

  # 所有设备
  resp = requests.get("http://localhost:8083/status")
  print(resp.json())
``` 

## 错误码

| 错误码 | 含义 |
|--------|------|
| 200 | 成功 |
| 300 | 设备已在运行 |
| 301 | 设备未运行 |
| 400 | JSON 格式错误或参数缺失 |
| 500 | 线程启动失败 |
| 501 | 设备停止失败 |

{"code": 200, "msg": "success"}

## 运行

```bash
export REDIS_PASSWORD="your redis password"
python main.py
```

## 日志

所有日志文件统一位于项目最外层 `logs/log_YYYYMMDD.log`
---

## 模块函数说明

### logger_manager.py

#### `get_logger(name: str = "algorithm_scheduler") -> logging.Logger`
获取共享的 logger 实例，单例模式。
- **返回**: `logging.Logger` 对象，写入 `logs/log_YYYYMMDD.log`

---

### config_loader.py

#### `ConfigLoader.load_config(config_path: str = None) -> Dict[str, Any]`
加载 config.yaml 配置文件。
- **返回**: 完整配置字典，包含 `Algorithms`、`redis`、`alert` 等配置项

#### `ConfigLoader.get_algorithm_config(algorithm_name: str, api_params: Dict = None) -> Dict[str, Any]`
获取指定算法的配置，合并 API 参数覆盖默认配置。
- **输入**:
  - `algorithm_name`: 算法名称，如 `"alg_ry_csjwsj"`
  - `api_params`: 可选，API 传入的参数，会覆盖默认配置
- **返回**: 算法配置字典，格式如下：
```python
{
    "alg_name": "alg_ry_csjwsj",
    "labels": {
        "labels_required": ["ry_wsj", "person"],
        "labels_required_any": ["ry_wcaqm", "ry_wcgz"],
        "labels_exclude": ["ry_xb"]
    },
    "intra_rule": {
        "intra_labels": ["person", "ry_wsj", "person", "ry_wcaqm"],
        "intra_threshold": [0.01, 0.23]
    },
    "inter_rule": {
        "inter_labels": ["ry_wsj"],
        "inter_threshold": 0.8
    },
    "window_rule": {
        "duration_seconds": 600,
        "segment_count": 10,
        "segment_threshold": 0.2,
        "fps": 30
    },
    "person_count_threshold": 10,
    "target_size_filter": {
        "min_width": 60,
        "min_height": 60,
        "max_width": 160,
        "max_height": 160
    }
}
```

#### `ConfigLoader._merge_config(default_config: Dict, api_config: Dict) -> Dict`
内部方法，合并默认配置和 API 参数。
- **返回**: 合并后的配置字典

#### `ConfigLoader.get_independent_algorithm_config(algorithm_name: str, api_params: Dict = None) -> Dict`
获取独立线程算法的扁平化配置格式，用于 `alg_ry_zlwsj`、`alg_ry_csjwsj` 等独立算法。
- **返回**: 扁平化配置字典，格式如下：
```python
{
    "alg_name": "alg_ry_csjwsj",
    "labels_required": ["ry_wsj", "person"],
    "labels_required_any": ["ry_wcaqm", "ry_wcgz"],
    "labels_exclude": ["ry_xb"],
    "intra_labels": ["person", "ry_wsj", "person", "ry_wcaqm"],
    "intra_threshold": [0.01, 0.23],
    "inter_labels": ["ry_wsj"],
    "inter_threshold": 0.8,
    "duration_seconds": 600,
    "segment_count": 10,
    "segment_threshold": 0.2,
    "fps": 30,
    "person_count_threshold": 10,
    "min_width": 60,
    "min_height": 60,
    "max_width": 160,
    "max_height": 160
}
```

#### `ConfigLoader.get_singleframe_algorithm_config(algorithm_name: str, api_params: Dict = None) -> Dict`
获取单帧共享线程算法的嵌套配置格式，用于 `alg_ry_xy`、`alg_ry_wcaqm`、`alg_ry_wcgz` 等共享算法。
- **返回**: 嵌套配置字典，格式如下：
```python
{
    "labels_required": ["ry_wcaqm", "person"],
    "intra_labels": ["person", "ry_wcaqm"],
    "intra_threshold": [0.01],
    "person_count_threshold": 10,
    "min_width": 60,
    "min_height": 60,
    "max_width": 160,
    "max_height": 160
}
```

---

### algorithm_dispatcher.py

算法类型由本地默认配置和 API 参数覆盖后的最终配置决定：
- 同时存在且有效的 `duration_seconds`、`segment_count`、`segment_threshold`、`fps` 时，作为并行算法按 `{name}.app.application` 动态加载
- 窗口四参数缺失或无效时，进入 `alg_singleframe.app.application` 共享线程

#### `AlgorithmDispatcher.dispatch(algorithms, device_id, start_frame, api_params) -> List[Dict]`
将算法列表分发到独立线程或共享线程。
- **输入**:
  - `algorithms`: API 传入的算法列表，如 `[{name: "alg_ry_csjwsj", parameters: {...}}]`
  - `device_id`: 摄像头 ID
  - `start_frame`: 起始帧号
  - `api_params`: 完整的 API 请求体（用于参数覆盖）
- **返回**: 线程信息列表，每个元素格式如下：
```python
# 独立算法 - alg_ry_csjwsj（扁平化格式）
{
    "name": "alg_ry_csjwsj",
    "type": "independent",
    "config": {
        "alg_name": "alg_ry_csjwsj",
        "labels_required": ["ry_wsj", "person"],
        "labels_required_any": ["ry_wcaqm", "ry_wcgz"],
        "labels_exclude": ["ry_xb"],
        "intra_labels": ["person", "ry_wsj", "person", "ry_wcaqm"],
        "intra_threshold": [0.01, 0.23],
        "inter_labels": ["ry_wsj"],
        "inter_threshold": 0.8,
        "duration_seconds": 600,
        "segment_count": 10,
        "segment_threshold": 0.2,
        "fps": 30,
        "person_count_threshold": 10,
        "min_width": 60,
        "min_height": 60,
        "max_width": 160,
        "max_height": 160
    },
    "device_id": "device_001",
    "start_frame": 1
}

# 独立算法 - alg_ry_zlwsj
{
    "name": "alg_ry_zlwsj",
    "type": "independent",
    "config": {
        "alg_name": "alg_ry_zlwsj",
        "labels": {
            "labels_required": ["ry_wsj", "person"]
        },
        "intra_rule": {
            "intra_labels": ["person", "ry_wsj"],
            "intra_threshold": [0.01]
        },
        "inter_labels": ["ry_wsj"],
        "inter_threshold": 0.5,
        "duration_seconds": 2,
        "segment_count": 2,
        "segment_threshold": 0.1,
        "fps": 30
    },
    "device_id": "device_001",
    "start_frame": 1
}

# 单帧共享算法（多个算法合并为一个线程，嵌套格式）
{
    "name": "alg_singleframe",
    "type": "singleframe",
    "config": {
        "alg_ry_wcaqm": {
            "labels_required": ["ry_wcaqm", "person"],
            "intra_labels": ["person", "ry_wcaqm"],
            "intra_threshold": [0.01],
            "person_count_threshold": 10,
            "min_width": 60,
            "min_height": 60,
            "max_width": 160,
            "max_height": 160
        },
        "algorithms": ["alg_ry_wcaqm"]  # 包含的算法列表
    },
    "device_id": "device_001",
    "start_frame": 1,
    "algorithms": ["alg_ry_wcaqm"]
}
```

**config 字段说明**：

**独立线程 config（扁平化格式）**：
- `alg_name`: 算法标识名称
- `labels_required`: 必须同时存在的标签列表
- `labels_required_any`: 至少存在一个的标签列表
- `labels_exclude`: 必须不存在的标签列表
- `intra_labels`: 帧内检测的标签列表
- `intra_threshold`: 帧内阈值列表
- `inter_labels`: 帧间检测的标签列表
- `inter_threshold`: 帧间阈值
- `duration_seconds`: 窗口持续时间（秒）
- `segment_count`: 分段数量
- `segment_threshold`: 每段阈值
- `fps`: 帧率
- `person_count_threshold`: 人脸检测阈值
- `min_width`, `min_height`, `max_width`, `max_height`: 目标尺寸过滤

**单帧共享线程 config（嵌套格式，按算法名分）**：
- key 为算法名称（如 `alg_ry_wcaqm`）
- value 为该算法的配置，与上述扁平化字段相同

#### `AlgorithmDispatcher.create_thread(thread_info, stop_event) -> threading.Thread`
创建算法线程。
- **输入**:
  - `thread_info`: `dispatch()` 返回的线程信息
  - `stop_event`: `threading.Event` 对象，用于停止线程
- **返回**: `threading.Thread` 对象

---

### thread_manager.py

#### `device_tasks: Dict`
全局字典，存储摄像头任务信息：
```python
{
    "device_001": {
        "threads": [thread1, thread2],      # 线程对象列表
        "events": [stop_event1, stop_event2],  # 停止事件列表
        "thread_info": [...]                # 线程信息（来自 dispatch）
    }
}
```

#### `is_device_running(device_id: str) -> bool`
检查摄像头是否正在运行。
- **返回**: `True` 表示有存活的线程，`False` 表示未运行或不存在

#### `start_device_threads(device_id: str, threads_info: List[Dict]) -> bool`
为摄像头创建并启动线程。

**核心逻辑详解**：
```python
threads = []
events = []

for info in threads_info:
    stop_event = threading.Event()  # 每个算法创建一个停止事件
    try:
        thread = _dispatcher.create_thread(info, stop_event)  # 创建线程
        threads.append(thread)
        events.append(stop_event)
    except Exception as e:
        logger.error(f"Failed to create thread for {info.get('name', 'unknown')}: {e}")
        # 失败时清理已创建的线程
        for t, e in zip(threads, events):
            e.set()  # 发送停止信号
        for t in threads:
            t.join(timeout=5)  # 等待线程退出
        return False

device_tasks[device_id] = {
    "threads": threads,
    "events": events,
    "thread_info": threads_info
}

for thread in threads:
    thread.start()  # 启动所有线程
```

- **返回**: `True` 表示成功，`False` 表示失败

#### `stop_device_threads(device_id: str) -> bool`
停止摄像头的所有算法线程。
- **返回**: `True` 表示成功（无论是否存在），`False` 表示异常

#### `stop_all_devices() -> int`
停止所有摄像头。
- **返回**: 停止的摄像头数量

#### `get_device_status(device_id: str) -> Optional[Dict]`
获取摄像头状态。
- **返回**:
```python
{
    "device_id": "device_001",
    "running": True,
    "total_threads": 2,
    "alive_threads": 2,
    "thread_names": ["device_001_alg_ry_csjwsj", "device_001_alg_ry_zlwsj"]
}
```
如果摄像头不存在返回 `None`。

---

### main.py

#### 路由函数

| 路由 | 方法 | 功能 |
|------|------|------|
| `/start_device` | POST | 启动单个摄像头 |
| `/stop_device` | POST | 停止单个摄像头 |
| `/start_all` | POST | 启动多个摄像头 |
| `/stop_all` | POST | 停止所有摄像头 |
| `/status` | GET | 查询摄像头状态 |

#### API 返回格式
所有 API 返回统一的 JSON 格式：
```json
{
    "code": 200,
    "msg": "device_001 started successfully"
}
```

#### 错误码含义
| 错误码 | 含义 | 典型场景 |
|--------|------|----------|
| 200 | 成功 | 操作成功完成 |
| 300 | 摄像头已在运行 | 启动已启动的摄像头 |
| 301 | 摄像头未运行 | 停止未启动的摄像头 |
| 400 | 请求格式错误 | 缺少必需字段、JSON 解析失败 |
| 500 | 线程启动失败 | 算法模块加载失败、线程创建失败 |
| 501 | 停止失败 | 停止操作执行失败 |

## 算法说明示例
- `alg_ry_jj`: 聚集，标签判断、数量判断、窗口规则（无帧内和帧间），需注意低耦合
- `alg_ry_wcaqm`: 未穿安全帽，标签判断、帧内判断（无帧间判断和窗口规则）
- `alg_ry_wcgz`: 未穿工装，标签判断、帧内判断（无帧间判断和窗口规则）
- `alg_ry_zlwsj`: 走路玩手机，标签判断、帧内判断、帧间判断、窗口判断
- `alg_ry_csjwsj`: 长时间玩手机，标签判断、帧内判断、帧间判断、窗口判断
