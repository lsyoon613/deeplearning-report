# Experiment archive

This folder contains the reproducibility-facing outputs and scripts from the virtual-screening project. The original working directory was `C:\Users\DS\deeplearning\Final_Project`.

## Workflow and counts

```text
ChEMBL-37: 2,897,819 rows
  -> RDKit valid SMILES: 2,897,804
  -> Lipinski Ro5 violations <=1: 2,502,041
  -> additional property filters (rotatable bonds <=10, formal charge -1..+1,
     heavy atoms 10..45, TPSA <=140): 2,292,579
  -> PAINS/BRENK/NIH structural alerts and toxicity triage
  -> 11 toxicity endpoints <0.5: 38,669
  -> ADMET-AI absorption/disposition/metabolism/excretion filters: 27,025
  -> DeepPurpose MPNN_CNN_BindingDB_IC50 for SRD5A2 P31213 and AR P10275
  -> percentile >=60 for both targets: 9,920
  -> scaffold/diversity selection: 200 docking candidates, 192 scaffolds
  -> GNINA 7BW1 docking: original 200, then selected original 40
  -> REINVENT Mol2Mol: 40 seeds x 10 requested; 331 unique outputs
  -> exact Ro5/PAINS/SA/novelty/scaffold filters: 275
  -> existing ADMET cutoffs: 45 final generated candidates
  -> GNINA docking: 45/45 successful
  -> integrated original 40 + generated 45: final ranked 85-candidate set
```

## Important invariants

- The receptor is `7BW1_protein.pdb`; the docking box is defined by `7BW1_NDX_boxligand.pdb` with the same GNINA autobox procedure used for finasteride.
- GNINA v1.3.3 runs used CPU 8, exhaustiveness 8, seed 42, num_modes 3, and CNN rescoring.
- Finasteride was retained as the reference/control docking result. A docking score is not evidence of IC50, Ki, clinical efficacy, or mechanism-based inhibition.
- Original 40 and generated 45 were integrated by percentile ranks rather than raw activity-score values because the model-score distributions differ between the two sets.

## Large-source-data note

The full ChEMBL-37 and full ADMET-AI prediction tables are multi-hundred-megabyte to multi-gigabyte files and are not committed to this Git repository. Their filenames, downstream summaries, scripts, and small representative inputs are retained here. Recreate them from the documented ChEMBL-37 source and run scripts when needed.
