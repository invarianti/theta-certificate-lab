# Theta Certificate Lab — film plan

**Status: planned. No video, narration, music or animation has been rendered.**

**Working title:** Check the margin  
**Product:** Theta Certificate Lab v0.1.0  
**Flagship duration:** 1 minute 44 seconds  
**Format:** 16:9, designed for a 1920 × 1080 delivery with graph and interface assets retained as vectors  
**Audience:** Researchers reproducing numerical bounds, people working with calibration intervals, and reviewers who need inspectable inputs and results.

## The promise

Show a concrete reason to care: a positive central model can still admit a negative alternative once its declared uncertainty is included. Then show what the toolkit returns, how to run it locally, and how to keep its assumptions and result together.

The film follows one continuous visual object: a blue margin curve and its cyan uncertainty region. The camera follows that object into the browser example, a saved certificate, and a local workflow. It never becomes a sequence of unrelated title slides.

## Storyboard and complete narration

All times below are elapsed programme time. A scene transition changes the view of the same research objects; it does not clear the screen for a new presentation slide.

| Time | Visual action and camera | On-screen text | Narration |
| --- | --- | --- | --- |
| **00:00–00:11** | White field. One blue curve draws itself above a black zero reference. A cyan interval grows around the central model. Slowly move toward the lowest point; the title remains anchored at the left for the full eleven seconds. | **Check the margin** | “A model can look comfortably positive. But what happens when you include the uncertainty around it?” |
| **00:11–00:25** | The curve becomes the exact one-lag browser explorer. Keep the central coefficient fixed at **2/5**. Move the uncertainty control from zero to **1/5**. A second admitted curve reaches **−1/5** at angle zero. Use a blue solid curve for the central model and cyan fill with a black outline for the admitted range. A yellow marker identifies the crossing. | **Central margin: 1/5** → **Admitted margin: −1/5**. Label the view **One-lag example**. | “Here, the central coefficient is two fifths. Allow an uncertainty of one fifth, and an admitted alternative reaches three fifths. Its margin is minus one fifth.” |
| **00:25–00:39** | Pull back just enough to reveal the browser and its input/result panel. The selected interval transfers into the actual retained negative-witness JSON. Show the saved status, coefficient, angle and quotient. The browser control and the saved Python report remain visibly separate. | **Theta Certificate Lab**. Then **Inputs → checked result → JSON**. | “Theta Certificate Lab makes that distinction explicit. Give it exact inputs and tail bounds. Keep the checked result, the witness, and the conditions with the answer.” |
| **00:39–00:53** | The negative witness folds into a small tab in the same interface. Open the retained source-moment example. Zoom into the certified enclosure of the lower-bound expression **B₀B₂ − (B₀B₄ − B₂²)/8**, just above the yellow **9/200** reference. This is not a two-sided enclosure of m₀ itself. Use exact report endpoints to build this plot; any shortened displayed endpoints are visibly approximate. Bring **8,192 cells** into the same composition. | **Reproduce the source bound**. **m₀(x) > 9/200**, with **x ∈ [−1/2, 1/2]** beneath it. | “For the paper’s theta source, replay the eight-thousand-one-hundred-and-ninety-two-cell certificate and recover the central nine-over-two-hundred floor.” |
| **00:53–01:05** | Stay inside the same results canvas. Transition from the source lower-bound enclosure into two observation sites and their geometry result, then a lattice spacing control, then the alias bound. Each object remains small enough to preserve the overall composition. Three labels appear together and remain for the whole shot. | **Geometry · Refinement · Aliasing** | “Explore observation geometry, a finite refinement witness, and a bound on aliasing. Each answers a different question about the remaining margin.” |
| **01:05–01:20** | Camera moves from the result panel to the installation panel. Show a real terminal capture of the copyable local commands, then a retained JSON file opening beside it. Give the final command at least seven unobstructed seconds. Do not animate an invented live run or fabricated terminal progress. | **Run locally. Save the result.** The exact two-command sequence is reproduced below. | “Install the Python toolkit, copy the supplied reference, and replay it locally. Save the JSON for a notebook, a review, or your own research interface.” |
| **01:20–01:35** | Open one concise scope panel beside the same retained result. Use large text, two short lines, and a link cue to the detailed page. Keep the graph visible. No wall of badges or disclaimers. | **Arithmetic checks under stated premises**. **Source replay shares the implementation**. | “These are reproducible arithmetic checks under stated premises. Source replay shares the implementation, and this release adds no Lean proof.” |
| **01:35–01:44** | Return to the opening curve and its uncertainty region, now shown beside the saved result. The title and download call to action settle without movement. Music resolves under a nine-second closing hold, with a gentle final two-second fade. | **Know how much margin remains.** Product: **Theta Certificate Lab**. Stacked credits: **Khalig Isgandarov**, **Vugar Abdulaliyev**, **invarianti.org**. | “Know how much margin remains. Get the toolkit, and check your own inputs.” |

