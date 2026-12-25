// What a float array's starting address costs a four-accumulator 8-lane FMA dot product.
// The same program as c/ and blood/ beside it (usage and output: see c/dotbench.c). Safe Rust.
#![forbid(unsafe_code)]
use std::hint::black_box;
use std::time::Instant;
const COLS: usize = 288;

#[inline(always)]
fn dot(a: &[f32], b: &[f32]) -> f32 {
    let b = &b[..a.len()];
    let (mut s0, mut s1, mut s2, mut s3) = ([0.0f32; 8], [0.0f32; 8], [0.0f32; 8], [0.0f32; 8]);
    for (x, y) in a.chunks_exact(32).zip(b.chunks_exact(32)) {
        for l in 0..8 { s0[l] = x[l].mul_add(y[l], s0[l]); }
        for l in 0..8 { s1[l] = x[8 + l].mul_add(y[8 + l], s1[l]); }
        for l in 0..8 { s2[l] = x[16 + l].mul_add(y[16 + l], s2[l]); }
        for l in 0..8 { s3[l] = x[24 + l].mul_add(y[24 + l], s3[l]); }
    }
    let mut v = [0.0f32; 8];
    for l in 0..8 { v[l] = (s0[l] + s1[l]) + (s2[l] + s3[l]); }
    ((v[0] + v[4]) + (v[2] + v[6])) + ((v[1] + v[5]) + (v[3] + v[7]))
}

#[inline(never)]
fn pass(out: &mut [f32], a: &[f32], b: &[f32], mv: bool) -> f32 {
    if !mv { return dot(a, b); }
    for (o, row) in out.iter_mut().zip(a.chunks_exact(b.len())) { *o = dot(row, b); }
    out[a.len() / b.len() - 1]
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 6 { eprintln!("usage: dotbench KERNEL FLOATS REPS ROUNDS SHIFT"); std::process::exit(2); }
    let mv = args[1] == "mv";
    let num = |i: usize| args[i].parse::<usize>().expect("a number");
    let (n, reps, rounds, shift) = (num(2), num(3), num(4), num(5));
    let nb = if mv { COLS } else { n };
    let mut out = vec![0.0f32; n / COLS + 1024];
    out.fill(black_box(0.0));
    let mut a = vec![0.0f32; n + 1040];
    let mut b = vec![0.0f32; nb + 1040];
    for (i, v) in a.iter_mut().enumerate() { *v = ((i % 61) as f32 - 30.0) / 64.0; }
    for (i, v) in b.iter_mut().enumerate() { *v = ((i % 53) as f32 - 26.0) / 64.0; }
    let mut took = vec![0u64; rounds * 256];
    took.fill(black_box(0));
    let mut acc = 0.0f32;
    for r in 0..rounds {
        for c in 0..256 {
            let k = (c * 97 + r * 31) % 256;
            let (oa, ob) = (k / 16, k % 16 + shift);
            let mut once = || { let (oa, ob) = (black_box(oa), black_box(ob)); pass(&mut out, &a[oa..oa + n], &b[ob..ob + black_box(nb)], mv) };
            acc += once();
            let t = Instant::now();
            for _ in 0..reps { acc += once(); }
            took[r * 256 + k] = t.elapsed().as_nanos() as u64;
        }
    }
    println!("base {} {}", a.as_ptr() as usize % 4096, b.as_ptr() as usize % 4096);
    let mut text = String::new();
    for r in 0..rounds { for k in 0..256 { text += &format!("{} {} {} {}\n", r, k / 16, k % 16, took[r * 256 + k]); } }
    print!("{text}");
    println!("sum {}", acc.to_bits());
}
