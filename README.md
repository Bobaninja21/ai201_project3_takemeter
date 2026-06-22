# TakeMeter — r/nba Discourse Classifier
### AI201 · Project 3

TakeMeter classifies r/nba posts into three discourse categories: **analysis**, **hot_take**, and **reaction**. It fine-tunes DistilBERT on a hand-annotated dataset and compares it to a zero-shot Groq baseline.

---

## Label Definitions

| Label | Definition |
|-------|-----------|
| `analysis` | Structured argument backed by statistics, historical comparison, or tactical observation. Evidence is specific and verifiable. |
| `hot_take` | Strong opinion asserted without supporting evidence. Designed to provoke reaction rather than build a case. |
| `reaction` | Immediate emotional response to a specific event (game result, trade, play). Minimal argument structure. |

### Hard Edge Cases

**analysis vs. hot_take:** A comparative or historical claim without cited evidence is `hot_take`, even if plausible. Evidence is what makes it `analysis`.

**reaction vs. hot_take:** If the post responds to a specific recent event and the assertion is primarily expressive, it is `reaction`. If it builds even a minimal case ("three calls went wrong"), it crosses into `hot_take` or `analysis`.

---

## Dataset

- **Source:** r/nba (post titles and top-level comments, manually collected)
- **Size:** 200 examples
- **Split:** 70% train / 15% val / 15% test (stratified)
- **Label distribution (after merging 6 raw labels → 3 canonical):**

| Label | Count | % |
|-------|-------|---|
| analysis | 70 | 35% |
| hot_take | 95 | 47.5% |
| reaction | 35 | 17.5% |

Labeled CSV: [`labeled_data.csv`](labeled_data.csv)

---

## Fine-Tuning Setup

- **Base model:** `distilbert-base-uncased`
- **Training:** Google Colab T4 GPU
- **Hyperparameters:** 3 epochs, lr=2e-5, batch size 16, weight decay 0.01, warmup 50 steps
- **Hyperparameter note:** All defaults kept except the `Trainer` was subclassed as `WeightedTrainer` to apply inverse-frequency class weights to the cross-entropy loss. This was added after the first run collapsed all predictions to one class due to label imbalance (reaction: 17.5% of data). The weighted loss gave `reaction` a 1.87× penalty multiplier vs. `hot_take`'s 0.71×.

---

## Evaluation Report

### Results

| Model | Accuracy | Macro F1 |
|-------|----------|----------|
| Zero-shot baseline (Groq llama-3.1-8b-instant) | 0.767 | 0.75 |
| Fine-tuned DistilBERT | **0.833** | **0.81** |
| Improvement | **+0.066** (fine-tuned beats zero-shot baseline) | — |

### Confusion Matrix

![Confusion Matrix](confusion_matrix.png)

### Per-Class Metrics — Fine-Tuned Model

```
              precision    recall  f1-score   support

    analysis       0.77      0.91      0.83        11
    hot_take       0.86      0.86      0.86        14
    reaction       1.00      0.60      0.75         5

    accuracy                           0.83        30
   macro avg       0.88      0.79      0.81        30
weighted avg       0.85      0.83      0.83        30
```

### Per-Class Metrics — Zero-Shot Baseline (Groq llama-3.1-8b-instant)

```
              precision    recall  f1-score   support

    analysis       0.83      0.91      0.87        11
    hot_take       0.82      0.64      0.72        14
    reaction       0.57      0.80      0.67         5

    accuracy                           0.77        30
   macro avg       0.74      0.78      0.75        30
weighted avg       0.78      0.77      0.77        30
```

### Error Analysis — 3 Misclassified Examples

**Example 1**
- **Text:** `"He's literally unguardable tonight."`
- **True label:** `reaction`  **Predicted:** `hot_take`  **Confidence:** 0.39
- **Why it went wrong:** Short, assertive sentence with no explicit game-event marker. The model read "unguardable" as a strong opinion (hot_take pattern) rather than an in-game exclamation. The missing signal is temporal context — "tonight" alone wasn't enough to trigger the reaction class with only 25 training examples.

**Example 2**
- **Text:** `"Scottie Barnes will never be a #1 option. Toronto wasted a pick on him over Mobley."`
- **True label:** `hot_take`  **Predicted:** `analysis`  **Confidence:** 0.44
- **Why it went wrong:** The post references a specific draft comparison (Barnes vs. Mobley) which superficially resembles evidence-backed reasoning. The model over-weighted the presence of player names and a concrete claim, missing that no actual stats or evidence are cited — which is the defining rule for hot_take in planning.md.

