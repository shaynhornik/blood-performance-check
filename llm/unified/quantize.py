#!/usr/bin/env python3
"""Converts an f32 llama2.c v0 checkpoint to Q8_0 (symmetric, blocks of 32 weights along a row).
usage: quantize.py IN OUT

Layout, little endian: 4-byte magic "BQ80", int32 version (1), the seven int32 fields of the f32
header (a negative vocab still means "own output weights"), then the tensors in the f32 file's order.
A quantized tensor of n weights is n/32 float32 scales followed by n int8 values. The three RMS-norm
tensors stay float32. The unused rotation tables are dropped."""
import struct, sys
import numpy as np

src, dst = sys.argv[1:3]
with open(src, "rb") as f, open(dst, "wb") as g:
    head = f.read(28)
    dim, hidden, layers, heads, _, vocab, seq = struct.unpack("<7i", head)
    if dim % 32 or hidden % 32:
        sys.exit("Q8_0 needs dim and hidden to be multiples of 32")
    g.write(b"BQ80" + struct.pack("<i", 1) + head)

    def keep(n):
        g.write(f.read(4 * n))

    def quantize(rows, cols):
        left = rows * cols
        scales, values = [], []
        while left:   # in pieces, so a large tensor does not need several copies of itself
            n = min(left, 1 << 22)
            w = np.frombuffer(f.read(4 * n), "<f4").reshape(-1, 32)
            s = np.abs(w).max(axis=1) / np.float32(127)
            inv = np.divide(np.float32(1), s, out=np.zeros_like(s), where=s != 0)
            values.append(np.rint(w * inv[:, None]).clip(-127, 127).astype(np.int8))
            scales.append(s.astype("<f4"))
            left -= n
        for part in scales + values:
            g.write(part.tobytes())

    V = abs(vocab)
    quantize(V, dim)
    keep(layers * dim)
    for _ in range(4):
        quantize(layers * dim, dim)
    keep(layers * dim)
    quantize(layers * hidden, dim)
    quantize(layers * dim, hidden)
    quantize(layers * hidden, dim)
    keep(dim)
    if vocab < 0:
        f.seek(4 * seq * (dim // heads), 1)
        quantize(V, dim)
    print(f"{dst}: {g.tell() / 1048576:.1f} MB")
