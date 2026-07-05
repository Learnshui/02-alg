import requests

url = 'http://192.168.160.219:28083/stop_all'


resp = requests.post(url)
print(resp.status_code, resp.text)