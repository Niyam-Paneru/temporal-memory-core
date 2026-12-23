from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parent
MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REV = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
FILES = {
    "tokenizer.json": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
    "onnx/model_quint8_avx2.onnx": "b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21",
}


def assets():
    folder = ROOT / "model"
    folder.mkdir(exist_ok=True)
    for name, digest in FILES.items():
        path = folder / Path(name).name
        if not path.exists():
            with urlopen(
                f"https://huggingface.co/{MODEL}/resolve/{REV}/{name}", timeout=90
            ) as response:
                content = response.read()
            if sha256(content).hexdigest() != digest:
                raise ValueError(f"Unexpected download for {name}")
            path.write_bytes(content)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected model file {name}")
    return folder


class MiniLM:
    def __init__(self):
        folder = assets()
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        import onnxruntime as ort

        ort.disable_telemetry_events()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        self.session = ort.InferenceSession(
            str(folder / "model_quint8_avx2.onnx"), options, providers=["CPUExecutionProvider"]
        )

    def __call__(self, text):
        tokens = self.tokenizer.encode(text)
        inputs = {
            "input_ids": [tokens.ids],
            "attention_mask": [tokens.attention_mask],
            "token_type_ids": [tokens.type_ids],
        }
        hidden = self.session.run(None, inputs)[0][0].mean(axis=0)
        return hidden / np.linalg.norm(hidden)
