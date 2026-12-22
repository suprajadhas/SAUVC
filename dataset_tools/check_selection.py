import json
with open('outputs/reports/pilot_image_selection.json') as f:
    m = json.load(f)
print('Keys:', list(m.keys()))
print('total_selected:', m.get('total_selected'))
print('Number of layouts:', len(m.get('selections', {})))
for k, v in m.get('selections', {}).items():
    print(f'  {k}: split={v.get("split")}, count={v.get("count")}')
