# Review by Gemma 4 26B (Google; Q4_K_M, run locally with Ollama 0.40.26), one run, 25 December 2026

The model saw only the text of the paper, not the data. What was done: Table 2 got a column for OpenMP C; the B-tree wording was made clearer (the table and the text compare against different Rust programs, so there was no contradiction); "can matter more"; WSL2 noise in the limitations. Not done: presenting the verdict rule as set before the runs. It was set after them.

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

1. This paper investigates the reproducibility of recent performance claims for the Blood programming language. By re-running selected benchmarks on a single AMD Zen 3 desktop, the author finds that while the direction of most speedups is correct, the magnitude of the advantages is often smaller than reported. The study concludes that micro-architectural factors, such as memory alignment, can exert a greater influence on performance than the choice of programming language itself.

2. **Must fix before publication**

1. Quote: `| B-tree by Astra, vs Rust original (numbers / text) | 1.98 / 2.43x | 2.59 / 2.41x |` (Table 4) AND `Against Rust versions of the same designs, Blood runs at 0.98 and 0.57 of the speed for Astra's design` (Section 5.4).
Reason: There is a direct contradiction between the table and the text. The table shows Blood is significantly faster than Rust (2.59x), whereas the text states Blood is slower than Rust (0.98x).
Smallest change: Reconcile the data; if the text is correct, update Table 4 to show ratios less than 1.

2. Quote: `On a 42M-parameter model and one thread it reports Blood 8.1% ahead of C built with OpenMP; our Blood was 1.5% behind such a build` (Abstract) AND `Table 2 compares the cells that can be compared, against pool C.` (Section 5.2).
Reason: The abstract makes a specific claim about a comparison against OpenMP C (-1.5%), but the primary data table (Table 2) only provides results against "pool C" (-2.1%). The evidence for the specific value mentioned in the abstract is missing from the tables.
Smallest change: Add a column to Table 2 for "Blood vs OpenMP C" or update the abstract to refer to the "pool C" results.

3. **Should fix**

1. Quote: `WSL2 decides which physical core that is, and we do not control it.` (Section 4.1).
Reason: A programmer who is not a performance specialist may not realize that the lack of control over physical core assignment in a virtualized environment (WSL2) introduces non-deterministic scheduling jitter that can affect microbenchmarks.
Smallest change: Add: "...and we do not control it, which may introduce scheduling-related timing jitter."

2. Quote: `We settled on these rules when writing up, after the runs, so readers should look at the numbers and not only at the labels.` (Section 4.2).
Reason: Defining statistical thresholds (like "Confirmed" vs "Same direction") after observing the data is a form of HARKing (Hypothesizing After Results are Known) and undermines the perceived rigor of the methodology.
Smallest change: Move the definitions of the four labels to the "Verdict" subsection of the "Method" section, presented as the pre-defined criteria for analysis.

3. Quote: `That is more than the three differ from each other when their buffers are placed alike.` (Section 5.2).
Reason: The phrase "the three" is colloquially ambiguous.
Smallest change: "That is more than the performance difference between C, Rust, and Blood when their buffers are placed alike."

4. Quote: `Sixteen bytes matter more than the language.` (Section 1).
Reason: This claim goes further than the evidence provided; the finding is specifically limited to a single-threaded execution on a 32-bit model that fits the L1/L2 cache.
Smallest change: "Sixteen bytes can matter more than the language in cache-resident workloads."

5. Quote: `The 8-bit gap depends on how the kernel is written.` (Section 1).
Reason: This is slightly timid; the evidence in Section 5.2 suggests it depends specifically on whether the summation is performed via scalar horizontal reductions or vector accumulation.
Smallest change: "The 8-bit gap depends on the implementation of the summation kernel."

6. Quote: `All 54 command-line comparisons (geometric mean) | 2.65x | 2.49x | Confirmed` (Table 2).
Reason: The table lists the geometric mean as "Confirmed," but the text in Section 5.1 notes that "Two threaded searches... turn against Blood." A geometric mean can mask significant outliers or direction reversals.
Smallest change: Note in the table or text that the "Confirmed" status refers to the mean, while individual outliers exist.

4. **The strongest objection a hostile reader could make.**
"The entire study's attempt to disprove the preprint's LLM performance claims is invalid because the author's experimental environment (WSL2 on a single desktop) introduces uncontrolled hypervisor-level jitter and core-migration noise. Because the performance deltas being discussed are extremely small (1.5% to 8%), the author cannot scientifically distinguish between a language-level performance difference and the inherent non-determinism of running microbenchmarks inside a virtualized subsystem."

5. **Is the title fair? Is one human author, with the AI work described in the disclosure, stated clearly enough?**
Yes. The title accurately reflects the scope and the specific technical finding. The authorship and the extensive use of AI (Claude for coding/writing and Astra for data/figures) are disclosed with high transparency in a dedicated section.

6. **Verdict: publish after the must-fix items**
The paper provides a high-quality, necessary service to the community by highlighting the fragility of recent performance claims, but the direct contradiction in the B-tree data and the missing OpenMP data in the tables must be resolved to maintain scientific integrity.
