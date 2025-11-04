#!/bin/bash
# Script to remove unnecessary files from Ripeness_PalmOil_Detection
# Keep only: weights/, yolov5/ (essential files only)

cd Ripeness_PalmOil_Detection

# Remove unnecessary files at root
rm -f PalmOil_Detection.py
rm -f palm-oil.png
rm -f PalmOil_Video.mp4
rm -f packages.txt
rm -f README.md
rm -f LICENSE

# Remove unnecessary files from yolov5 folder
cd yolov5

# Remove documentation and examples
rm -rf data/
rm -rf segment/
rm -rf classify/
rm -f *.ipynb
rm -f *.md
rm -f CITATION.cff
rm -f CONTRIBUTING.md
rm -f pyproject.toml
rm -f benchmarks.py
rm -f test.py
rm -f train.py
rm -f val.py
rm -f detect.py
rm -f export.py

# Remove unnecessary utils
rm -rf utils/aws/
rm -rf utils/docker/
rm -rf utils/flask_rest_api/
rm -rf utils/google_app_engine/
rm -rf utils/loggers/
rm -rf utils/segment/
rm -f utils/triton.py

# Remove unnecessary model files
rm -rf models/segment/
rm -rf models/hub/
rm -f models/tf.py

echo "Cleanup complete! Essential files kept:"
echo "- weights/ folder with model"
echo "- yolov5/models/ (essential files)"
echo "- yolov5/utils/ (essential files)"
echo "- yolov5/hubconf.py"

