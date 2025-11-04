# Minimal YOLOv5 Files Needed

To load a custom YOLOv5 model, we need these essential files:

## Essential Files (Must Keep):

```
Ripeness_PalmOil_Detection/
├── weights/
│   └── YOLOv5-CBAM-TR-BiFPN.pt  (109MB - the model)
└── yolov5/
    ├── hubconf.py               (or we can load directly)
    ├── models/
    │   ├── __init__.py
    │   ├── common.py            (AutoShape, DetectMultiBackend)
    │   ├── experimental.py      (attempt_load function)
    │   └── yolo.py              (Model classes)
    └── utils/
        ├── __init__.py
        ├── general.py           (ROOT, LOGGER, check_requirements)
        ├── torch_utils.py       (select_device)
        └── downloads.py        (attempt_download)
```

## Can Remove:

- All notebooks (*.ipynb)
- Documentation (*.md, *.txt except requirements)
- Examples (data/, segment/, classify/)
- Docker files
- Loggers (wandb, comet, clearml)
- Training scripts (train.py, val.py, test.py)
- Export scripts
- Video/image demo files
- AWS/Google Cloud utils

## Size Reduction:

- Current: ~135MB (109MB model + ~26MB yolov5 code)
- After cleanup: ~115MB (109MB model + ~6MB essential code)

This will save about 20MB and make deployment faster.