**Narration pacing:** the flagship narration contains approximately **172 spoken words** (counting hyphenated number components separately). Read conversationally at approximately 130–140 words per minute during voiced passages, with short pauses for the coefficient change, source interval and terminal command. The timing includes those pauses. Adjust breath placement during the later recording, while keeping the total duration and the title/command holds intact.

## Exact scientific and visual bindings

### 1. Opening calibration example

Use the supplied negative lag example without changing its model:

- `a = ["1"]`, `b = ["2/5"]`, `epsilon = ["0"]`, `delta = ["1/5"]`.
- All unmodelled coefficients are zero; tails are explicitly `{"mode":"zero"}`.
- At the admitted coefficient `b₀ = 3/5` and angle `θ = 0`, the symbol has diagonal `1`, off-diagonal `6/5`, and Rayleigh quotient exactly `−1/5` for the retained vector `[1, −1]`.
- The central coefficient `2/5` has margin `1/5` at that angle.
- This is a **symbol witness**. Do not call it an observed physical failure or an explicitly constructed finite train.

For the browser illustration, the one-lag whole-angle minimum is `1 − 2(|b₀| + δ₀)`. The planned browser explorer evaluates this special case exactly. It is separate from the general Python interval-cover checker. Do not show a browser slider as if it invokes the Python engine.

Sources: `examples/lag_negative.json`, `reports/demo/lag_negative.json`, `docs/LAG_CERTIFICATES.md`.

### 2. Source-moment result

Use `reports/demo/source_moments_8192.json` for the certificate and `reports/demo/source_replay.json` for its retained replay result. The source calculation is conditional on four written analytic premises: source normalization, monotonicity and positivity, the envelope bound, and the Fourier/moment identities. The detailed HTML experience must retain those premises.

- The stated result is `m₀(x) > 9/200` for `|x| ≤ 1/2`.
- The plotted interval encloses the lower-bound expression `B₀B₂ − (B₀B₄ − B₂²)/8`. Its lower endpoint exceeds `9/200`, establishing the floor under the written premises. It is not a two-sided enclosure of `m₀(x)` itself.
- The moment computation does not require RH.
- The full replay and generator share implementation and interval arithmetic. Do not describe them as two independently implemented scientific engines.
- The programme’s separate all-tilt theta comparison carries an external RH dependency; do not transfer the source computation’s RH-free scope to that comparison.
- Avoid a benchmark-time claim in the film. Measured wall time depends on the host.

### 3. Geometry, refinement and aliasing

Use retained examples as actual results, rather than dynamically inventing attractive numbers:

- Geometry: `reports/demo/geometry_two_sites.json`. The reported absolute-error interval bounds a guaranteed lower bound; it is not an upper bound on the true smallest eigenvalue. A zero lower bound certifies nonnegativity without a strict positive reserve. A negative lower bound alone is inconclusive; it does not establish a negative matrix.
- Refinement: `reports/demo/refinement_paper_example.json`. The very large finite dimension is handled symbolically; no matrix of that size is allocated. A negative perturbed reading does not mean the exact source matrix is negative.
- Aliasing: `reports/demo/alias_error.json`. The arithmetic bound depends on the declared exponential envelope and Poisson identity.

If a numerical value is too dense for a readable shot, show the relevant question and open the actual report in the HTML. Do not replace it with an unlabelled rounded “certificate.”

### 4. Local execution shot

The two commands in the storyboard deliberately perform one source replay:

```bash
theta-cert reference --cells 8192 --output source.json
theta-cert verify source.json --output replay.json
```

`reference` copies the supplied certificate; `verify` recomputes its grid and tails by default. Do not imply that copying a reference alone verifies it. Do not pass the replay receipt to `verify` as if it were the original source certificate.

Use an actual recorded execution if production later authorizes it, or explicitly present existing output as a retained example. The present task produces no new scientific run for filming.

## Art direction

- **Background:** white throughout, including the terminal framing. Code may use black text in a pale cyan or pale blue panel.
- **Palette:** black typography; Invarianti electric blue and cyan for geometry; yellow for the threshold or current observation. Use colour to identify roles, not to decorate every label.
- **Typography:** large sans-serif titles; the platform’s monospaced style for commands and short metadata; mathematical typography for equations. Do not place explanation in tiny footer text.
- **Motion:** draw curves, expand intervals, move the camera between related objects, and carry the same objects between shots. Use restrained motion, with no rotating decorative model or arbitrary particle cloud.
- **Readability:** main titles remain on screen at least 8 seconds; commands remain unobstructed at least 7 seconds. Keep mathematical substitutions on screen long enough to follow them without pausing.
- **No fake UI:** show real labels, real input contracts and retained outputs. A screenshot of an approved example is preferable to invented success states.
- **Accessibility:** plan accurate captions and a full transcript from the script at production time. Caption creation is not part of this current deliverable.

## Thumbnail

