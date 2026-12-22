import urllib.request

url = 'http://localhost:8080/outputs/reports/pilot_images/layout_000__layout_000_view_00__light_0_haze_0.png'
try:
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as resp:
        data = resp.read()
        ct = resp.headers.get('Content-Type')
        print(f'OK: {len(data)} bytes, Content-Type: {ct}')
except Exception as e:
    print(f'ERROR: {e}')

# Also test the review tool HTML
try:
    req = urllib.request.Request('http://localhost:8080/perception/annotation_review_tool/review_tool.html')
    with urllib.request.urlopen(req) as resp:
        data = resp.read()
        print(f'Review tool HTML OK: {len(data)} bytes')
except Exception as e:
    print(f'Review tool HTML ERROR: {e}')
