# UI spec: relation prediction on UMLS

## Audience and job

A knowledge graph researcher who knows link prediction and has five minutes. The page answers two things: what the paper claimed for UMLS, and what happened when we trained both arms at one shared setting. The visitor should leave having opened one real test query, seen its rank under each arm and seed, and saved a case card they can check offline.

## Research object and direction

The object is a single link-prediction query: a head concept, a relation and a hidden answer, ranked against every UMLS concept. UMLS is a small medical ontology of semantic types such as `organism_function` and `mental_process`, so the world is a specimen drawer: labelled paper slips, ink, a pinned card per specimen. Character: exact, archival, a little warm.

- Product: a study page that shows the paper's UMLS result, our matched-setting rerun, and a tray of the real 1,322 test queries.
- Moment: the rank ladder in the query tray, one rung per seed, both arms side by side.
- Signature: concept names set in a figures face on slip labels with an underscore kept verbatim, because that is how the dataset spells them.

## Type pairing

Superclarendon (system on macOS, falls back to Rockwell, Georgia, serif) for headings at weight 400 and 500; Charter (falls back to Iowan Old Style, Georgia, serif) for body; Menlo (falls back to ui-monospace) for figures, ranks and concept names, with tabular numerals.

## Palette with contrast

Light: paper `#f6f1e7`, slip `#fffdf8`, ink `#1f1a14`, muted ink `#574d42`, rule `#8a7d6c`, accent madder `#882200` (the relation-prediction arm), control slate `#2f4458` (the entity-only arm). Dark: `#1a1612` ground, `#25201a` slip, `#efe7da` ink, `#bcb0a0` muted, `#7d7163` rule, accent `#f0906a`, control `#a9c0d6`. Every text and line pair is declared in `palette.json` and checked by `prt contrast` (text 4.5, large text 3, ui 3).

## Spacing

4px grid. Slip padding 20, page edge 24 (phone 16), 32 between sections, 8 inside a group. Controls are at least 44px tall.

## Layout archetype

Specimen-drawer split. First screen: the question and the paper's result on the left, the query tray with one saved example on the right. Under it, plain sections in reading order: the paper, our matched-setting study with the one measured chart, then disclosures (methods and limits, evidence, unrun work, sources and licenses). Stacks to one column below 900px and at 200% text.

## Signature visualisation

The rank ladder. For the chosen query, three rows (one per seed), each with two rungs: entity-only rank and relation-prediction rank, drawn as positions on a short scale from rank 1 to rank 10 and beyond. The arm whose mean reciprocal rank is higher is stated in words beside it, never by colour alone.

The one measured chart is a dot strip of test MRR per seed for each arm, with the paper's two reported values drawn as hollow rings under their own label. Every chart number comes from claims.json display values; the projection check fails if a plotted per-seed value is not one of them.

## Control states

Select and buttons: rest (rule border), hover (slip tint step), focus (2px accent outline, 2px offset), pressed (darker slip), disabled (muted ink, no pointer). Filter chips are radio buttons with visible labels. Loading uses `aria-busy`; an error explains itself and offers Retry.

## Motion

One user-started playback: "Step through seeds" reveals seed rows one at a time at 900 ms each, three steps, then stops. It pauses on a hidden tab and has a Pause button. Under reduced motion the button is hidden and all rows show at once. No other motion.

## Copy tone

Plain, specific, sentence case, numbers with denominators. Headings name their own setting, for example "Paper's setting" or "Our matched setting". The differing result sits in the study section and is described as a difference in setup.

## Data shown

Claim numbers come from claims.json. The query tray shows raw ranks projected from the validated run records (results/main-run, checked by results/amendment-1-validation.json); concept and relation names come from the UMLS split files. No model-generated or scraped text is shown, so nothing needed redaction.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): the audit list and the rule of quiet chrome with one rich moment, which made the rank ladder the only coloured element.
2. Museum specimen labels and herbarium sheets: the slip surface, the typed concept names and the warm paper ground.
3. The paper's Table 2 layout: the decision to show the paper's numbers beside ours under separate setting labels rather than in one merged table.
4. Edward Tufte's dot plots: the measured chart as dots on one shared axis instead of bars, since the values differ in the third decimal.
