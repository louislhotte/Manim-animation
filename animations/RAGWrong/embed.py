"""embed.py: BAAI/bge-small-en-v1.5 (BERT, 12 layers, 384 dims) run on this machine with MLX.

No torch here: the forward pass is written out (embeddings, 12 encoder layers, CLS pooling,
L2 norm), with the model's own weights (``data/models/bge-small-en-v1.5``) and its own
WordPiece tokenizer. Vectors are cached in ``data/emb/`` by a hash of the texts.

Used by ``bake.py``; run with the Python that has MLX (``~/docs/mlx-audio/.venv``).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODEL = HERE / "data" / "models" / "bge-small-en-v1.5"
CACHE = HERE / "data" / "emb"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "  # the model card's instruction for queries
MAX_LEN = 512


class Bge:
    def __init__(self):
        import mlx.core as mx
        from safetensors.numpy import load_file
        from tokenizers import Tokenizer

        mx.set_cache_limit(256 * 1024 * 1024)  # mlx keeps freed buffers forever otherwise
        self.mx = mx
        w = load_file(str(MODEL / "model.safetensors"))
        self.w = {k: mx.array(v) for k, v in w.items() if v.dtype == np.float32}
        self.tok = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
        self.tok.enable_truncation(MAX_LEN)
        self.layers = 12
        self.heads = 12

    def _ln(self, x, name):
        mx = self.mx
        mu = mx.mean(x, axis=-1, keepdims=True)
        var = mx.mean((x - mu) ** 2, axis=-1, keepdims=True)
        return (x - mu) / mx.sqrt(var + 1e-12) * self.w[name + ".weight"] + self.w[name + ".bias"]

    def _lin(self, x, name):
        return x @ self.w[name + ".weight"].T + self.w[name + ".bias"]

    def _forward(self, ids, mask):
        mx, w = self.mx, self.w
        B, T = ids.shape
        x = w["embeddings.word_embeddings.weight"][ids] + w["embeddings.position_embeddings.weight"][:T][None] \
            + w["embeddings.token_type_embeddings.weight"][0][None, None]
        x = self._ln(x, "embeddings.LayerNorm")
        H, D = self.heads, x.shape[-1] // self.heads
        bias = (1.0 - mask[:, None, None, :].astype(mx.float32)) * -1e9
        for i in range(self.layers):
            p = f"encoder.layer.{i}."
            q = self._lin(x, p + "attention.self.query").reshape(B, T, H, D).transpose(0, 2, 1, 3)
            k = self._lin(x, p + "attention.self.key").reshape(B, T, H, D).transpose(0, 2, 1, 3)
            v = self._lin(x, p + "attention.self.value").reshape(B, T, H, D).transpose(0, 2, 1, 3)
            a = mx.softmax(q @ k.transpose(0, 1, 3, 2) / np.sqrt(D) + bias, axis=-1)
            ctx = (a @ v).transpose(0, 2, 1, 3).reshape(B, T, H * D)
            x = self._ln(x + self._lin(ctx, p + "attention.output.dense"), p + "attention.output.LayerNorm")
            h = self._lin(x, p + "intermediate.dense")
            h = 0.5 * h * (1.0 + mx.erf(h / np.sqrt(2.0)))  # exact GELU, as in BERT
            x = self._ln(x + self._lin(h, p + "output.dense"), p + "output.LayerNorm")
        cls = x[:, 0]
        return cls / mx.sqrt(mx.sum(cls * cls, axis=-1, keepdims=True))

    def encode(self, texts, batch=32):
        mx = self.mx
        enc = self.tok.encode_batch(list(texts))
        order = np.argsort([len(e.ids) for e in enc], kind="stable")  # similar lengths together: less padding
        out = np.zeros((len(texts), 384), dtype=np.float32)
        for s in range(0, len(order), batch):
            idx = order[s:s + batch]
            T = max(len(enc[i].ids) for i in idx)
            ids = np.zeros((len(idx), T), dtype=np.int32)
            mask = np.zeros((len(idx), T), dtype=np.int32)
            for r, i in enumerate(idx):
                n = len(enc[i].ids)
                ids[r, :n], mask[r, :n] = enc[i].ids, 1
            v = self._forward(mx.array(ids), mx.array(mask))
            mx.eval(v)
            out[idx] = np.array(v)
        return out


_model = None


def embed(texts, query=False):
    """Unit vectors for ``texts`` (queries get the model card's instruction), cached on disk."""
    global _model
    texts = [QUERY_PREFIX + t if query else t for t in texts]
    key = hashlib.sha256("\x1f".join(texts).encode()).hexdigest()[:20]
    path = CACHE / f"{key}.npy"
    if path.exists():
        return np.load(path)
    if _model is None:
        _model = Bge()
    v = _model.encode(texts)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(path, v)
    return v


if __name__ == "__main__":  # a sanity check: related sentences are closer than unrelated ones
    a, b, c = embed(["The cat sits on the mat.", "A kitten is resting on a rug.", "Quarterly revenue rose by 4%."])
    print("cat~kitten", float(a @ b), "cat~revenue", float(a @ c))
    q = embed(["which datasets do they evaluate on?"], query=True)[0]
    p = embed(["We evaluate our model on SQuAD and TriviaQA.", "Our model uses a transformer encoder."])
    print("query~datasets", float(q @ p[0]), "query~architecture", float(q @ p[1]))
