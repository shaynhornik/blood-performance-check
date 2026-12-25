# A second look at the pixel test

`look.py` and `cross.py` time the pixel-restore programs of <https://github.com/bebuu-998/rattle-vs-blood-vs-rust> (commit a2a01b1) with other builds,
input methods and buffer placements. That repository has no licence, so its code is not copied here. `suites/thirdparty/setup.sh` fetches it.

The `blood-...-wrap` variant is its `src/main.blood` with one line added above `pub fn run()`: `@overflow(wrap)`.
