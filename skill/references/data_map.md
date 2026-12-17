# Experiment-to-report map

| Report content | Source |
|---|---|
| Workflow counts and fixed settings | `experiment/README.md` |
| ChEMBL/RDKit filtering | `experiment/data/srd5a2_ar_candidates_ranked.csv`, `experiment/data/admet_5pct_filter_report.md`, archived scripts |
| Toxicity and PK figures | `report/figure/toxicity_distributions_structure_filtered.png`, `report/figure/admet_final_candidates_distributions.png` |
| DeepPurpose outputs | `experiment/data/deeppurpose_mpnn_bindingdb_ic50_27025_wide_ranked.csv` |
| Target percentile analysis | `experiment/data/srd5a2_ar_percentile_scatter.png`, `srd5a2_ar_percentile_cutoff_transition.png`, related CSVs |
| 200-candidate diversity | `experiment/data/srd5a2_ar_selected_200_diverse.csv` and scaffold/BRICS summaries |
| Original docking and selected 40 | `experiment/data/docking_results.csv`, `selected_40_docking_hits.csv` |
| REINVENT and second docking | `sampling_400.csv`, `filtered_products.csv`, `final_exact_ro5_admet_activity.csv`, `docking_45_results.csv` |
| Integrated ranking and final top 40 | `integrated_original40_new45_ranking.csv`, `final_top40_integrated.csv` |
| Top 10 structures | `report/figure/integrated_top10_structures.png` and `.csv` |
| References | `experiment/references.txt` |

## Output contract

The final user-facing artifact is a `.docx` file in `report/`. Chat text is only a completion notice and must not be used as a substitute for the generated Word document.
