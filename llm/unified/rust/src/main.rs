// Llama2-architecture inference, f32 or Q8_0 weights, 1 to 64 threads. Greedy decoding from BOS.
// Same algorithm, same order of floating-point operations and same split of the work as the C and
// Blood versions beside it. Reads a llama2.c v0 checkpoint or the Q8_0 one quantize.py writes.
// No crates, no unsafe.
//
// usage: run_rust CHECKPOINT STEPS THREADS [START [shared]]
// prints: one line of token ids, then "tok/s <rate> elapsed_ns <ns> steps <n>", then "state <hash>"
#![forbid(unsafe_code)]
use std::fs::File;
use std::hint::spin_loop;
use std::io::{Read, Seek, SeekFrom};
use std::ops::{Deref, DerefMut, Range};
use std::sync::atomic::{AtomicU64, Ordering::{Acquire, Relaxed, Release}};
use std::time::Instant;

// ---- kernels ----

/// The eight lanes are summed as ((a0+a4)+(a2+a6)) + ((a1+a5)+(a3+a7)).
#[inline(always)]
fn reduce(v: [f32; 8]) -> f32 {
    let mut h = [0.0f32; 4];
    for l in 0..4 { h[l] = v[l] + v[l + 4]; }
    (h[0] + h[2]) + (h[1] + h[3])
}

/// Eight floats as a fixed array, so each step on them is one 8-lane operation.
#[inline(always)]
fn eight(s: &[f32]) -> [f32; 8] { s.try_into().unwrap() }

/// s += x * y, eight lanes.
#[inline(always)]
fn fma8(s: &mut [f32; 8], x: &[f32], y: &[f32]) {
    let (x, y) = (eight(x), eight(y));
    for l in 0..8 { s[l] = x[l].mul_add(y[l], s[l]); }
}

/// Dot product with four 8-lane FMA accumulators. The length is a multiple of 8.
#[inline(always)]
fn dot(a: &[f32], b: &[f32]) -> f32 {
    let b = &b[..a.len()];
    let (mut s0, mut s1, mut s2, mut s3) = ([0.0f32; 8], [0.0f32; 8], [0.0f32; 8], [0.0f32; 8]);
    let mut ca = a.chunks_exact(32);
    let mut cb = b.chunks_exact(32);
    for (x, y) in (&mut ca).zip(&mut cb) {
        fma8(&mut s0, &x[..8], &y[..8]);
        fma8(&mut s1, &x[8..16], &y[8..16]);
        fma8(&mut s2, &x[16..24], &y[16..24]);
        fma8(&mut s3, &x[24..], &y[24..]);
    }
    for (x, y) in ca.remainder().chunks_exact(8).zip(cb.remainder().chunks_exact(8)) { fma8(&mut s0, x, y); }
    let mut v = [0.0f32; 8];
    for l in 0..8 { v[l] = (s0[l] + s1[l]) + (s2[l] + s3[l]); }
    reduce(v)
}

/// The 32 products of one block, summed. Written as one plain sum so the compiler finds vpmaddwd;
/// asking for eight separate lane sums makes it use 32-bit multiplications, at half the speed.
#[inline(always)]
fn block_sum(w: &[i8], x: &[i8]) -> i32 {
    let (w, x): (&[i8; 32], &[i8; 32]) = (w.try_into().unwrap(), x.try_into().unwrap());
    let mut sum = 0i32;
    for i in 0..32 { sum += w[i] as i32 * x[i] as i32; }
    sum
}

/// Q8_0 dot product. Each block's products are summed exactly, in integers. Eight blocks at a time
/// are then scaled and FMA'd into eight float lanes, one lane a block; blocks left over go into one
/// scalar.
#[inline(always)]
fn dot_q8(w: &[i8], ws: &[f32], x: &[i8], xs: &[f32]) -> f32 {
    let mut acc = [0.0f32; 8];
    let (mut cw, mut cx) = (w.chunks_exact(256), x.chunks_exact(256));
    let (mut cs, mut ct) = (ws.chunks_exact(8), xs.chunks_exact(8));
    for (((w, x), s), t) in (&mut cw).zip(&mut cx).zip(&mut cs).zip(&mut ct) {
        let (s, t) = (eight(s), eight(t));
        let mut n = [0i32; 8];
        for b in 0..8 { n[b] = block_sum(&w[32 * b..32 * b + 32], &x[32 * b..32 * b + 32]); }
        for b in 0..8 { acc[b] = (n[b] as f32).mul_add(s[b] * t[b], acc[b]); }
    }
    let mut rest = 0.0f32;
    let blocks = cw.remainder().chunks_exact(32).zip(cx.remainder().chunks_exact(32));
    for (((w, x), s), t) in blocks.zip(cs.remainder()).zip(ct.remainder()) {
        rest = (block_sum(w, x) as f32).mul_add(s * t, rest);
    }
    reduce(acc) + rest
}

