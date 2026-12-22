import json
from collections import Counter

with open('outputs/reports/pilot_image_selection.json') as f:
    sel = json.load(f)

print(f'Total selected: {sel["total_selected"]}')
print(f'Layouts: {sel["layout_split_map"]}')
print()

for layout_id, layout_data in sel['selections'].items():
    split = layout_data['split']
    count = layout_data['count']
    images = layout_data['images']

    neg = sum(1 for i in images if i['negative'])
    non_neg = [i for i in images if not i['negative']]

    cat_counter = Counter()
    for img in non_neg:
        for c in img['categories']:
            cat_counter[c] += 1

    print(f'{layout_id} ({split}): {count} images')
    print(f'  Negative: {neg}')
    print(f'  Non-negative: {len(non_neg)}')
    print(f'  Categories across non-neg: {dict(cat_counter)}')
    for img in images:
        cats = ','.join(img['categories']) if img['categories'] else '(none)'
        print(f'    {img["file_name"].split("/")[-1]} | cats=[{cats}]')
    print()
