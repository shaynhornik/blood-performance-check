# Threaded f32 and Q8_0 engines

`run CHECKPOINT STEPS THREADS [START [shared]]`, one program each in C, safe Rust and Blood. `quantize.py IN OUT`
makes the Q8_0 file (dim and hidden must be multiples of 32). `build.sh` fills `../bin/unified`.
Output: token ids, then `tok/s ...`, then `state <hash>` of the last hidden vector (after the clock stops).

## Design, the same in all three
- Per layer five parallel steps: q/k/v, attention, wo, w1+w3+SwiGLU, w2. Then logits with an argmax per
  thread. The main thread does embedding, RMS norms and residual adds alone.
- Static split: rows cut at even numbers, attention by whole heads. 6 heads on 4 threads is 1,2,1,2, so
  attention on a 15M-shaped model cannot scale evenly, in any language.
- Each thread keeps the key/value cache of its own heads. All buffers are touched before the clock starts.
- Persistent threads and a spin barrier: one padded "go" word, one padded "done" word a worker.
- Q8_0: 32 weights a block, one f32 scale each, activations quantized before each step, norms in f32.
  Scales and bytes are in separate arrays, not interleaved as in GGUF.
- Q8 dot: each block summed exactly in integers, eight blocks to eight float lanes, leftover blocks to one
  scalar. This fixed order is what makes the three agree bit for bit.

## Sharing memory between threads
- C: plain shared arrays. `c_omp` uses OpenMP regions, `c_pool` a pthread pool with our barrier.
- Rust (`std::thread::scope`) and Blood (`std.tasks`, one long task a thread): neither lets one thread write
  plain memory others can view. Each thread computes in private buffers and copies results through vectors
  of relaxed 64-bit atomics, two floats a word. At THREADS=1 nothing is copied.
- In Q8 C quantizes once, on main; the others quantize the same vector in every thread. Same critical path.

## Where they differ, and why
- `pause`: C and Rust spin with it. User code in Blood cannot (0.0.22 has a hint only inside std).
  `c_nopause` is the C build to compare for that; it matters most with two threads on one core.
- Intrinsics: safe Rust cannot call them (E0133 on 1.100.1), so its kernels rely on autovectorization. C
  uses intrinsics, Blood `std.simd`. This is a language limit, not careless code, but say it.
- Library exp/sin/cos/pow differ in the last bit in Blood. f32 runs use each library's, as the first engines
  did: same tokens, different state hash. In Q8 one bit changed tokens on a test model, so there all three
  use the same hand-written exp and rotations. A fifth argument, `shared`, uses them in f32 too; then the
  state is identical everywhere.
- That library difference also costs time: Blood's own exp is inlined and vectorized in softmax, C and Rust
  call glibc's `expf` once a value. So plain f32 runs favour Blood a little there. Time `shared` as well.
- C aligns to 64 bytes unless START is given; Rust and Blood vectors land where the allocator puts them.
- Blood workers allocate their own buffers; C and Rust allocate on main. One memory node, so no effect
  expected on the desktop; not measured.

## Machine code (x86-64-v3)
- f32 dot: the same loop in all three, four 8-lane FMAs and one compare per 32 floats, no checks inside.
- Q8 dot: `vpmaddwd` in all three, none uses VNNI. C and Blood then use `vphaddd`; Rust gets a longer sum.
  Blood has one bounds-check pair per eight blocks, one per leftover block, and a no-op `vpmaxsd` that
  stops LLVM turning `vpmaddwd` into slow 32-bit multiplications.
- Blood and Rust check slice bounds once a row, a few predictable branches. It shows on very short rows
  (64 columns), so do not draw conclusions from toy models in Q8.
- `std.simd.i8x32.sdot` is still slow in both 0.0.19 and 0.0.22 (it goes through arrays), 3 to 4 times our
  kernel in a rough test. Both versions use the same source.
- The shared exp in softmax is eight lanes wide in all three (Blood needed explicit SIMD). SwiGLU's exp is
  one value at a time in all three.
- Fixed while reading: shuffles in Rust's rmsnorm, attention dot and quantize, 32-bit multiplications in
  Rust's and Blood's Q8 dot, scalar quantize,
  scalar shared exp and an out-of-line Q8 dot in Blood.

## Tested (on the VPS, final sources)
- 4 seeded models, 64 steps, f32 and Q8, threads 1 to 4, START unset/0/3, nine builds: 864 runs, tokens
  equal within each model and format. State equal too, except Blood in f32 (above). With `shared`, f32
  tokens and state equal in all nine builds (288 runs, START 0/3).
- f32 tokens equal the existing C, Rust and Blood (axpy) engines at 1, 2 and 4 threads.
- C pool under gcc's thread sanitizer, 3 threads: no races. 8 threads were not run: the VPS has 4 cores.
- `make_model.py` shares embedding and output weights, so its models mostly repeat a token: a weak test.
  Two of the four models were given their own random output weights, and their tokens wander.

## What would make a comparison unfair
- `harness/bench.py` passes no THREADS and pins to one CPU. It must be changed before it drives these.
- Pin to one hardware thread per core (check `lscpu -e`), same set for all. Blood sizes its pool from that
  set and refuses to run if it is too small; `BLOOD_THREADS` overrides.
- OpenMP: set `OMP_PROC_BIND=true OMP_WAIT_POLICY=active`, or its workers may move or sleep. `c_pool`
  against Rust and Blood compares languages; `c_omp` compares what C users would write.
- Pass the same START to all, a multiple that lands every buffer on 32 bytes (check, do not assume).
- Compare `*_v3` with Blood: it has no CPU flag and emitted AVX2 and FMA. `*_native` is a separate row; on a CPU
  with VNNI, C and Rust may gain from it and Blood cannot.
- `c_lanes` is only a check that the shared Q8 order does not slow C. In rough VPS runs it did not.
- Speeds seen on the VPS are noisy and from another CPU. Do not publish them.