/// The largest magnitude in a block. Bits without the sign order as magnitudes do, and an integer
/// maximum may be taken in any order, so the compiler uses whole vectors. Kept out of line: inlined,
/// the loop over blocks gets vectorized instead of this one, and gathers its numbers one by one.
#[inline(never)]
fn largest(x: &[f32; 32]) -> f32 {
    let mut m = 0u32;
    for v in x { m = m.max(v.to_bits() & 0x7fff_ffff); }
    f32::from_bits(m)
}

/// Quantizes x per block of 32: scale = max|x| / 127, values rounded to nearest, ties to even.
fn quantize(q: &mut [i8], s: &mut [f32], x: &[f32]) {
    // Adding 1.5 * 2^23 leaves the rounded value in the low bits of the sum.
    const ROUND: f32 = 12582912.0;
    for (s, x) in s.iter_mut().zip(x.chunks_exact(32)) { *s = largest(x.try_into().unwrap()) / 127.0; }
    for ((q, s), x) in q.chunks_exact_mut(32).zip(s.iter()).zip(x.chunks_exact(32)) {
        let inv = if *s != 0.0 { 1.0 / *s } else { 0.0 };
        for (q, x) in q.iter_mut().zip(x) { *q = (x * inv + ROUND).to_bits() as i8; }
    }
}

// ---- shared math ----
// The languages' own exp, sin, cos and pow differ in the last bit. With f32 weights that has not
// changed a token, and each engine uses its library's, as the first engines did. With Q8_0 weights
// one bit can move an activation to the next of 127 steps, so there all three use the code below. A
// fifth argument (any word) makes f32 runs use it too.

#[inline(always)]
fn exp_shared(x: f32) -> f32 {
    let x = if x < -87.0 { -87.0 } else { x };
    let x = if x > 88.0 { 88.0 } else { x };
    let t = x * 1.44269504f32 + 12582912.0;   // the nearest whole number of ln 2s, in the low bits
    let n = t - 12582912.0;
    let r = n.mul_add(-0.693359375, x);
    let r = n.mul_add(2.12194440e-4, r);
    let mut p = 1.9875691500e-4f32;
    for c in [1.3981999507e-3f32, 8.3334519073e-3, 4.1665795894e-2, 1.6666665459e-1, 5.0000001201e-1, 1.0, 1.0] { p = p.mul_add(r, c); }
    p * f32::from_bits(t.to_bits().wrapping_sub(0x4b400000).wrapping_add(127) << 23)
}

/// cos and sin of pos * 10000^(-2j/hs), by series and repeated rotation in double precision.
fn rotation_shared(co: &mut [f32], si: &mut [f32], steps: usize, half: usize) {
    for j in 0..half {
        let y = -9.210340371976184f64 * j as f64 / half as f64 / 1024.0;
        let mut f = 1.0f64;
        for i in (1..=8).rev() { f = 1.0 + f * y / i as f64; }
        for _ in 0..10 { f = f * f; }
        let (mut c1, mut s1) = (1.0f64, 1.0f64);
        for i in (1..=11).rev() {
            c1 = 1.0 - c1 * f * f / ((2 * i - 1) * (2 * i)) as f64;
            s1 = 1.0 - s1 * f * f / ((2 * i) * (2 * i + 1)) as f64;
        }
        s1 = s1 * f;
        let (mut c, mut s) = (1.0f64, 0.0f64);
        for p in 0..steps {
            co[p * half + j] = c as f32;
            si[p * half + j] = s as f32;
            (c, s) = (c * c1 - s * s1, s * c1 + c * s1);
        }
    }
}

