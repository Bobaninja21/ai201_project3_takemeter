# TakeMeter — Planning Document
### AI201 · Project 3 · Milestone 2

---

## Community

**Subreddit:** r/nba

**Why this community?**
r/nba is text-heavy, consistently active, and spans a wide range of post types — from rigorous statistical breakdowns to pure emotional reactions after games. The discourse quality varies enormously within a single thread, making it a genuinely interesting classification target. The community's norms around evidence (you're expected to cite numbers or specific observations) make "analysis" vs. "hot_take" a meaningful, non-trivial boundary.

---

## Label Taxonomy

**Number of labels:** 3

### `analysis`
A post that makes a structured argument backed by statistics, historical comparison, or tactical observation. Evidence is specific and verifiable. The claim may be true or false, but it is supported rather than merely asserted.

**Example 1 (clear case):**
> "Jokic's assist rate on post-ups is 34% this season vs. 21% last year — his playmaking has genuinely improved, not just the counting stats."

**Example 2 (clear case):**
> "The Celtics' defensive rating drops 8 points when Tatum plays the 4 — their best lineups have him at the 3 with a true big behind him."

---

### `hot_take`
A post that asserts a strong, often contrarian or hyperbolic opinion with little or no supporting evidence. The rhetoric is designed to provoke reaction rather than build a case. The poster may believe it, but the argument structure is rhetorical, not evidential.

**Example 1 (clear case):**
> "LeBron is done. Washed. The league passed him by and nobody wants to admit it."

**Example 2 (clear case):**
> "Anyone saying Giannis isn't top 3 all time at his position is just being a hater at this point."

---

### `reaction`
A post expressing an immediate emotional response to a specific event — a game result, play, trade, or announcement. Little to no argument structure; the content is the emotion itself. Minimal punditry or analysis.

**Example 1 (clear case):**
> "HOLY SHIT THAT STEPBACK 🔥🔥🔥"

**Example 2 (clear case):**
> "I can't believe they traded him. This team is dead to me now."

---

## Hard Edge Cases

### Edge Case 1: `analysis` vs. `hot_take`
**Post:** "Kyrie is the most skilled ball-handler in NBA history, you can't convince me otherwise."

**Why it's hard:** The poster implies a comparative claim (historical superlative) that could be supported with data, but provides none. The phrase "you can't convince me otherwise" signals rhetorical closure rather than argument.

**Decision rule:** If a comparative or evaluative claim is made without any specific evidence (stats, examples, references), label it `hot_take`, even if the claim is plausible. Evidence is what makes it `analysis`.

---

### Edge Case 2: `reaction` vs. `hot_take`
**Post:** "This officiating is an absolute disgrace. The league is rigged."

**Why it's hard:** It's emotional (reaction) but also asserts a conspiracy-level claim (hot_take).

**Decision rule:** If the post is responding to a specific recent event AND the assertion is primarily expressive rather than argumentative, label it `reaction`. If the post builds even a minimal case ("here are three calls that went wrong"), it crosses into `hot_take` or `analysis`.

---

### Edge Case 3: Short analytical post
**Post:** "Wembanyama is going to be the best player of this generation."

**Why it's hard:** It's a prediction that *could* be analysis, but nothing is cited.

**Decision rule:** Predictions without cited reasoning are `hot_take`. A one-liner cannot be `analysis` unless it references something specific.

---

## Post-Annotation: Difficult Cases Encountered

These are examples from the actual dataset that took more than one pass to label. Each one exposed a gap in the original decision rules.

---

**Case 1 — ID 26 · Labeled: `hot_take`**
> "I'm done with this team. They have no heart. Blow it up and trade everyone."

**Why it was hard:** Purely emotional and reads like a `reaction`. But it makes an organizational claim ("blow it up") that isn't tied to a single specific in-game event — it could have been posted at any point in the season.

**Resolution:** Labeled `hot_take`. Rule added: if the post makes an assertion about team construction or personnel rather than expressing a real-time feeling about a play or result, it is `hot_take` even if the tone is emotional.

---

**Case 2 — ID 46 · Labeled: `reaction`**
> "He's literally unguardable tonight."

**Why it was hard:** "Unguardable" is a strong evaluative claim — exactly the pattern for `hot_take`. Without context it could appear in a debate thread.

