try:
    import roboflow
    print("roboflow version:", roboflow.__version__)
    print("roboflow path:", roboflow.__file__)
    import os
    print("ROBOFLOW_API_KEY in env:", bool(os.environ.get("ROBOFLOW_API_KEY")))
except ImportError:
    print("roboflow SDK NOT installed")
except Exception as e:
    print("Error:", e)