/// out = weight * x / rms(x)
fn rmsnorm(out: &mut [f32], x: &[f32], weight: &[f32]) {
    let scale = 1.0 / (dot(x, x) / x.len() as f32 + 1e-5).sqrt();
    // A plain loop: in steps of eight, as in axpy below, this one compiles to a tangle of shuffles.
    for ((o, x), w) in out.iter_mut().zip(x).zip(weight) { *o = w * (scale * x); }
}

/// y += a * x
#[inline(always)]
fn axpy(y: &mut [f32], x: &[f32], a: f32) {
    for (ys, xs) in y.chunks_exact_mut(8).zip(x.chunks_exact(8)) {
        let (old, xs) = (eight(ys), eight(xs));
        let mut r = [0.0f32; 8];
        for l in 0..8 { r[l] = a.mul_add(xs[l], old[l]); }
        ys.copy_from_slice(&r);
    }
}

/// y += x
fn add(y: &mut [f32], x: &[f32]) {
    for (ys, xs) in y.chunks_exact_mut(8).zip(x.chunks_exact(8)) {
        let (old, xs) = (eight(ys), eight(xs));
        let mut r = [0.0f32; 8];
        for l in 0..8 { r[l] = old[l] + xs[l]; }
        ys.copy_from_slice(&r);
    }
}

// ---- memory ----

/// A buffer whose elements begin START floats into its vector. A vector lands wherever the allocator
/// puts it; START moves every buffer by the same amount, which measures what the place costs.
struct Buf<T> { store: Vec<T>, start: usize, len: usize }
impl<T: Copy + Default> Buf<T> {
    fn new(len: usize, start: usize) -> Buf<T> {
        let per = 4 / size_of::<T>();   // elements to a float
        // Written once here, so no page is touched for the first time while the clock runs.
        let mut store = vec![T::default(); len + 16 * per];
        store.fill(std::hint::black_box(T::default()));
        Buf { store, start: start * per, len }
    }
}
impl<T> Deref for Buf<T> {
    type Target = [T];
    #[inline(always)]
    fn deref(&self) -> &[T] { &self.store[self.start..self.start + self.len] }
}
impl<T> DerefMut for Buf<T> {
    #[inline(always)]
    fn deref_mut(&mut self) -> &mut [T] { &mut self.store[self.start..self.start + self.len] }
}

/// A vector of floats that threads hand to each other, two to a word. Safe Rust has no plain memory
/// that one thread writes while others hold a reference to it, so each thread computes in its own
/// buffers and copies what others need through one of these. Relaxed is enough: the barrier orders it.
struct Exchange(Vec<AtomicU64>);
impl Exchange {
    fn new(floats: usize) -> Exchange { Exchange((0..floats / 2).map(|_| AtomicU64::new(std::hint::black_box(0))).collect()) }
    /// Copies `mine[r]` out for others. The range starts and ends at an even place.
    fn put(&self, mine: &[f32], r: Range<usize>) {
        for (w, p) in self.0[r.start / 2..r.end / 2].iter().zip(mine[r].chunks_exact(2)) {
            w.store(p[0].to_bits() as u64 | (p[1].to_bits() as u64) << 32, Relaxed);
        }
    }
    /// Copies `mine[r]` in.
    fn get(&self, mine: &mut [f32], r: Range<usize>) {
        for (w, p) in self.0[r.start / 2..r.end / 2].iter().zip(mine[r].chunks_exact_mut(2)) {
            let v = w.load(Relaxed);
            p[0] = f32::from_bits(v as u32);
            p[1] = f32::from_bits((v >> 32) as u32);
        }
    }
    /// Copies everything but `have` in: that part this thread worked out itself.
    fn get_others(&self, mine: &mut [f32], have: Range<usize>) {
        self.get(mine, 0..have.start);
        self.get(mine, have.end..mine.len());
    }
}

// ---- model ----

enum Tensor { F32(Buf<f32>), Q8 { q: Buf<i8>, s: Buf<f32> } }

struct Model {
    dim: usize, hidden: usize, heads: usize, vocab: usize, steps: usize, hs: usize,
    q8: bool, shared_math: bool,
    emb: Tensor, wq: Tensor, wk: Tensor, wv: Tensor, wo: Tensor, w1: Tensor, w2: Tensor, w3: Tensor, own_wcls: Option<Tensor>,
    rms_att: Buf<f32>, rms_ffn: Buf<f32>, rms_final: Buf<f32>, rot_cos: Buf<f32>, rot_sin: Buf<f32>,
}

