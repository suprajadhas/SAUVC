#!/usr/bin/env python3
"""
Verify ROBOFLOW_API_KEY is accessible and authenticate to Roboflow.
Does NOT print or expose the API key value.
"""

import os
import sys

# Check API key presence WITHOUT printing its value
api_key = os.environ.get("ROBOFLOW_API_KEY")
if not api_key:
    print("ERROR: ROBOFLOW_API_KEY environment variable is NOT set")
    print("Please set it in your PowerShell environment and restart VS Code")
    sys.exit(1)
else:
    key_len = len(api_key)
    print(f"OK: ROBOFLOW_API_KEY is set (length: {key_len} chars)")
    print("API key value will NOT be printed")

# Now authenticate to Roboflow
try:
    from roboflow import Roboflow
    print("OK: roboflow SDK imported successfully")
except ImportError as e:
    print(f"ERROR: roboflow SDK not installed: {e}")
    sys.exit(1)

try:
    rf = Roboflow()
    print("OK: Roboflow authentication successful")
except Exception as e:
    print(f"ERROR: Roboflow authentication failed: {e}")
    sys.exit(1)

# Check workspace
try:
    ws = rf.workspace()
    print(f"OK: Workspace accessed: {ws.name}")
except Exception as e:
    print(f"ERROR: Could not access workspace: {e}")
    sys.exit(1)

# Check project
try:
    project = rf.workspace().project("sauvc-2027-six-class")
    print(f"\nOK: Project found: {project.name}")
    
    # Get project details
    project_info = project.info()
    print(f"\nProject details:")
    for key, value in project_info.items():
        print(f"  {key}: {value}")
except Exception as e:
    print(f"ERROR: Could not access project 'sauvc-2027-six-class': {e}")
    print("\nAvailable projects:")
    try:
        ws = rf.workspace()
        for proj in ws.projects():
            print(f"  - {proj.name}")
    except Exception as e2:
        print(f"  Could not list projects: {e2}")
    sys.exit(1)

print("\nAll checks passed. Project is ready for upload.")