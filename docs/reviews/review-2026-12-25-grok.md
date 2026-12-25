# Review by Grok (xAI; grok.com, Expert mode, private chat), one run, 25 December 2026

The model saw only the text of the paper, not the data. What was done: the interval in the abstract, the reason for the 3% limit, a word on the geometric mean, the 32-byte control in Section 4.4, "with our engines", and what a 5% limit would do to the labels. Its objection says only one claim failed; Tables 3 and 4 list others.

The instructions it was given:

> You are a referee for a computer-science venue that publishes performance studies. Review the paper below. Today is 25 December 2026. The Blood language, its compiler versions and the preprints it discusses are real and recent, so do not object that you have not heard of them or that dates look like the future.
> 
> Be critical and specific. The author would rather hear a problem now than after publication, which is permanent.
> 
> Rules:
> - For every problem, quote the exact sentence or table row it is about. Do not raise a problem you cannot quote.
> - Check the arithmetic and the internal consistency: do the abstract, introduction, tables, text and conclusion agree with each other?
> - Say where a claim goes further than the evidence shown, and also where the paper is too timid.
> - Say whether it is fair to the people whose numbers it checks.
> - Say which parts a programmer who is not a performance specialist would not follow.
> - Do not praise in general terms and do not rewrite the paper.
> 
> Answer in this order:
> 1. In three sentences, what the paper claims.
> 2. Must fix before publication (numbered, each with the quote, the reason and the smallest change that fixes it). Write "none" if there are none.
> 3. Should fix (numbered, same form, at most eight).
> 4. The strongest objection a hostile reader could make.
> 5. Is the title fair? Is one human author, with the AI work described in the disclosure, stated clearly enough?
> 6. Verdict: "publish", "publish after the must-fix items" or "do not publish", with one sentence why.
> 
> The paper follows.
> 

## Its answer, unedited

1. The paper claims that a selection of published speed claims for the Blood language, re-run on one Zen 3 desktop with public compilers, mostly keep the same winner and often show a smaller lead (e.g., ripgrep 2.33× versus the published 2.37×; geometric mean of 54 tool comparisons 2.49× versus 2.65×; 51 of 54 tool and 37 of 42 library comparisons unchanged). It further claims that a preprint’s f32 inference lead (Blood 8.1 % ahead of OpenMP C) did not appear in a from-description reimplementation (median 1.5 % behind), that the reported 8-bit deficit is sensitive to the precise reduction loop, and that a 16-byte shift in buffer placement costs every language 14–16 % on a cache-resident model—more than the languages differ when placed alike.

2. none

3. 
1. “our Blood was 1.5% behind such a build, and not ahead of safe Rust either.”  
   The abstract states a point estimate whose 95 % interval (−2.9 % to +0.9 %) includes zero; the body later supplies the interval and the stronger claim that no single-thread series showed a lead larger than 0.5 %.  
   Change the abstract sentence to “our Blood’s median was 1.5 % behind such a build (interval including zero) and it was not ahead of safe Rust.”

2. “From repeated runs we do not read meaning into gaps under about 3 %, whatever their interval says.”  
   The 3 % cutoff is unexplained and sits beside many reported gaps of that size or smaller; a non-specialist cannot tell which numbers are being set aside.  
   Add one clause giving the observed within-session spread that motivated the threshold, or drop the sentence and let the intervals and the placement result speak.

3. “Over the vendor’s 54 command-line comparisons the geometric mean is 2.49x (2.65x from the published timings).”  
   A programmer who is not a performance specialist may not know why the geometric mean is the appropriate summary of speed ratios.  
   Insert a brief parenthetical: “(the 54th root of the product of the individual ratios).”

4. “Starting 16 bytes late makes every second 32-byte load in a loop that walks through an array span two of them. The processor moves data in 64-byte cache lines.”  
   The causal story is clear to specialists but opaque to others; the paper never shows a counter or a micro-benchmark that isolates the split-load penalty.  
   Add one sentence noting that the 32-byte-offset control produced no comparable slowdown, which is the evidence actually supplied.

5. “The preprint’s f32 leads did not reproduce.”  
   The sentence is true of the authors’ engines, yet the abstract and introduction can be read as a direct challenge to the preprint’s numbers; the later caveats (“Our code, processor and model are not the preprint’s”) are easy to miss.  
   Qualify the sentence on first appearance: “did not reproduce with engines written from the preprint’s description.”

6. “We settled on these rules when writing up, after the runs, so readers should look at the numbers and not only at the labels.”  
   Post-hoc labelling rules are disclosed, but a reader cannot tell how many borderline cases flipped under a different 10 % threshold.  
   State that the raw ratios are released and that the labels are only a reading aid.

4. The strongest objection a hostile reader could make is that the only claim that failed to hold (the preprint’s 8.1 % f32 lead) was checked with wholly new code on different hardware whose cache cannot hold the same models, so the non-reproduction is uninformative about the original result, while the vendor numbers that largely held used a later compiler and a later Blood version on a noisier WSL2 host; the 16-byte placement effect, though real, is already predicted by the AMD guide the authors themselves cite and therefore adds little new methodological force.

5. The title is fair: it accurately forecasts both the re-run verdict and the placement result. The disclosure states clearly that Shayn Hornik is the sole author, that AI systems performed most of the hands-on work under his direction, and that those systems are not authors.

6. Verdict: publish after the must-fix items (none) — the measurements are carefully qualified, internally consistent, and the placement result is a concrete, reproducible demonstration that layout can dominate language differences in this setting.