/// One word starts a step (its value changes every time), one word per worker ends it, each on its
/// own 128 bytes.
#[repr(align(128))]
struct Go { turn: AtomicU64, job: AtomicU64, layer: AtomicU64, pos: AtomicU64 }
#[repr(align(128))]
struct Done { turn: AtomicU64, best: AtomicU64 }

struct Shared { go: Go, done: Vec<Done>, x: Exchange, q: Exchange, k: Exchange, v: Exchange, att: Exchange, out: Exchange, h: Exchange }

/// What one thread owns: its working vectors, and the key and value cache of its heads.
struct Own {
    xb: Buf<f32>, xb2: Buf<f32>, q: Buf<f32>, k: Buf<f32>, v: Buf<f32>, hb: Buf<f32>, logits: Buf<f32>,
    xq: Buf<i8>, xs: Buf<f32>, kc: Buf<f32>, vc: Buf<f32>, att: Buf<f32>,
}

/// Thread t's rows of n: equal parts, cut at even rows.
fn rows(n: usize, t: usize, threads: usize) -> Range<usize> {
    let cut = |t: usize| if t == threads { n } else { n * t / threads & !1 };
    cut(t)..cut(t + 1)
}
fn heads_of(m: &Model, t: usize, threads: usize) -> Range<usize> { m.heads * t / threads..m.heads * (t + 1) / threads }

/// out[r] = w[at + r] . x for r in `rows`. x is given both ways; the weights decide which is used.
fn matmul(out: &mut [f32], x: &[f32], xq: &[i8], xs: &[f32], w: &Tensor, at: usize, rows: Range<usize>) {
    let cols = x.len();
    let (from, to) = (at + rows.start, at + rows.end);
    match w {
        Tensor::F32(w) => {
            for (o, w) in out[rows].iter_mut().zip(w[from * cols..to * cols].chunks_exact(cols)) { *o = dot(w, x); }
        }
        Tensor::Q8 { q, s } => {
            let blocks = cols / 32;
            let (xq, xs) = (&xq[..cols], &xs[..blocks]);
            let w = q[from * cols..to * cols].chunks_exact(cols).zip(s[from * blocks..to * blocks].chunks_exact(blocks));
            for (o, (w, ws)) in out[rows].iter_mut().zip(w) { *o = dot_q8(w, ws, xq, xs); }
        }
    }
}

#[inline(always)]
fn swiglu(a: f32, b: f32, shared_math: bool) -> f32 { a * (1.0 / (1.0 + if shared_math { exp_shared(-a) } else { (-a).exp() })) * b }

/// hb[r] = swiglu(w1[at + r] . x, w3[at + r] . x) for r in `rows`.
fn feed_up(hb: &mut [f32], x: &[f32], xq: &[i8], xs: &[f32], w1: &Tensor, w3: &Tensor, at: usize, rows: Range<usize>, shared_math: bool) {
    let cols = x.len();
    let (from, to) = (at + rows.start, at + rows.end);
    match (w1, w3) {
        (Tensor::F32(w1), Tensor::F32(w3)) => {
            let w = w1[from * cols..to * cols].chunks_exact(cols).zip(w3[from * cols..to * cols].chunks_exact(cols));
            for (o, (w1, w3)) in hb[rows].iter_mut().zip(w) { *o = swiglu(dot(w1, x), dot(w3, x), shared_math); }
        }
        (Tensor::Q8 { q: q1, s: s1 }, Tensor::Q8 { q: q3, s: s3 }) => {
            let blocks = cols / 32;
            let (xq, xs) = (&xq[..cols], &xs[..blocks]);
            let w1 = q1[from * cols..to * cols].chunks_exact(cols).zip(s1[from * blocks..to * blocks].chunks_exact(blocks));
            let w3 = q3[from * cols..to * cols].chunks_exact(cols).zip(s3[from * blocks..to * blocks].chunks_exact(blocks));
            for (o, ((w1, s1), (w3, s3))) in hb[rows].iter_mut().zip(w1.zip(w3)) {
                *o = swiglu(dot_q8(w1, s1, xq, xs), dot_q8(w3, s3, xq, xs), shared_math);
            }
        }
        _ => unreachable!("one checkpoint has one kind of weights"),
    }
}

