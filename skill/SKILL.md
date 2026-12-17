---
name: virtual-screening-report
description: Write a reproducible Korean virtual-screening report from the experiment archive, using only the supplied figures and preserving the reported counts, models, docking settings, limitations, and references.
---

# Virtual-screening report skill

Use this skill when the user asks for a report from this repository. Read `experiment/README.md`, `experiment/references.txt`, the data files needed for each section, and `skill/references/data_map.md` before drafting.

## Non-negotiable rules

1. Treat `experiment` as the source of truth. Do not invent counts, scores, cutoffs, model performance, or experimental claims. If two summaries differ, report the discrepancy explicitly and identify the source file.
2. Use the existing files in `report/figure` exactly as supplied. Do not generate, redraw, recolor, or replace figures. Do not ask an image model to create figures.
3. Describe docking, DeepPurpose, ADMET-AI, and REINVENT outputs as computational prioritization. Do not call a docking score an IC50, Ki, inhibition rate, clinical effect, or mechanism proof. State the NADPH-dependent mechanism caveat for finasteride.
4. Write the Korean body in 11 pt and make normal prose sentences end in `-다.`. Use one restrained color tone. Make section headings slightly larger, bold, and make the first column of every table bold. Keep tables within page width; insert sentence-level line breaks when a long cell would overflow.
5. The DOCX must use one Korean font consistently (`맑은 고딕`), a single blue tone for headings and captions, pale blue header-cell shading, 8–9 pt table text, and explicit column widths. Do not leave default black/unstyled tables or mixed fonts.
6. Preserve the distinction between the primary target SRD5A2 and the auxiliary target AR. State that AR structures were background rationale and were not silently substituted for the 7BW1 docking receptor.

## Required report order

1. Title, abstract/summary, and workflow flowchart.
2. Disease and target selection: hair loss, SRD5A2 as primary target, AR as auxiliary target, rationale, PDB context.
3. ChEMBL-37, RDKit descriptors, and ADMET-AI descriptor families.
4. Ro5 and additional physicochemical filtering, including the reported distributions and counts.
5. Structural alerts and ADMET-AI toxicity filtering, including approved-drug percentile comparison and the toxicity figure.
6. ADMET-AI PK/ADME filtering, cutoffs, approved-drug comparison, and the ADMET figure.
7. ProfHEx limitation and DeepPurpose MPNN_CNN_BindingDB_IC50 setup, sequences, output interpretation, and percentile plots.
8. Candidate selection: 9,920 to 200, scaffold/diversity constraints, and supplied scatter/transition/representative figures.
9. GNINA and finasteride reference: receptor, box, CPU, exhaustiveness, seed, modes, CNN rescoring, and selected original 40.
10. REINVENT generation, compatibility handling, filters, 45 generated candidates, and second docking.
11. Integration and final top 40 table. Include ID, source, molecular weight if available, scaffold if available, affinity/CNN values, and the supplied top-10 structure figure. If MW/scaffold is absent from a source table, label it as unavailable rather than guessing.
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
