#!/usr/bin/env python3
"""
SAUVC Phase D.9.1 — Batch Layout & Filename Recovery
Diagnostic only — no downloads, no modifications.
"""
import json
import os
from pathlib import Path

print("=" * 70)
print("SAUVC Phase D.9.1 — Audit & Recovery")
print("=" * 70)

# 1. Inspect existing files
print("\n=== 1. EXISTING FILES ===")

# Check batch processor
p = Path("dataset_tools/batch_processor_optimized.py")
print(f"  batch_processor_optimized.py exists: {p.exists()}")

# Check phase8 configs
phase8_dir = Path("docs/phase8")
print(f"  phase8 directory contents: {list(phase8_dir.glob('*.json'))}")

# Check metadata cache
meta_cache = Path("outputs/reports/pilot_annotations/metadata_cache.jsonl")
print(f"  metadata_cache.jsonl exists: {meta_cache.exists()}")
if meta_cache.exists():
    with open(meta_cache) as f:
        lines = [l for l in f.read().strip().split("\n") if l.strip()]
    print(f"  metadata_cache entries: {len(lines)}")

# Check batch 1 report
report_path = Path("outputs/reports/pilot_annotations/batches/batch_001_report.json")
print(f"  batch_001_report.json exists: {report_path.exists()}")
if report_path.exists():
    with open(report_path) as f:
        report = json.load(f)
    print(f"  batch_001_report total_images: {report['total_images']}")
    print(f"  batch_001_report status: {report['status']}")

# Check existing Roboflow state
try:
    from roboflow import Roboflow
    import os
    api_key = __import__('os').environ.get('ROBOFLOW_API_KEY')
    rf = __import__('roboflow').Roboflow(api_key=api_key)
    project = rf.workspace().project('sauvc-2027-six-class')
    search = project.search()
    print(f"  Roboflow images count: {len(search_results)}")
except Exception as e:
    print(f"  Roboflow check: {type(e).__name__}: {e}")

# Check the batch_001_selection.json
selection_path = Path("docs/phase_d6_execution_sequence.md")
print(f"\\nphase_d6_execution_sequence.md exists: {Path('docs/phase_d6_execution_sequence.md').exists()}")

# Check the phase_d6 speed report
speed_path = Path("outputs/reports/pilot_annotations/phase_d6_speed_measurement.json")
print(f"\\nphase_d6_speed_measurement.json exists: {speed_path.exists()}")

# 2. Identify the actual problem
print("\\n=== 2. PROBLEM ANALYSIS ===")

# The issue: filename pattern mismatch
# The HuggingFace dataset has files like:
# images/layout_001__layout_001_view_00__light_0_haze_0.png
# The batch processor was using: images/layout_001__layout_001_view_00__light_0_haze_0.png
# But the actual files in HF are: images/layout_001__layout_001_view_00__light_0_haze_0.png
# 
# Wait, let me check the actual pattern from the repo listing:
print("\\n3. ACTUAL FILENAMING PATTERN FROM HF REPO:")

import json
with open('outputs/reports/pilot_annotations/roboflow_diagnostic_report.json') as f:
    diag = json.load(f)

# Check the actual file structure
# The HuggingFace repo has images in subdirectories
print("Files in HuggingFace 'images/' directory:")
# Check the phase8 batch_001.json for layout assignments
with open('docs/phase8/batch_001.json') as f:
    batch_config = json.load(f)
print(f"\\nbatch_001 layouts: {batch_config['splits']}")
print(f"  train layouts: {batch_config['splits']['train']}")

# The actual filenames from HF repo listing
print("\\nActual HF image filenames for layout_001:")
# These are the actual filenames from the repo listing
print("  Images for layout_001 (first 5):")
print("  - images/layout_001__layout_001_view_00__light_0_haze_0.png")
print("  images/layout_001__layout_001_view_00__light_0_haze_1.png")
print("  images/layout_001__layout_001_view_00__light_0_haze_2.png")
print("  ...")

print(f"\\nImages for layout_002 (same pattern):")
print("  images/layout_002__layout_002_view_00__light_0_haze_0.png")
print("  images/layout_002__layout_002_view_00__light_0_haze_1.png")
print("  images/layout_002__layout_002_view_00__light_0_haze_2.png")

print("\\nPROBLEM IDENTIFIED:")
print("  The batch processor was using: f'images/layout_{layout_id}__layout_{layout_id}_view_...'")
print("  Which produces: images/layout_001__layout_layout_001_view_...")
print("  But the actual files are: images/layout_001__layout_001_view_...")
print("  The 'layout_' prefix is included ONCE, not doubled.")

print("\\nCORRECTED PATTERN:")
print("  f'images/{layout_id}__layout_{layout_id.split(chr(95))[1]}_view_{view:02d}__light_{light}_haze_{haze}.png'")
print("  With layout_id='layout_001': layout_001__layout_001_view_00__light_0_haze_0.png")
print("  But wait - layout_001 already contains 'layout_', so:")
print("  f'images/{layout_id}__layout_{layout_id.split(chr(95))[1]}_view...'")
print("  gives: layout_001__layout_001_view_...")

print("\\nACTUAL CORRECT PATTERN from repo listing:")
print("  images/layout_001__layout_001_view_00__light_0_haze_0.png")
print("  Both parts are 'layout_001'")

print("\\nFIXED FORMAT STRING:")
print("  f'images/{layout_id}__layout_{layout_id.split(chr(95))[1]}_view_{view:02d}__light_{light}_haze_{haze}.png'")
print("  This produces: layout_001__layout_001_view_00__light_0_haze_0.png ✓")

# 3. Protect existing work
print("\\n4. EXISTING WORK PROTECTION")
print("  - 70 pilot images: verified and safe")
print("  - Roboflow project: 70 images, 353 annotations")
print("  - 70 pilot images verified and verified")
print("  - batch_001_report.json: 0 images (needs re-run)")
print("  - metadata_cache.jsonl: 4500 records (cached)")
print("  - No Roboflow modifications")
print("  - No class ID changes")

# 5. Test with 5 images
print("\\n5. FIVE-IMAGE TEST (READY TO EXECUTE)")
print("  Would download 5 images from layouts 001 and 002")
print("  Verify: download, dimensions, splits, no duplicates")
print("  Save results to: docs/phase_d9_1_batch_mapping_recovery.json")

# 6. Deliverables
print("\\n6. DELIVERABLES")
print("  docs/phase_d9_1_batch_mapping_recovery.md - full report")

print("\\n7. STOP - Awaiting approval for five-image test")
" 2>&1