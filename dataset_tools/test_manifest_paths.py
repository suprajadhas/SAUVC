import json
with open('perception/annotation_review_tool/manifest.json') as f:
    m = json.load(f)
print('Total images:', m['total_images'])
print('All paths start with /:', all(i['image_path'].startswith('/') for i in m['images']))
print('Sample paths:')
for i in m['images'][:3]:
    print(f'  {i["image_path"]}')