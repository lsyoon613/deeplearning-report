---
name: virtual-screening-report
description: Write a reproducible Korean virtual-screening report from whatever experiment archive is supplied, preserving required analysis topics while deriving compound names, counts, thresholds, tables, and conclusions from the archive.
---

# Virtual-screening report skill

Use this skill when the user asks for a report from this repository. Read `experiment/README.md`, `experiment/references.txt`, the data files needed for each section, and `skill/references/data_map.md` before drafting.

## Non-negotiable rules

1. Treat `experiment` as the source of truth. Do not invent counts, scores, cutoffs, model performance, or experimental claims. If two summaries differ, report the discrepancy explicitly and identify the source file. Never copy a previous compound's values merely because the same column or workflow exists.
2. Use the existing files in `report/figure` exactly as supplied. Do not generate, redraw, recolor, or replace figures. Do not ask an image model to create figures.
3. Describe docking, DeepPurpose, ADMET-AI, and REINVENT outputs as computational prioritization. Do not call a docking score an IC50, Ki, inhibition rate, clinical effect, or mechanism proof. State the NADPH-dependent mechanism caveat for finasteride.
4. Write the Korean body in 11 pt and make normal prose sentences end in `-다.`. Use one restrained color tone. Make section headings slightly larger, bold, and make the first column of every table bold. Keep tables within page width; insert sentence-level line breaks when a long cell would overflow.
5. The DOCX must use one Korean font consistently (`맑은 고딕`), a single blue tone for headings and captions, pale blue header-cell shading, 8–9 pt table text, and explicit column widths. Do not leave default black/unstyled tables or mixed fonts.
6. Preserve the distinction between a primary target and an auxiliary target when the archive defines them. Do not assume SRD5A2, AR, 7BW1, or any other target/receptor for a different archive.

## Content-generation contract

The required topics below are content requirements, not fixed prose. The report generator must discover the relevant values from `experiment/` and adapt the wording to the current archive. A section may say that an analysis was unavailable or not run; it must not fill the gap with values from the example report.

- Preserve the requested scientific topics: project summary and workflow, target/disease rationale, source dataset and descriptors, physicochemical and Ro5 filtering, structural-alert/toxicity filtering, ADME/PK filtering, target-activity modeling, candidate selection and structural diversity, docking/reference control, generative-model screening and second docking, integrated ranking, significance/limitations/future work, and references.
- Preserve the user's requested distinctions: predictions are prioritization rather than experimental activity; docking scores are not IC50/Ki/clinical efficacy; model limitations and failed/unavailable tools must be stated; primary and auxiliary targets must not be conflated.
- Preserve supplied figures and include them in the section to which their filename or metadata maps. Do not create replacement figures.
- Preserve explicit formatting requirements from the request (Korean DOCX, readable tables, consistent font/color, and a generated DOCX artifact), but do not preserve example-specific sentences, counts, filenames, molecule names, or cutoff values as constants.

## Fixed presentation contract

The approved example report defines the presentation template, not the scientific content. Keep these presentation properties fixed across archives: the required section order, table layouts and column roles, supplied-figure placement, Korean body text at 11 pt, section headings at 13 pt bold, title at 16 pt, captions at 9 pt, table text at 8 pt, one Korean font, one restrained blue heading/caption tone, pale-blue table headers, fixed page margins, and readable explicit table widths. Do not change font size, color, table style, or figure placement merely because the experiment values change. Adapt only the number of rows, available columns, and section wording when the archive genuinely lacks an analysis.

The implementation must separate `report_schema.py` (archive loading and fixed presentation constants) from the report renderer. Scientific values and prose may not be stored in the presentation constants.

## Required report order (adaptive)

1. Title, abstract/summary, and workflow flowchart.
2. Disease and target selection: use the disease, primary/auxiliary targets, rationale, and structure context actually present in the archive.
3. ChEMBL-37, RDKit descriptors, and ADMET-AI descriptor families.
4. Ro5 and additional physicochemical filtering, including dynamically read distributions and counts.
5. Structural alerts and ADMET-AI toxicity filtering, including approved-drug percentile comparison and the toxicity figure.
6. ADMET-AI PK/ADME filtering, cutoffs, approved-drug comparison, and the ADMET figure.
7. ProfHEx limitation and DeepPurpose MPNN_CNN_BindingDB_IC50 setup, sequences, output interpretation, and percentile plots.
8. Candidate selection: dynamically report the archive's candidate transitions, scaffold/diversity constraints, and supplied figures.
9. GNINA and finasteride reference: receptor, box, CPU, exhaustiveness, seed, modes, CNN rescoring, and selected original 40.
10. Any generative-model stage (including REINVENT when present), compatibility handling, filters, generated candidates, and second docking.
11. Integration and final ranked table. Detect the final ranking table and include available ID, source, molecular weight, scaffold, affinity/CNN or analogous scores. If a field is absent, label it unavailable rather than guessing.
12. Significance, limitations, future work, and references copied from `experiment/references.txt`.

## Reproducibility handoff

Keep the generated report in `report/`. Cite the exact relative data/figure filename beside derived tables and figures where practical. The full ChEMBL and full ADMET tables are intentionally not committed; explain this using the note in `experiment/README.md`.

## Single entry point

The repository skill is executed through `skill/scripts/generate_report.py`. Do not use an ad-hoc report script in `report/`. The entry point reads the experiment archive and the figures under `report/figure`, then writes `report/example_virtual_screening_report.docx`. After generation, validate the DOCX structure and confirm that the expected section headings, 40-row final table, and required figures are present.

## Mandatory file output behavior

This is a DOCX-generation skill, not a conversational writing prompt.

When the user asks to use this skill:

1. Read the required experiment files and the supplied figures.
2. Run `python skill/scripts/generate_report.py` from the repository root, or reproduce its behavior in the target environment.
3. The required deliverable is `report/example_virtual_screening_report.docx` or another explicitly named `.docx` output requested by the user.
4. Do not replace the DOCX with a prose explanation in the chat. Do not paste the full report into the chat unless the user explicitly asks for the text instead of a Word file.
5. If execution is unavailable, state that DOCX generation is blocked and ask for permission or a runnable environment; do not pretend that a prose answer is the generated report.
6. After creation, verify that the DOCX exists, is non-empty, contains the required headings and figures, and contains the 40-candidate final table. Then respond briefly with the output filename and validation status.

Expected completion response:

`DOCX 보고서를 생성했습니다: report/example_virtual_screening_report.docx`

Do not respond with only an outline, methodology, or narrative summary when a DOCX was requested.
