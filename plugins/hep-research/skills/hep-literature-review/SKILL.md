---
name: "hep-literature-review"
description: "Research a HEP topic across InspireHEP and the web, select the top N most relevant papers since a given year, summarize each, and produce a state-of-the-art document with theory predictions, experimental searches, current limits, and outlook."
---

# HEP Literature Review Skill

When asked to do a literature review on a high-energy physics (HEP) topic, follow these steps.

## 1. Parse the request

Identify:
- **Topic** — the physics process, final state, or observable (e.g. "di-Higgs in γγ+ττ at the LHC").
- **N** — number of papers to select (default: 10).
- **Year cutoff** — earliest year to include (default: 5 years ago).
- **Focus** — theory predictions, experimental searches, limits, or all three.

## 2. Load tools

Load the InspireHEP tools in one ToolSearch call:
```
ToolSearch: select:mcp__InspireHEP__search_papers,mcp__InspireHEP__get_paper_by_id,mcp__InspireHEP__get_recent_papers
```

## 3. Search in parallel

Run **at least 3–4 simultaneous searches** to maximise recall. For each search vary the query:
- Canonical physics name: `"HH diphoton tau tau LHC"`
- Experiment-specific: `"ATLAS search HH gamma gamma tau tau"`, `"CMS search HH gamma gamma tau tau"`
- Theory angle: `"di-Higgs production cross section NLO kappa lambda"`
- Use `sort: mostcited` for theory/foundational papers and `sort: mostrecent` for experimental results.

Also run 1–2 **WebSearch** queries in parallel:
- One for recent experimental results not yet indexed on InspireHEP.
- One for combination papers, conference proceedings, or HL-LHC projections.

If InspireHEP returns no results, broaden the query (fewer keywords, drop experiment name) and retry once.

## 4. Select the top N papers

From all results, select the N most relevant papers by:
1. **Direct topic match** — paper is specifically about the requested process/final state.
2. **Recency** — prefer papers within the requested year window.
3. **Impact** — citation count and journal (PRL, JHEP, PRD, PLB preferred over proceedings).
4. **Coverage** — aim for a mix: at least one theory prediction paper, the main experimental searches from ATLAS and CMS, and the best available combination.

Fetch the full InspireHEP record (`get_paper_by_id`) for any paper where you need the abstract or full metadata.

## 5. Create the document skeleton first

Before filling any section, create the doc with one `batch` call containing these pending sections:
- Introduction and physics motivation
- Theory predictions (SM cross sections, coupling dependence, benchmark scenarios)
- Experimental strategy (how experiments approach this final state)
- Top N papers (annotated bibliography)
- Current limits (table: analysis | channel | lumi | observed μ_HH UL | observed κ_λ range | reference)
- Outlook and future prospects

Open the doc immediately after birth.

## 6. Fill sections one at a time (while the user watches)

Fill in reading order, one `update` per section:

### Introduction
- State why this process matters (Higgs self-coupling, BSM sensitivity, electroweak symmetry breaking).
- Explain why this specific final state: branching fractions, signal-to-background advantages, trigger strategy.
- Give the SM production cross section (cite the LHC Higgs WG value).

### Theory Predictions
- SM HH cross section at 13 and 13.6 TeV (ggF and VBF), with uncertainties.
- Dependence on κ_λ and κ_t: how the total rate and m_HH shape change.
- VBF sensitivity to κ_{2V}.
- EFT / benchmark coupling scenarios (the 13 LHC HWG benchmarks, or the ones relevant to the channel).
- BSM: resonant production topologies (X→HH spin-0/2; X→YH for NMSSM/2HDM if relevant).

### Experimental Strategy
- Event categories (by decay mode of the τ pair: hadronic, semileptonic, fully leptonic).
- Signal extraction method (m_γγ fit, BDT/DNN classifiers, pNN).
- Main backgrounds and estimation methods.
- Key systematic uncertainties.

### Top N Papers (annotated bibliography)

For each paper include:
```
### N. <Collaboration>: <Short title> (<year>)
**<Collaboration>** | <report number> | [arXiv:<id>](url) | <journal>

<2–3 sentence summary: what was searched, what dataset, what method.>

**Key results:**
- Observed (expected) upper limit on signal strength: X × SM
- κ_λ constraint: a < κ_λ < b at 95% CL
- [any resonant limits, BSM interpretation, notable firsts]
```

Prioritise:
1. The most direct search for the requested final state (most recent, per experiment).
2. The most sensitive related channels (e.g. bbγγ and bbττ for a γγ+ττ review).
3. The best available combination (single-experiment and ATLAS+CMS if it exists).
4. At least one theory/prediction paper.
5. Any "first search" or methodology paper that established the channel.

### Current Limits table

A pipe table with columns: Analysis | Channel | Lumi (fb⁻¹) | Obs. μ_HH UL | Obs. κ_λ range | Reference.
Bold the row with the most stringent limit. Add a note on what the SM prediction is and whether it has been observed.

### Outlook
- Status of Run 3 results in this channel.
- Analysis technique improvements (ML, tau ID, boosted topologies).
- HL-LHC projections (expected sensitivity, projected observation significance).
- 3–4 open physics questions this channel could address.

## 7. Leave one comment

After all sections are filled, leave one comment anchored on a key result, asking the user to confirm an assumption or choose between two options (e.g. whether to include a specific preliminary result, or whether to extend the year range).

## Notes
- If InspireHEP returns fewer than N relevant papers, supplement with WebSearch and note that some entries come from proceedings or conference notes.
- For channels with very few dedicated papers (new or rare final states), broaden the scope to include the closest related channels and the best available combination.
- Always cite arXiv IDs and journal references for every paper in the bibliography.
- Keep the limits table as the single source of numbers — do not repeat the same figures in prose.