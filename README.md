# Data

Data for *Generative AI Governance in Education: A Scoping Review of Principles, Mechanisms, and Risks in
English-Language Documents*.

Every record is identified by `id` (`REC_0001` to `REC_0576`), and the same id is used in every file
(`search_id` in the document inventory, `search_ids` in the decision rules). All data files are UTF-8 CSV.

## Files

| Folder | File | Rows | What it holds |
|---|---|---:|---|
| `01_search` | `search_log.csv` | 576 | Every record identified: date, source group, issuer, country, title (with an English rendering of non-English titles), year, address, query, searcher's note, outcome |
| | `search_summary.csv` | 6 | Records, distinct queries and jurisdictions by source group |
| `02_deduplication` | `duplicates_removed.csv` | 40 | Records removed as duplicates before title screening, with the record kept (`duplicate_of`) |
| `03_title_screening` | `title_screening.csv` | 536 | Both screeners' decisions on every remaining record, the final decision and reason, and the ruling where they disagreed |
| | `title_screening_summary.csv` | 12 | Agreement (percentage, kappa) and exclusions by reason |
| `04_retrieval` | `retrieval.csv` | 270 | Every report sought for full text: retrieved, not retrieved, or a duplicate, with the document address |
| `05_full_text_screening` | `document_inventory.csv` | 245 | Every full text assessed: bibliographic data, both coders' eligibility decisions, the final decision, criterion and reason, and the post-window date flag (`date_flag`, `date_note`) |
| | `eligibility_summary.csv` | 8 | Agreement on eligibility and the number included and excluded |
| `06_coding` | `codebook.csv` | 34 | The 34 categories (P1-P11 principles, M1-M12 mechanisms, R1-R11 risks): definition, inclusion rule, exclusion rule |
| | `field_definitions.csv` | 26 | The other coded fields: type_code, reg_status, sector_code, actor, process, remedy, date_flag, date_note, the coder labels, and the boundaries between related categories |
| | `decision_rules.csv` | 46 | Every rule code cited in the reasons (incl1-incl5, excl1-excl6, E1-E8, G1-G6, K1-K18, J1-J3), verbatim, with the records that cite it |
| | `coder_coding.csv` | 328 | First and second coder: one row per coder and included document, with eligibility, charting fields and all codes |
| | `coder_quotations.csv` | 6,798 | The quotation and page behind every positive code of the first and second coder |
| | `adjudication.csv` | 485 | Every disputed decision on an included document: both coders' values, the final value, the reason and the quotation |
| | `coding_agreement.csv` | 38 | Agreement between the first and second coder by category, before adjudication |
| `07_verification` | `verifier_coding.csv` | 35 | Third coder: one row per sampled included document, with eligibility, charting fields and all codes |
| | `verifier_quotations.csv` | 742 | The quotation and page behind every positive code of the third coder |
| `08_results` | `included_documents.csv` | 164 | Final data: one row per included document, with charting fields, all codes after adjudication, and the post-window date flag |
| | `category_frequencies.csv` | 37 | Number and share of included documents coded positive, by field |
| | `prisma_flow.csv` | 6 | The PRISMA counts by source group |
| `09_analysis` | `cooccurrence_null_model.py` | | The co-occurrence test: curveball randomization of the 164 x 34 document-by-category matrix, 100,000 draws, seed 20261205, empirical two-sided p, Benjamini-Hochberg correction over all 385 pairs |
| | `cooccurrence_null_model.csv` | 385 | Output of the script: for every pair, observed and expected co-occurrence, SES, p, q, the verdict, the overlap, and whether complete overlap would have been found above chance (`testable_above`) |
| `raw` | `raw_manifest.csv` | 499 | One row per file retrieved or saved during the review: record id, role of the file, where it came from, address, size and SHA-256 hash (the files themselves are not deposited) |
| (top level) | `original_corpus_reassessment.csv` | 33 | The 33 documents of the original submission's corpus that do not appear in the revised screening records, each assessed against the revised criteria by both coders: final decision, criterion, reason, and the adjudication where the coders disagreed |

## Source documents

The documents themselves are not deposited. `raw/raw_manifest.csv` lists every file the review retrieved or
saved, with its record id, the address it came from and its SHA-256 hash, so that each document can be
retrieved from its official address and compared with the copy the coders used. Web pages and some files may
have changed since retrieval. The text copies the coders read, with page markers, are retained by the authors.

## Coders

| Label | Role |
|---|---|
| `first` | Screened and coded every full text independently |
| `second` | Screened and coded every full text independently |
| `third_coder` | Recoded a random sample, blind to the others, to verify the final data |

Disputes between the first and second coder were settled by adjudication (`adjudication.csv`).

## Codes

- 1 = present, 0 = absent for every category (P, M, R) and for actor, process and remedy.
- `date_flag` = 1 marks a retained document whose retrieved text shows a sign dated after December 2025
  (rule J1, for example a 'last updated' stamp); `date_note` gives the sign. The flagged documents form a
  sensitivity group.
- Category definitions: `codebook.csv`. All other fields and values: `field_definitions.csv`. Rule codes in
  reasons and rulings: `decision_rules.csv`.
- Rule K2 refers to `manifest.csv`, a working list of identified records used during screening. It is not
  deposited; the identified records are in `search_log.csv`.
