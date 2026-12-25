// Llama2-architecture inference, f32, single thread. Greedy decoding from BOS.
// The same algorithm, in the same order of floating-point operations, as the C and Blood
// versions beside it. Checkpoint layout: llama2.c v0 (Karpathy). No crates, no unsafe.
//
// usage: run_rust CHECKPOINT STEPS [START]
// prints: one line of token ids, then "tok/s <rate> elapsed_ns <ns> steps <n>"
#![forbid(unsafe_code)]
use std::fs::File;
use std::io::Read;
use std::time::Instant;

/// Set to true to add up the time spent in each part: 0 matrix products, 1 attention, 2 the rest.
const PHASES: bool = false;

#[inline(always)]
fn mark(phase: &mut [u128; 3], last: &mut Instant, slot: usize, timing: bool) {
    if PHASES && timing {
        let now = Instant::now();
        phase[slot] += now.duration_since(*last).as_nanos();
        *last = now;
    }
}

/// Dot product with four 8-lane FMA accumulators. The length is a multiple of 8.
/// The eight lanes are summed as ((a0+a4)+(a2+a6)) + ((a1+a5)+(a3+a7)).
#[inline(always)]
fn dot(a: &[f32], b: &[f32]) -> f32 {
    let b = &b[..a.len()];
    let (mut s0, mut s1, mut s2, mut s3) = ([0.0f32; 8], [0.0f32; 8], [0.0f32; 8], [0.0f32; 8]);
    let mut ca = a.chunks_exact(32);
    let mut cb = b.chunks_exact(32);
    for (x, y) in (&mut ca).zip(&mut cb) {
        for l in 0..8 { s0[l] = x[l].mul_add(y[l], s0[l]); }
        for l in 0..8 { s1[l] = x[8 + l].mul_add(y[8 + l], s1[l]); }
        for l in 0..8 { s2[l] = x[16 + l].mul_add(y[16 + l], s2[l]); }
        for l in 0..8 { s3[l] = x[24 + l].mul_add(y[24 + l], s3[l]); }
    }
    for (x, y) in ca.remainder().chunks_exact(8).zip(cb.remainder().chunks_exact(8)) {
        for l in 0..8 { s0[l] = x[l].mul_add(y[l], s0[l]); }
    }
    let mut v = [0.0f32; 8];
    for l in 0..8 { v[l] = (s0[l] + s1[l]) + (s2[l] + s3[l]); }
    ((v[0] + v[4]) + (v[2] + v[6])) + ((v[1] + v[5]) + (v[3] + v[7]))
}

/// out[r] = w[row r] . x
fn matmul(out: &mut [f32], x: &[f32], w: &[f32]) {
    let cols = x.len();
    for (o, row) in out.iter_mut().zip(w.chunks_exact(cols)) {
        *o = dot(row, x);
    }
}

/// Eight floats as a fixed array, so each step below is one 8-lane operation.
#[inline(always)]
fn eight(s: &[f32]) -> [f32; 8] { s.try_into().unwrap() }

