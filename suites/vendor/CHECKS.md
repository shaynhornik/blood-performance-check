# Set-up checks for the vendor suites

Lines copied from the set-up log on the measuring machine, 24 December 2026. The timed image program prints only
sizes, so this is the evidence that decoded pictures are the same. `maxd=0` over `n` bytes means that every byte equals the C
library's. Nothing like this was done for the encoders; their file sizes are in the results.

```
[22:49:13] image blood-0.0.19 lossy photo_4k_420_q85.jpg: maxd=0 psnr=999.99 sse=0 n=33177600
[22:49:13] image blood-0.0.19 lossy photo_4k_444_q85.jpg: maxd=0 psnr=999.99 sse=0 n=33177600
[22:49:14] image blood-0.0.19 lossy photo_4k_vp8_q80.webp: maxd=0 psnr=999.99 sse=0 n=33177600
[22:49:14] image blood-0.0.19 lossless decode parity ok
[22:49:25] image blood-0.0.22 lossy photo_4k_420_q85.jpg: maxd=0 psnr=999.99 sse=0 n=33177600
[22:49:26] image blood-0.0.22 lossy photo_4k_444_q85.jpg: maxd=0 psnr=999.99 sse=0 n=33177600
[22:49:26] image blood-0.0.22 lossy photo_4k_vp8_q80.webp: maxd=0 psnr=999.99 sse=0 n=33177600
[22:49:26] image blood-0.0.22 lossless decode parity ok
```

zlib level 6 on the 211,938,580-byte Silesia tar: Blood 0.0.22 wrote 66,789,619 bytes, libdeflate 67,510,056.
