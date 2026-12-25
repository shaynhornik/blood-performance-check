#!/usr/bin/env python3
"""Writes a Llama2-architecture checkpoint with seeded random weights, in the llama2.c v0 layout.
usage: make_model.py OUT DIM HIDDEN LAYERS HEADS VOCAB SEQ SEED"""
import struct, sys
import numpy as np

out, dim, hidden, layers, heads, vocab, seq, seed = sys.argv[1], *map(int, sys.argv[2:9])
rng = np.random.default_rng(seed)
def w(*shape, scale):
    return (rng.standard_normal(shape, dtype=np.float32) * np.float32(scale)).astype("<f4")
hs = dim // heads
with open(out, "wb") as f:
    f.write(struct.pack("<7i", dim, hidden, layers, heads, heads, vocab, seq))   # positive vocab: shared output weights
    f.write(w(vocab, dim, scale=0.5).tobytes())                    # token embeddings
    f.write(np.ones((layers, dim), "<f4").tobytes())               # attention norm
    for _ in range(4):                                             # wq, wk, wv, wo
        f.write(w(layers, dim, dim, scale=dim ** -0.5).tobytes())
    f.write(np.ones((layers, dim), "<f4").tobytes())               # feed-forward norm
    f.write(w(layers, hidden, dim, scale=dim ** -0.5).tobytes())   # w1
    f.write(w(layers, dim, hidden, scale=hidden ** -0.5).tobytes())# w2
    f.write(w(layers, hidden, dim, scale=dim ** -0.5).tobytes())   # w3
    f.write(np.ones(dim, "<f4").tobytes())                         # final norm
    f.write(np.zeros((2, seq, hs // 2), "<f4").tobytes())          # unused rotation tables
params = vocab * dim + layers * (4 * dim * dim + 3 * hidden * dim + 2 * dim) + dim
print(f"{out}: {params / 1e6:.2f}M parameters, {params * 4 / 1048576:.1f} MB")
