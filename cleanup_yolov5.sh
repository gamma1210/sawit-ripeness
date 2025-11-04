#!/bin/bash
# Script to remove unnecessary files from Ripeness_PalmOil_Detection
# Keeps only: weights/ and essential yolov5 files needed for model loading

cd "$(dirname "$0")/Ripeness_PalmOil_Detection" || exit 1

echo "Cleaning up Ripeness_PalmOil_Detection folder..."

# Remove root level unnecessary files
echo "Removing root level files..."
rm -f PalmOil_Detection.py
rm -f palm-oil.png
rm -f PalmOil_Video.mp4
rm -f packages.txt
rm -f README.md
rm -f LICENSE

# Remove unnecessary files from yolov5 folder
cd yolov5 || exit 1

echo "Removing notebooks and documentation..."
rm -f *.ipynb
rm -f *.md
rm -f *.txt
rm -f CITATION.cff
rm -f CONTRIBUTING.md
rm -f pyproject.toml

# Remove scripts we don't need
echo "Removing training/validation scripts..."
rm -f benchmarks.py
rm -f test.py
rm -f train.py
rm -f val.py
rm -f detect.py
rm -f export.py

# Remove unnecessary folders
echo "Removing unnecessary folders..."
rm -rf data/
rm -rf segment/
rm -rf classify/

# Remove unnecessary utils
echo "Cleaning utils folder..."
rm -rf utils/aws/
rm -rf utils/docker/
rm -rf utils/flask_rest_api/
rm -rf utils/google_app_engine/
rm -rf utils/loggers/
rm -rf utils/segment/
rm -f utils/triton.py

# Remove unnecessary model files
echo "Cleaning models folder..."
rm -rf models/segment/
rm -rf models/hub/
rm -f models/tf.py

# Keep: models/__init__.py, models/common.py, models/experimental.py, models/yolo.py
# Keep: utils/__init__.py, utils/general.py, utils/torch_utils.py, utils/downloads.py, utils/autoanchor.py, utils/plots.py

echo ""
echo "✅ Cleanup complete!"
echo ""
echo "Files kept:"
echo "  - weights/YOLOv5-CBAM-TR-BiFPN.pt (model file)"
echo "  - yolov5/hubconf.py (if needed)"
echo "  - yolov5/models/ (essential files only)"
echo "  - yolov5/utils/ (essential files only)"
echo ""
du -sh .