/// out = weight * x / rms(x)
fn rmsnorm(out: &mut [f32], x: &[f32], weight: &[f32]) {
    let scale = 1.0 / (dot(x, x) / x.len() as f32 + 1e-5).sqrt();
    for ((o, xs), ws) in out.chunks_exact_mut(8).zip(x.chunks_exact(8)).zip(weight.chunks_exact(8)) {
        let (xs, ws) = (eight(xs), eight(ws));
        let mut r = [0.0f32; 8];
        for l in 0..8 { r[l] = ws[l] * (scale * xs[l]); }
        o.copy_from_slice(&r);
    }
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

/// A buffer of floats that starts `start` floats into its vector. A vector of floats lands
/// wherever the allocator puts it; the optional third argument moves every buffer by the same
/// amount, which measures what the starting place costs.
struct Buf { store: Vec<f32>, start: usize, len: usize }
impl Buf {
    fn new(len: usize, start: usize) -> Buf {
        // Written once here, so no page is touched for the first time while the clock runs.
        let mut store = vec![0.0f32; len + 16];
        store.fill(std::hint::black_box(0.0));
        Buf { store, start, len }
    }
}
impl std::ops::Deref for Buf {
    type Target = [f32];
    #[inline(always)]
    fn deref(&self) -> &[f32] { &self.store[self.start..self.start + self.len] }
}
impl std::ops::DerefMut for Buf {
    #[inline(always)]
    fn deref_mut(&mut self) -> &mut [f32] { &mut self.store[self.start..self.start + self.len] }
}

/// Reads `count` floats in 64 KiB pieces.
fn load(f: &mut File, count: usize, start: usize) -> Buf {
    let mut out = Buf::new(count, start);
    let mut chunk = [0u8; 65536];
    let mut done = 0;
    while done < count {
        let want = (count - done).min(16384);
        f.read_exact(&mut chunk[..want * 4]).expect("short checkpoint");
        for (o, b) in out[done..done + want].iter_mut().zip(chunk[..want * 4].chunks_exact(4)) {
            *o = f32::from_le_bytes([b[0], b[1], b[2], b[3]]);
        }
        done += want;
    }
    out
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 3 {
        eprintln!("usage: run_rust CHECKPOINT STEPS [START]");
        std::process::exit(2);
    }
    let asked: usize = args[2].parse().unwrap_or(64);
    let at: usize = if args.len() > 3 { args[3].parse::<usize>().unwrap_or(0) & 15 } else { 0 };
    let mut f = File::open(&args[1]).expect("cannot open checkpoint");
    let mut header = [0u8; 28];
    f.read_exact(&mut header).expect("short header");
    let field = |i: usize| i32::from_le_bytes([header[i * 4], header[i * 4 + 1], header[i * 4 + 2], header[i * 4 + 3]]);
    let (dim, hidden, layers, heads) = (field(0) as usize, field(1) as usize, field(2) as usize, field(3) as usize);
    let shared = field(5) > 0;
    let vocab = field(5).unsigned_abs() as usize;
    let seq = field(6) as usize;
    let steps = asked.min(seq);
    let hs = dim / heads;
    assert!(dim % 8 == 0 && hidden % 8 == 0 && hs % 8 == 0, "sizes must be multiples of 8");

    let emb = load(&mut f, vocab * dim, at);
    let rms_att = load(&mut f, layers * dim, at);
    let wq = load(&mut f, layers * dim * dim, at);
    let wk = load(&mut f, layers * dim * dim, at);
    let wv = load(&mut f, layers * dim * dim, at);
    let wo = load(&mut f, layers * dim * dim, at);
    let rms_ffn = load(&mut f, layers * dim, at);
    let w1 = load(&mut f, layers * hidden * dim, at);
    let w2 = load(&mut f, layers * dim * hidden, at);
    let w3 = load(&mut f, layers * hidden * dim, at);
    let rms_final = load(&mut f, dim, at);
    // A checkpoint that does not share its output weights keeps them after two rotation tables.
    let own_wcls = if shared { Buf::new(0, 0) } else { let _ = load(&mut f, seq * hs, 0); load(&mut f, vocab * dim, at) };
    let wcls: &[f32] = if shared { &emb } else { &own_wcls };

    // Rotation tables, worked out once: cos and sin of pos * 10000^(-2j/hs).
    let half = hs / 2;
    let mut rot_cos = vec![0.0f32; steps * half];
    let mut rot_sin = vec![0.0f32; steps * half];
    for p in 0..steps {
        for j in 0..half {
            let freq = 1.0 / 10000.0f32.powf((2 * j) as f32 / hs as f32);
            let angle = p as f32 * freq;
            rot_cos[p * half + j] = angle.cos();
            rot_sin[p * half + j] = angle.sin();
        }
    }

    let (mut x, mut xb, mut xb2, mut q) = (Buf::new(dim, at), Buf::new(dim, at), Buf::new(dim, at), Buf::new(dim, at));
    let (mut hb, mut hb2) = (Buf::new(hidden, at), Buf::new(hidden, at));
    let mut att = vec![0.0f32; steps];
    let mut logits = vec![0.0f32; vocab];
    let mut kc = Buf::new(layers * steps * dim, at);
    let mut vc = Buf::new(layers * steps * dim, at);
    let mut out = vec![0usize; steps];
    let inv_sqrt_hs = 1.0 / (hs as f32).sqrt();

    let mut token = 1usize; // BOS
    let mut start = Instant::now();
    let mut phase = [0u128; 3];
    let mut last = start;
    for pos in 0..steps {
        if pos == 1 { start = Instant::now(); last = start; }
        x.copy_from_slice(&emb[token * dim..(token + 1) * dim]);
        for l in 0..layers {
            let here = (l * steps + pos) * dim;
            rmsnorm(&mut xb, &x, &rms_att[l * dim..(l + 1) * dim]);
            mark(&mut phase, &mut last, 2, pos > 0);
            matmul(&mut q, &xb, &wq[l * dim * dim..(l + 1) * dim * dim]);
            matmul(&mut kc[here..here + dim], &xb, &wk[l * dim * dim..(l + 1) * dim * dim]);
            matmul(&mut vc[here..here + dim], &xb, &wv[l * dim * dim..(l + 1) * dim * dim]);
            mark(&mut phase, &mut last, 0, pos > 0);
            // Rotate each pair of q and of k by this position's angle.
            let k = &mut kc[here..here + dim];
            for pair in 0..dim / 2 {
                let i = pair * 2;
                let co = rot_cos[pos * half + (i % hs) / 2];
                let si = rot_sin[pos * half + (i % hs) / 2];
                let (q0, q1, k0, k1) = (q[i], q[i + 1], k[i], k[i + 1]);
                q[i] = q0 * co - q1 * si;
                q[i + 1] = q0 * si + q1 * co;
                k[i] = k0 * co - k1 * si;
                k[i + 1] = k0 * si + k1 * co;
            }
            mark(&mut phase, &mut last, 2, pos > 0);
            // This layer's keys and values for every position so far.
            let kl = &kc[l * steps * dim..(l * steps + pos + 1) * dim];
            let vl = &vc[l * steps * dim..(l * steps + pos + 1) * dim];
            for h in 0..heads {
                let qh = &q[h * hs..(h + 1) * hs];
                let scores = &mut att[..=pos];
                let mut top = -1.0e30f32;
                for (a, row) in scores.iter_mut().zip(kl.chunks_exact(dim)) {
                    *a = dot(qh, &row[h * hs..(h + 1) * hs]) * inv_sqrt_hs;
                    if *a > top { top = *a; }
                }
                let mut total = 0.0f32;
                for a in scores.iter_mut() {
                    *a = (*a - top).exp();
                    total += *a;
                }
                let o = &mut xb[h * hs..(h + 1) * hs];
                o.fill(0.0);
                for (a, row) in scores.iter().zip(vl.chunks_exact(dim)) {
                    axpy(o, &row[h * hs..(h + 1) * hs], *a / total);
                }
            }
            mark(&mut phase, &mut last, 1, pos > 0);
            matmul(&mut xb2, &xb, &wo[l * dim * dim..(l + 1) * dim * dim]);
            mark(&mut phase, &mut last, 0, pos > 0);
            add(&mut x, &xb2);
            rmsnorm(&mut xb, &x, &rms_ffn[l * dim..(l + 1) * dim]);
            mark(&mut phase, &mut last, 2, pos > 0);
            matmul(&mut hb, &xb, &w1[l * hidden * dim..(l + 1) * hidden * dim]);
            matmul(&mut hb2, &xb, &w3[l * hidden * dim..(l + 1) * hidden * dim]);
            mark(&mut phase, &mut last, 0, pos > 0);
            for i in 0..hidden { hb[i] = hb[i] * (1.0 / (1.0 + (-hb[i]).exp())) * hb2[i]; }
            mark(&mut phase, &mut last, 2, pos > 0);
            matmul(&mut xb, &hb, &w2[l * dim * hidden..(l + 1) * dim * hidden]);
            mark(&mut phase, &mut last, 0, pos > 0);
            add(&mut x, &xb);
        }
        rmsnorm(&mut xb, &x, &rms_final);
        mark(&mut phase, &mut last, 2, pos > 0);
        matmul(&mut logits, &xb, wcls);
        mark(&mut phase, &mut last, 0, pos > 0);
        let mut best = 0;
        for i in 1..vocab {
            if logits[i] > logits[best] { best = i; }
        }
        token = best;
        out[pos] = token;
        mark(&mut phase, &mut last, 2, pos > 0);
    }
    let elapsed = start.elapsed().as_nanos();
    let line: Vec<String> = out.iter().map(|t| t.to_string()).collect();
    println!("{}", line.join(" "));
    println!("tok/s {:.3} elapsed_ns {} steps {}", (steps - 1) as f64 * 1e9 / elapsed as f64, elapsed, steps);
    if PHASES { println!("phases matmul_ns {} attention_ns {} other_ns {}", phase[0], phase[1], phase[2]); }
}
