// Times exp over the range the model uses: 50 million calls.
use std::time::Instant;
fn main() {
    let start = Instant::now();
    let mut acc = 0.0f32;
    for _ in 0..50000 {
        for i in 0..1000 { acc += (-12.0f32 + 0.016 * i as f32).exp(); }
    }
    let ns = start.elapsed().as_nanos() as f64;
    println!("exp ns/call {:.2} sum {:.6e}", ns / 5e7, acc as f64);
}
