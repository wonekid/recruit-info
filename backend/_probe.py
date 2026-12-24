"""临时探测脚本"""
import re
import requests

H = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

# DeepSeek 招聘站
r = requests.get("https://talent.deepseek.com/", headers=H, timeout=12)
print("[DeepSeek招聘]", r.status_code, len(r.text), r.url)
print("[DeepSeek脚本]", re.findall(r'<script[^>]+src=["\']([^"\']+)', r.text)[:12])
print("[DeepSeek片段]", r.text[:600].replace("\n", " "))

# 国聘 JS 中 vMe 和 Et 定义
js = requests.get("https://www.iguopin.com/assets/index-CENwYq3z.js", headers=H, timeout=15).text
for pat in [r'vMe', r'function o5', r'o5=', r'baseURL', r'/api/jobs/v3/list']:
    matches = list(re.finditer(pat, js))
    print(f"[国聘 {pat}] count={len(matches)}")
    for m in matches[:2]:
        print("  ", js[max(0, m.start()-180):m.start()+220].replace("\n", " "))
