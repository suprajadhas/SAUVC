try:
    from roboflow import Roboflow
    rf = Roboflow()
    print("Roboflow API key found in environment or cache")
    print("Workspace:", rf.workspace())
except Exception as e:
    print("Cannot connect to Roboflow:", str(e)[:200])