**Example 3**
- **Text:** `"Looking at cap sheets, the Suns are $30M over the second apron. They literally cannot aggregate salaries in trades. They are completely stuck."`
- **True label:** `analysis`  **Predicted:** `hot_take`  **Confidence:** 0.45
- **Why it went wrong:** The confident, declarative tone ("literally cannot," "completely stuck") pushed the model toward hot_take. The phrase "looking at cap sheets" signals evidence-backed reasoning, but the model appears to have given more weight to the assertive sentence structure than to the cited financial figure — a legitimate gap in learning the evidence-vs-assertion decision rule.

### What the Model Learned vs. What I Intended

After consolidating to 3 labels and applying class-weighted loss, the model reached 83.3% accuracy with a macro F1 of 0.81 — meaning it genuinely learned meaningful boundaries rather than collapsing to one class. The `analysis` vs. `hot_take` boundary appears to have been learned correctly (86% F1 each), likely because the distinction between cited evidence and unsupported assertion produces consistent vocabulary signals across 49 and 66 training examples respectively. The remaining gap is in `reaction` recall (60%): the model still misses 2 out of 5 reaction test examples, which is consistent with `reaction` having only 25 training examples — too few to learn the full range of emotional expression patterns (short exclamations, emoji-heavy posts, game-specific references). With more data I would target 60+ reaction examples by collecting post-game threads where emotional responses dominate, and verify that the `reaction` label is not leaking into `hot_take` for posts that are both emotional and opinionated.

---

## Reflection

**One way the spec helped:** Writing the hard edge cases in planning.md before annotating forced me to define the `analysis` vs. `hot_take` boundary precisely — "a comparative claim without cited evidence is `hot_take`, even if plausible." Without that rule written down I would have inconsistently labeled borderline posts during collection, creating noise the model could never learn through. The final 86% F1 on both of those classes suggests the boundary was clean enough for the model to pick up.

**One way my implementation diverged from the spec and why:** The spec called for 3 labels (`analysis`, `hot_take`, `reaction`), but during annotation I added `Opinion`, `Argument`, and `Strategy/Tactics` because cases in the data felt distinct to me in the moment. This was the wrong call — the new labels overlapped heavily with existing ones and spread 200 examples across 6 classes (~33 each), directly causing the first run's 36.7% accuracy. Merging them back to 3 labels and re-training jumped accuracy to 83.3%. The lesson: trust the spec's label count; use a `notes` column for annotation uncertainty instead of creating new labels.

---

## AI Usage

**1. Accuracy improvement diagnosis (Milestone 5 iteration):** After the first run produced 36.7% accuracy with the model collapsing all predictions to `Strategy/Tactics`, I asked Claude to diagnose the root cause and recommend fixes. It identified three causes: too many labels for the dataset size, overlapping label definitions, and no class-weighted loss. It recommended merging to 3 labels, adding a `WeightedTrainer` subclass, and a dataset diagnosis cell. I accepted the merge and weighted loss fix, but overrode the suggestion to re-collect data — instead I merged in-place using a `MERGE_MAP` dict, which achieved 83.3% without collecting a single new example.

**2. Groq classification prompt (Section 5):** I asked Claude to write the zero-shot classification prompt using my label definitions and decision rules from planning.md. It produced a prompt with clear definitions and one example per class. I added the explicit decision rules block at the bottom ("If a claim compares players but cites no evidence → hot_take") because the first draft left the model to infer boundaries, and in spot-testing it was confusing `Opinion` with `Hot Take` on posts that were assertive but not strongly worded.

---

## Files

| File | Description |
|------|-------------|
| `planning.md` | Label taxonomy, edge cases, data plan, evaluation criteria (Milestone 2) |
| `labeled_data.csv` | Annotated dataset (Milestone 3) |
| `ai201_project3_takemeter_starter_clean.py` | Training + evaluation notebook (Milestones 4–5) |
| `evaluation_results.json` | Accuracy metrics JSON (Milestone 6) |
| `confusion_matrix.png` | Confusion matrix image (Milestone 6) |
| `collect_data.py` | Interactive CLI for building labeled_data.csv (Milestone 3 helper) |