**Resolution:** Labeled `reaction`. "Tonight" anchors it to a specific live event. Rule reinforced: any claim that includes a same-game temporal marker (`tonight`, `right now`, `that half`) defaults to `reaction` unless supporting evidence is cited.

---

**Case 3 — ID 143 · Labeled: `hot_take` (via Opinion merge)**
> "I feel like the league was way more physical in the 90s. Guys would get tackled going to the rim."

**Why it was hard:** It is a cross-era comparison — the same surface structure as `analysis`. Could easily be labeled `analysis` if skimmed.

**Resolution:** Labeled `hot_take`. "I feel like" signals subjectivity; no statistics, rule changes, or specific games are cited. Rule reinforced: a cross-era comparison with zero cited evidence is `hot_take`, regardless of how plausible the claim sounds.

---

**Case 4 — ID 171 · Labeled: `hot_take` (via Argument merge)**
> "You say he is washed, but his PER is still 24. That's top 15 in the league. He's just adapting his game."

**Why it was hard:** It cites a specific stat (PER 24, top 15) — the same evidence signal that defines `analysis`. A rater skimming for statistics would likely mark this `analysis`.

**Resolution:** Labeled `hot_take` (merged from Argument). The stat is cited to win a debate, not to build an independent analytical case. Rule added: a stat cited defensively in a rebuttal thread is `hot_take`; a stat cited to advance an unprompted standalone analysis is `analysis`.

---

**Case 5 — ID 11 · Labeled: `hot_take`**
> "The refs literally handed the Lakers that game. Rigged franchise for a rigged league."

**Why it was hard:** It reacts to a specific completed game — a strong `reaction` signal. But the second sentence ("rigged franchise") escalates into a general conspiracy claim that applies beyond the event.

**Resolution:** Labeled `hot_take`. Rule added: if a post contains both a reaction to a specific event AND a general assertion that transcends that event, the general assertion takes priority — label `hot_take` or `analysis` accordingly.

---

## Data Collection Plan

- **Source:** Reddit via manual copy (no API key required for public post text)
- **Target count:** 220+ posts (buffer for post-annotation drops)
- **Collection approach:** Browse r/nba, copy post titles + top-level comment text into CSV. Collect across different game days to avoid recency bias in one team/event.
- **Labeling process:** Label each post solo, then spot-check 20% against a second pass. Flag any post where the decision took more than 5 seconds as a potential hard case.
- **Expected distribution target:** ~33% each label; acceptable range 25–45% per label
- **CSV columns:** `text`, `label`, `notes` (notes column for annotation decisions — stripped before training)

---

## Evaluation Metrics

- **Primary metric:** Macro F1 — most meaningful because labels are roughly balanced and all three categories matter equally
- **Secondary metric:** Per-class precision and recall (classification_report)
- **Confusion matrix:** Expected confusion points: analysis↔hot_take (both involve opinions), reaction↔hot_take (both emotional)
- **Success threshold:** Fine-tuned model macro F1 > baseline Groq F1; absolute accuracy ≥ 65% on 3-class task (random = 33%)

---

## AI Tool Plan

### Where AI helps me:
1. **Label stress-testing (Milestone 2):** Paste edge cases into Claude and ask it to classify them. Compare its reasoning to my decision rule. If it disagrees, either refine the rule or note the ambiguity.
2. **Annotation assistance (Milestone 3):** For posts I'm genuinely unsure about, ask Claude with my full label definitions. Review and override — do not bulk-accept.
3. **Failure analysis (Milestone 6):** Paste misclassified posts to an LLM and ask it to find the common pattern. Use as a starting point for my own analysis.

### Where I do it myself:
- Every annotation decision
- All label definition writing
- Evaluation report interpretation
- Any changes to training hyperparameters (must document rationale)

### If I use LLM assistance on planning.md or README:
I'll disclose it in the AI Usage section of the README and describe one way the output diverged from what I wanted.

---

## Definition of Success

The classifier will be "genuinely useful" if:
- It can correctly sort a held-out post (one it was never trained on) into the right bucket ≥65% of the time
- It is not simply predicting the majority class — per-class recall should be > 0.40 for all labels
- The confusion matrix shows interpretable failure modes (e.g., analysis↔hot_take confusion makes sense; analysis↔reaction confusion would indicate a broken label boundary)
