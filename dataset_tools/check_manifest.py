import json
from pathlib import Path

with open('perception/annotation_review_tool/manifest.json') as f:
    m = json.load(f)

print('class_map:', m['class_map'])
print('key types:', [type(k).__name__ for k in m['class_map'].keys()])
print()

# Check layout_013 images
for img in m['images']:
    if 'layout_013' in img['file_name']:
        print(f"{img['file_name']}: split={img['split']}, annots={len(img.get('annotations', []))}")
        for ann in img.get('annotations', []):
            print(f"  class_id={ann.get('class_id')}, name={ann.get('class_name')}, source={ann.get('source')}")