const QKV: u64 = 0;
const ATTENTION: u64 = 1;
const OUT: u64 = 2;
const UP: u64 = 3;
const DOWN: u64 = 4;
const CLASSIFY: u64 = 5;
const STOP: u64 = 6;

/// Rotates this thread's heads, adds their keys and values to its cache, and attends.
fn attention(m: &Model, me: &mut Own, l: usize, pos: usize, heads: Range<usize>) {
    let (hs, half) = (m.hs, m.hs / 2);
    let inv_sqrt_hs = 1.0 / (hs as f32).sqrt();
    let mine = heads.len() * hs;
    if mine == 0 { return; }
    let layer = l * m.steps * mine..(l * m.steps + pos + 1) * mine;
    let (keys, values) = (&mut me.kc[layer.clone()], &mut me.vc[layer]);
    let (rc, rs) = (&m.rot_cos[pos * half..(pos + 1) * half], &m.rot_sin[pos * half..(pos + 1) * half]);
    let att = &mut me.att[..=pos];
    let (q, k, v, xb) = (&mut *me.q, &*me.k, &*me.v, &mut *me.xb);
    for (i, h) in heads.enumerate() {
        let (at, here) = (h * hs..(h + 1) * hs, i * hs..(i + 1) * hs);
        let qh = &mut q[at.clone()];
        let kn = &mut keys[pos * mine..][here.clone()];
        for (((q, k), n), (co, si)) in qh.chunks_exact_mut(2).zip(k[at.clone()].chunks_exact(2)).zip(kn.chunks_exact_mut(2)).zip(rc.iter().zip(rs)) {
            let (a, b, d, e) = (q[0], q[1], k[0], k[1]);
            q[0] = a * co - b * si;
            q[1] = a * si + b * co;
            n[0] = d * co - e * si;
            n[1] = d * si + e * co;
        }
        values[pos * mine..][here.clone()].copy_from_slice(&v[at.clone()]);
        let mut top = -1.0e30f32;
        for (a, row) in att.iter_mut().zip(keys.chunks_exact(mine)) {
            *a = dot(qh, &row[here.clone()]) * inv_sqrt_hs;
            if *a > top { top = *a; }
        }
        let mut total = 0.0f32;
        if m.shared_math { for a in att.iter_mut() { *a = exp_shared(*a - top); } } else { for a in att.iter_mut() { *a = (*a - top).exp(); } }
        for a in att.iter() { total += *a; }
        let o = &mut xb[at];
        o.fill(0.0);
        for (a, row) in att.iter().zip(values.chunks_exact(mine)) { axpy(o, &row[here.clone()], *a / total); }
    }
}

