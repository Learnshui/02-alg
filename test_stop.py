import requests

url = 'http://192.168.160.219:28083/stop_device'
payload ={
    "device_id": "192.168.5.27"
}


resp = requests.post(url, json=payload)
print(resp.status_code, resp.text)