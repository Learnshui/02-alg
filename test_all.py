import requests

url = 'http://192.168.160.219:28083/start_all'
payload ={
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
    ]}
    ]
}

resp = requests.post(url, json=payload)
print(resp.status_code, resp.text)