/// Thread t's share of one step. With one thread nothing goes through the exchanges. The main thread
/// (t = 0) already holds what it sent to `x`.
fn share(m: &Model, sh: &Shared, me: &mut Own, job: u64, l: usize, pos: usize, t: usize, threads: usize) {
    let many = threads > 1;
    if matches!(job, QKV | UP | CLASSIFY) {
        if t > 0 { sh.x.get(&mut me.xb, 0..m.dim); }
        if m.q8 { quantize(&mut me.xq, &mut me.xs, &me.xb); }
    }
    let mine = rows(m.dim, t, threads);
    match job {
        QKV => {
            matmul(&mut me.q, &me.xb, &me.xq, &me.xs, &m.wq, l * m.dim, mine.clone());
            matmul(&mut me.k, &me.xb, &me.xq, &me.xs, &m.wk, l * m.dim, mine.clone());
            matmul(&mut me.v, &me.xb, &me.xq, &me.xs, &m.wv, l * m.dim, mine.clone());
            if many {
                sh.q.put(&me.q, mine.clone());
                sh.k.put(&me.k, mine.clone());
                sh.v.put(&me.v, mine);
            }
        }
        ATTENTION => {
            let heads = heads_of(m, t, threads);
            let part = heads.start * m.hs..heads.end * m.hs;
            if many {
                sh.q.get(&mut me.q, part.clone());
                sh.k.get(&mut me.k, part.clone());
                sh.v.get(&mut me.v, part.clone());
            }
            attention(m, me, l, pos, heads);
            if many { sh.att.put(&me.xb, part); }
        }
        OUT => {
            let heads = heads_of(m, t, threads);
            if many { sh.att.get_others(&mut me.xb, heads.start * m.hs..heads.end * m.hs); }
            if m.q8 { quantize(&mut me.xq, &mut me.xs, &me.xb); }
            matmul(&mut me.xb2, &me.xb, &me.xq, &me.xs, &m.wo, l * m.dim, mine.clone());
            if t > 0 { sh.out.put(&me.xb2, mine); }
        }
        UP => {
            let mine = rows(m.hidden, t, threads);
            feed_up(&mut me.hb, &me.xb, &me.xq, &me.xs, &m.w1, &m.w3, l * m.hidden, mine.clone(), m.shared_math);
            if many { sh.h.put(&me.hb, mine); }
        }
        DOWN => {
            if many { sh.h.get_others(&mut me.hb, rows(m.hidden, t, threads)); }
            if m.q8 { quantize(&mut me.xq, &mut me.xs, &me.hb); }
            matmul(&mut me.xb2, &me.hb, &me.xq, &me.xs, &m.w2, l * m.dim, mine.clone());
            if t > 0 { sh.out.put(&me.xb2, mine); }
        }
        _ => {
            let r = rows(m.vocab, t, threads);
            let first = r.start;
            let logits = &mut me.logits[..r.len()];
            // `logits` holds this thread's rows only, so rows are counted from its first one.
            matmul(logits, &me.xb, &me.xq, &me.xs, m.own_wcls.as_ref().unwrap_or(&m.emb), first, 0..r.len());
            let (mut at, mut best) = (0, if logits.is_empty() { f32::NEG_INFINITY } else { logits[0] });
            for (i, &v) in logits.iter().enumerate().skip(1) {
                if v > best { best = v; at = i; }
            }
            sh.done[t].best.store((best.to_bits() as u64) << 32 | (first + at) as u64, Relaxed);
        }
    }
}

fn worker(m: &Model, sh: &Shared, mut me: Own, t: usize, threads: usize) {
    for turn in 1.. {
        while sh.go.turn.load(Acquire) != turn { spin_loop(); }
        let job = sh.go.job.load(Relaxed);
        if job == STOP { return; }
        share(m, sh, &mut me, job, sh.go.layer.load(Relaxed) as usize, sh.go.pos.load(Relaxed) as usize, t, threads);
        sh.done[t].turn.store(turn, Release);
    }
}

/// Runs one step on every thread and waits for all of them.
fn run(m: &Model, sh: &Shared, me: &mut Own, job: u64, l: usize, pos: usize, threads: usize) {
    if threads == 1 { return share(m, sh, me, job, l, pos, 0, 1); }
    let turn = sh.go.turn.load(Relaxed) + 1;
    sh.go.job.store(job, Relaxed);
    sh.go.layer.store(l as u64, Relaxed);
    sh.go.pos.store(pos as u64, Relaxed);
    sh.go.turn.store(turn, Release);
    if job == STOP { return; }
    share(m, sh, me, job, l, pos, 0, threads);
    for d in &sh.done[1..] {
        while d.turn.load(Acquire) != turn { spin_loop(); }
    }
}

// ---- loading ----