**Headline:** CHECK THE MARGIN  
**Product label:** THETA CERTIFICATE LAB  
**Credits, stacked vertically:** Khalig Isgandarov / Vugar Abdulaliyev / invarianti.org

Use a white 16:9 canvas. Use a much larger black title with one continuous cyan/blue dotted ribbon across the entire width, intersecting a restrained yellow reference plane. The ribbon may partly overlap the bottom of the title. Set the product label and invarianti.org in cyan, with the two names and domain stacked vertically. Keep the title legible at a small viewing size. The thumbnail is an editorial illustration; no exact result should depend on its geometry. Avoid a “proved RH” message, a Lean badge, a public-release badge or a premature public-release claim.

## Sound plan

Use a properly licensed instrumental with a gentle, precise pulse and no vocals. Begin quietly beneath the opening question. Add a subtle tonal shift when the admitted margin crosses zero; avoid alarm sounds. Let the rhythm build slightly during the local-workflow shot, then simplify for the closing thought.

Mix the music beneath the voice, with no sudden rise over equations or commands. Carry the music through the full closing credit. Resolve musically before the final two-second fade; do not stop the music while the final frame remains on screen.

No particular pre-existing track is selected: its identity and licence must be confirmed before production. No audio is generated or purchased by this plan.

## Asset and production list

| Asset | Source / preparation | Required before rendering |
| --- | --- | --- |
| One-lag graph | Exact formula and package input above | Verify sign, axis and admitted range; retain vector master |
| Browser explorer | Finished local HTML experience | Capture real interaction; label it as the special-case example |
| Negative witness | Supplied retained JSON | Show exact coefficient, angle and quotient |
| Source lower-bound graphic | Supplied 8,192-cell certificate | Enclose B₀B₂ − (B₀B₄ − B₂²)/8, not m₀ itself; use actual endpoints and label display rounding |
| Geometry/refinement/alias views | Three retained demo reports | Preserve their separate models and meanings |
| Terminal | Actual CLI and approved local environment | Record real execution or clearly use retained output |
| Download/installation view | Finished HTML | Real source ZIP/wheel links; no invented package-registry URL |
| Thumbnail | Generated editorial image | Check title, credit, legibility and palette |
| Voice and soundtrack | Future recording and licensed music | Review narration, pacing and licence |
| End frame | Product title and supplied author/domain | Nine-second hold; no small-print footer |

The GitHub repository is invarianti/theta-certificate-lab. The supplied 3 December receiving receipt records a private candidate and four draft assets; public visibility and the release tag remain pending. Any final public call to action must use the approved release destination and final asset hashes. The current local HTML clearly identifies its embedded toolkit as the original review snapshot.

## Optional 30-second cut

Use a recut of the flagship’s continuous scene, not a second unrelated design.

| Time | Visual and copy | Narration |
| --- | --- | --- |
| **00:00–00:08** | Central curve and growing uncertainty. **A positive model. A negative alternative.** | “A positive central model can still admit a negative alternative.” |
| **00:08–00:17** | Exact `2/5 → 3/5` example and `−1/5` witness, then retained result JSON. | “Theta Certificate Lab checks exact inputs and returns the margin, the witness, and the conditions.” |
| **00:17–00:24** | Source replay and local command, in the same interface. **Reproduce. Inspect. Save.** | “Replay the source bound, explore calibration, and save a result you can inspect.” |
| **00:24–00:30** | Product and credit; music continues to the end. **Check the margin.** | “Arithmetic checks under stated premises. Theta Certificate Lab.” |

Keep any portrait adaptation separate from the 16:9 render. Recompose the graph and command at portrait scale; do not crop away the input, threshold or result status.

## Final review before any later production

1. Compare every numerical display with its pinned package record; check all retained-example labels.
2. Confirm the exact browser-versus-Python distinction, source replay scope and separate geometry/refinement assumptions.
3. Read the complete narration aloud against the timing; extend a shot if the result cannot be read comfortably.
4. Inspect phone-size legibility, graph contrast and the final credit.
5. Verify the actual download destination and published status at that time.
6. Confirm the soundtrack licence and full-length ending before export.

This plan is ready for production review. It does not authorize publishing, new scientific executions, or creation of the video itself.


## R2 thumbnail and credit direction — 3 December 2026

The revised thumbnail uses one continuous cyan and electric-blue dotted surface across the full width, a larger black “CHECK THE MARGIN” title, and a restrained yellow reference plane. The surface can overlap the lower edges of the title while preserving legibility. “THETA CERTIFICATE LAB” and “invarianti.org” are cyan.

The thumbnail and planned closing visual use this vertical credit stack, as requested:

Khalig Isgandarov  
Vugar Abdulaliyev  
invarianti.org

This updates the visual credit direction. The package's software authorship, license and citation metadata remain those of its reviewed release. The diagrammatic motion in the film should be generated from the exact illustration formula; the dotted ribbon in the thumbnail is conceptual artwork. No video or audio has been produced.
