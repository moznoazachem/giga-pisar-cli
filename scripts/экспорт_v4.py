#!/usr/bin/env python
"""Экспорт GigaAM v4 в ONNX и сжатие энкодера до int8, для папки model.

Нужно окружение с torch и gigaam из исходников (с PyPI старая версия):

    python -m venv venv
    venv/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch torchaudio
    venv/bin/pip install "gigaam[torch] @ git+https://github.com/salute-developers/GigaAM" onnx onnxruntime
    venv/bin/python scripts/экспорт_v4.py папка

В папке окажутся v4_rnnt.yaml, v4_rnnt_encoder.onnx (int8, ~240 МБ),
v4_rnnt_advance.onnx и два токенизатора. Ядру хватает этих файлов.
Энкодер в fp32 весит 953 МБ и держит в памяти на гигабайт больше, а текст
на проверочных записях тот же.
"""
import os
import shutil
import sys
import tempfile

import gigaam
from onnxruntime.quantization import QuantType, quantize_dynamic

out = sys.argv[1] if len(sys.argv) > 1 else "model-v4"
os.makedirs(out, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    gigaam.load_model("v4_rnnt", device="cpu").to_onnx(tmp)
    for name in os.listdir(tmp):
        src, dst = os.path.join(tmp, name), os.path.join(out, name)
        if name.endswith("_encoder.onnx"):
            quantize_dynamic(src, dst, weight_type=QuantType.QUInt8)
        else:
            shutil.move(src, dst)
print("готово:", out)