struct Loader { f: File, at: usize, q8: bool }
impl Loader {
    /// Reads `count` floats in 64 KiB pieces.
    fn floats(&mut self, count: usize) -> Buf<f32> {
        let mut out = Buf::new(count, self.at);
        let mut chunk = [0u8; 65536];
        for part in out.chunks_mut(16384) {
            let bytes = &mut chunk[..part.len() * 4];
            self.f.read_exact(bytes).expect("short checkpoint");
            for (o, b) in part.iter_mut().zip(bytes.chunks_exact(4)) { *o = f32::from_le_bytes([b[0], b[1], b[2], b[3]]); }
        }
        out
    }
    fn bytes(&mut self, count: usize) -> Buf<i8> {
        let mut out = Buf::new(count, self.at);
        let mut chunk = [0u8; 65536];
        for part in out.chunks_mut(65536) {
            let bytes = &mut chunk[..part.len()];
            self.f.read_exact(bytes).expect("short checkpoint");
            for (o, b) in part.iter_mut().zip(bytes) { *o = *b as i8; }
        }
        out
    }
    fn tensor(&mut self, count: usize) -> Tensor {
        if !self.q8 { return Tensor::F32(self.floats(count)); }
        let s = self.floats(count / 32);
        Tensor::Q8 { q: self.bytes(count), s }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 4 {
        eprintln!("usage: run_rust CHECKPOINT STEPS THREADS [START [shared]]");
        std::process::exit(2);
    }
    let asked: usize = args[2].parse().expect("STEPS must be a number");
    let threads: usize = args[3].parse().expect("THREADS must be a number");
    assert!((1..=64).contains(&threads), "THREADS must be 1 to 64");
    let at: usize = if args.len() > 4 { args[4].parse::<usize>().unwrap_or(0) & 15 } else { 0 };
    let mut f = File::open(&args[1]).expect("cannot open checkpoint");
    let mut magic = [0u8; 8];
    f.read_exact(&mut magic).expect("short header");
    let q8 = &magic[..4] == b"BQ80";
    if q8 { assert!(magic[4..] == [1, 0, 0, 0], "unknown Q8_0 version"); } else { f.seek(SeekFrom::Start(0)).unwrap(); }
    let mut header = [0u8; 28];
    f.read_exact(&mut header).expect("short header");
    let field = |i: usize| i32::from_le_bytes(header[i * 4..i * 4 + 4].try_into().unwrap());
    let (dim, hidden, layers, heads) = (field(0) as usize, field(1) as usize, field(2) as usize, field(3) as usize);
    let shared = field(5) > 0;
    let vocab = field(5).unsigned_abs() as usize;
    let seq = field(6) as usize;
    let steps = asked.min(seq);
    let hs = dim / heads;
    let unit = if q8 { 32 } else { 8 };
    assert!(dim % unit == 0 && hidden % unit == 0 && hs % 8 == 0, "sizes must be multiples of {unit}");

    let mut file = Loader { f, at, q8 };
    let emb = file.tensor(vocab * dim);
    let rms_att = file.floats(layers * dim);
    let wq = file.tensor(layers * dim * dim);
    let wk = file.tensor(layers * dim * dim);
    let wv = file.tensor(layers * dim * dim);
    let wo = file.tensor(layers * dim * dim);
    let rms_ffn = file.floats(layers * dim);
    let w1 = file.tensor(layers * hidden * dim);
    let w2 = file.tensor(layers * dim * hidden);
    let w3 = file.tensor(layers * hidden * dim);
    let rms_final = file.floats(dim);
    // A checkpoint that does not share its output weights keeps them after two rotation tables
    // (which a Q8_0 one leaves out).
    let own_wcls = if shared { None } else {
        if !q8 { file.f.seek(SeekFrom::Current((seq * hs * 4) as i64)).unwrap(); }
        Some(file.tensor(vocab * dim))
    };

    // Rotation tables, worked out once: cos and sin of pos * 10000^(-2j/hs).
    let half = hs / 2;
    let (mut rot_cos, mut rot_sin) = (Buf::new(steps * half, at), Buf::new(steps * half, at));
    let shared_math = q8 || args.len() > 5;
    if shared_math { rotation_shared(&mut rot_cos, &mut rot_sin, steps, half); } else { for p in 0..steps {
        for j in 0..half {
            let freq = 1.0 / 10000.0f32.powf((2 * j) as f32 / hs as f32);
            let angle = p as f32 * freq;
            rot_cos[p * half + j] = angle.cos();
            rot_sin[p * half + j] = angle.sin();
        }
    } }
    let m = Model { dim, hidden, heads, vocab, steps, hs, q8, shared_math, emb, wq, wk, wv, wo, w1, w2, w3, own_wcls, rms_att, rms_ffn, rms_final, rot_cos, rot_sin };

    let zero = || AtomicU64::new(0);
    let sh = Shared {
        go: Go { turn: zero(), job: zero(), layer: zero(), pos: zero() },
        done: (0..threads).map(|_| Done { turn: zero(), best: zero() }).collect(),
        x: Exchange::new(dim), q: Exchange::new(dim), k: Exchange::new(dim), v: Exchange::new(dim),
        att: Exchange::new(dim), out: Exchange::new(dim), h: Exchange::new(hidden),
    };
    let mut x: Buf<f32> = Buf::new(dim, at);
    let widest = dim.max(hidden);
    let mut all: Vec<Own> = (0..threads).map(|t| {
        let cache = layers * steps * heads_of(&m, t, threads).len() * hs;
        Own {
            xb: Buf::new(dim, at), xb2: Buf::new(dim, at), q: Buf::new(dim, at), k: Buf::new(dim, at), v: Buf::new(dim, at),
            hb: Buf::new(hidden, at), logits: Buf::new(rows(vocab, t, threads).len(), at),
            xq: Buf::new(widest, at), xs: Buf::new(widest / 32 + 1, at),
            kc: Buf::new(cache, at), vc: Buf::new(cache, at), att: Buf::new(steps, at),
        }
    }).collect();
    let mut out = vec![0usize; steps];

    let elapsed = std::thread::scope(|scope| {
        for t in (1..threads).rev() {
            let (me, m, sh) = (all.pop().unwrap(), &m, &sh);
            scope.spawn(move || worker(m, sh, me, t, threads));
        }
        let mut me = all.pop().unwrap();
        let me = &mut me;
        let mut token = 1usize; // BOS
        let mut start = Instant::now();
        let others = rows(dim, 0, threads);
        // Norms x into xb and sends it to the workers.
        let norm = |me: &mut Own, x: &[f32], weight: &[f32]| {
            rmsnorm(&mut me.xb, x, weight);
            if threads > 1 { sh.x.put(&me.xb, 0..dim); }
        };
        for pos in 0..steps {
            if pos == 1 { start = Instant::now(); }
            match &m.emb {
                Tensor::F32(e) => x.copy_from_slice(&e[token * dim..(token + 1) * dim]),
                Tensor::Q8 { q, s } => {
                    let (q, s) = (&q[token * dim..(token + 1) * dim], &s[token * (dim / 32)..(token + 1) * (dim / 32)]);
                    for ((x, q), s) in x.chunks_exact_mut(32).zip(q.chunks_exact(32)).zip(s) {
                        for (x, q) in x.iter_mut().zip(q) { *x = *q as f32 * s; }
                    }
                }
            }
            for l in 0..layers {
                norm(me, &x, &m.rms_att[l * dim..(l + 1) * dim]);
                run(&m, &sh, me, QKV, l, pos, threads);
                run(&m, &sh, me, ATTENTION, l, pos, threads);
                run(&m, &sh, me, OUT, l, pos, threads);
                if threads > 1 { sh.out.get_others(&mut me.xb2, others.clone()); }
                add(&mut x, &me.xb2);
                norm(me, &x, &m.rms_ffn[l * dim..(l + 1) * dim]);
                run(&m, &sh, me, UP, l, pos, threads);
                run(&m, &sh, me, DOWN, l, pos, threads);
                if threads > 1 { sh.out.get_others(&mut me.xb2, others.clone()); }
                add(&mut x, &me.xb2);
            }
            norm(me, &x, &m.rms_final);
            run(&m, &sh, me, CLASSIFY, 0, pos, threads);
            let (mut best, mut top) = (0, f32::NEG_INFINITY);
            for (t, d) in sh.done.iter().enumerate() {
                let v = d.best.load(Relaxed);
                let value = f32::from_bits((v >> 32) as u32);
                if t == 0 || value > top { top = value; best = v as u32 as usize; }
            }
            token = best;
            out[pos] = token;
        }
        let elapsed = start.elapsed().as_nanos();
        if threads > 1 { run(&m, &sh, me, STOP, 0, 0, threads); }
        elapsed
    });
    let line: Vec<String> = out.iter().map(|t| t.to_string()).collect();
    println!("{}", line.join(" "));
    println!("tok/s {:.3} elapsed_ns {} steps {}", (steps - 1) as f64 * 1e9 / elapsed as f64, elapsed, steps);
    // FNV-1a over the bits of the last hidden state, worked out after the clock stopped.
    println!("state {:08x}", x.iter().fold(2166136261u32, |h, v| (h ^ v.to_bits()).wrapping_mul(16777619)));
}
