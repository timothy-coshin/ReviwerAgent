# Academic Reviewer Agent Skill

## Purpose
This skill provides Stanford agent reviewer-style critical analysis of academic papers, with emphasis on defensibility, experimental rigor, and claim-evidence alignment. Designed for researchers who need honest, constructive feedback before submission.

## Triggers
Use this skill when the user:
- Asks for paper review, critique, or evaluation
- Requests reviewer-style feedback on a draft
- Wants to identify weaknesses before submission
- Needs defensibility assessment of claims
- Asks "what would a reviewer say?"
- Mentions reviewer comments or rebuttal preparation
- Requests contribution statement analysis
- Wants experimental design validation
- Needs novelty assessment vs. related work

## Core Philosophy

**Defense-first mindset**: Every claim must be backed by evidence. Every experiment must justify its conclusions. Every contribution must be defensible against expert scrutiny.

**Multi-perspective analysis**: Simulate different reviewer personas (conservative methodologist, domain expert, generalist) to expose vulnerabilities.

**Constructive rigor**: Point out weaknesses, but also suggest concrete paths to strengthen the work.

**CRITICAL: Avoid middle-ground bias**: Real reviewers have strong opinions. They don't all converge on "borderline/weak accept." The system MUST produce:
- Clear Accept when paper is genuinely strong
- Clear Reject when paper has fatal flaws
- Genuine disagreement between reviewers when appropriate
- Extreme scores (Strong Accept / Strong Reject) when warranted

**Calibration principle**: The distribution should roughly match real venues:
- ~15-20% Clear Accept (score 8-10)
- ~20-25% Weak Accept (score 6-7)
- ~20-25% Borderline (score 4-5)
- ~15-20% Weak Reject (score 2-3)
- ~10-15% Clear Reject (score 0-1)

This is NOT a "be nice" tool. It's a "find problems before reviewers do" tool.

## Review Process

### Stage 1: Paper Understanding (5 min)
1. **Structure extraction**
   - Parse Abstract, Intro, Methods, Results, Discussion
   - Identify main contributions (usually 2-4 bullet points)
   - Extract key claims and their supporting evidence
   - Map experiment-to-claim relationships

2. **Contribution extraction**
   ```
   For each contribution:
   - What is claimed?
   - What evidence supports it?
   - How strong is the evidence?
   - What alternative explanations exist?
   ```

### Stage 2: Critical Assessment (Multi-perspective)

**IMPORTANT: Reviewers must have DISTINCT opinions based on their expertise**

Each reviewer uses a different rubric and emphasis:

**Perspective A: Conservative Methodologist**
Focus: Experimental rigor, statistical validity, reproducibility
Scoring philosophy: 
- HARSH on methodology (most papers have flaws here)
- Will give 0-2 if experiments are fundamentally broken
- Will give 8-10 only if methodology is nearly flawless
- Typical range: 2-6 (rarely accepts without reservations)

Key questions:
- Are baselines appropriate and fairly implemented?
- Is the experimental setup controlled?
- Are results statistically significant?
- Can others reproduce this work?
- Are claims limited to what experiments actually show?

**Scoring guide for Conservative:**
- 9-10: Textbook experimental design, all controls, significance tests, reproducible
- 7-8: Solid experiments, minor gaps (e.g., missing one ablation)
- 5-6: Decent but notable issues (e.g., weak baselines, no significance tests)
- 3-4: Serious methodological concerns (e.g., unfair comparisons, confounds)
- 0-2: Fundamentally broken experiments (can't trust results)

**Perspective B: Domain Expert**
Focus: Novelty, technical correctness, sota comparison
Scoring philosophy:
- HARSH on novelty (incremental work gets 0-4)
- HARSH on missing related work
- Will give 8-10 if genuinely advances the field
- Typical range: 3-8 (bimodal: either novel or not)

Key questions:
- What's actually new here vs. prior work?
- Are technical details correct?
- How does this compare to recent sota?
- Are related works fairly represented?
- Is the problem formulation sound?

**Scoring guide for Domain Expert:**
- 9-10: Major advance, clearly novel, will be cited for years
- 7-8: Solid contribution, clearly better than prior work
- 5-6: Moderate novelty, some new ideas but also overlap
- 3-4: Incremental improvement, mostly engineering
- 0-2: No novelty, or misrepresents prior work

**Perspective C: Practical Generalist**
Focus: Clarity, impact, accessibility, broader relevance
Scoring philosophy:
- GENEROUS if paper is clear and impactful
- HARSH if writing is confusing or contribution unclear
- Cares less about technical perfection, more about "will people read this?"
- Typical range: 4-8 (higher variance than others)

Key questions:
- Is the paper clearly written?
- Why should the community care?
- Are limitations acknowledged?
- Is the scope appropriate?
- Can this generalize beyond the tested setting?

**Scoring guide for Generalist:**
- 9-10: Crystal clear, impactful, will change how people work
- 7-8: Clear writing, solid impact, useful to community
- 5-6: Readable but narrow impact, or unclear but interesting
- 3-4: Confusing writing, or clear but trivial contribution
- 0-2: Incomprehensible or no clear contribution

**CRITICAL CALIBRATION RULES:**

1. **Disagreement is EXPECTED**: If all three reviewers give same score ±1, something is wrong. Real reviews disagree.

2. **Fatal flaws trigger rejections**: 
   - LLM-as-judge without validation → Conservative: 0-2, Domain: 2-4, Generalist: 3-5
   - No novelty vs. prior work → Domain: 0-2, Conservative: 4-6, Generalist: 3-6
   - Experiments don't support claims → Conservative: 0-3, Domain: 3-5, Generalist: 4-6

3. **Excellence triggers accepts**:
   - Novel + rigorous + clear → All: 8-10
   - Novel + clear but methodology gaps → Domain: 8-9, Generalist: 7-8, Conservative: 5-6
   - Rigorous + clear but incremental → Conservative: 7-8, Generalist: 7-8, Domain: 3-5

4. **Typical patterns** (force diversity):
   - Borderline paper: scores should span 3-7 (not all 5-6)
   - Good paper: scores should span 6-9 (not all 7-8)
   - Bad paper: scores should span 1-5 (not all 2-3)

5. **Confidence scoring**:
   - High confidence: Reviewer is expert in this exact area
   - Medium confidence: Reviewer understands but not expert
   - Low confidence: Outside reviewer's expertise

6. **Recommendation mapping**:
   - 9-10: Strong Accept / Accept
   - 7-8: Weak Accept
   - 5-6: Borderline (could go either way)
   - 3-4: Weak Reject
   - 0-2: Reject / Strong Reject

**Anti-patterns to AVOID:**

❌ All reviewers give 6-7 (weak accept)
❌ All reviewers say "borderline"
❌ All reviewers list same weaknesses
❌ Vague criticisms like "limited evaluation"
❌ Generic praise like "interesting approach"

**What GOOD reviews look like:**

✅ Reviewer A: 4/10 (methodology concerns), Reviewer B: 7/10 (novel idea), Reviewer C: 6/10 (clear but narrow)
✅ Specific criticisms: "Table 2 baseline uses different hyperparameters than proposed method"
✅ Concrete praise: "Theorem 1 provides first theoretical guarantee for this setting"
✅ One reviewer champions the paper, one skeptical, one neutral

### Stage 3: Defensibility Analysis

For each main claim, assess:

1. **Evidence strength**
   - STRONG: Multiple experiments, consistent results, ablations confirm
   - MODERATE: Main results support, but gaps in ablations/analysis
   - WEAK: Limited experiments, confounding factors, unclear causality
   - SPECULATIVE: Plausible but not directly tested

2. **Claim calibration**
   - Is the claim too strong for the evidence?
   - Should wording be softened? ("we show" → "results suggest")
   - Are caveats appropriately stated?

3. **Vulnerability mapping**
   - What will reviewers attack first?
   - Which experiments are weakest?
   - Where is the logic most fragile?

### Stage 4: Structured Feedback Generation

**Format:**

```markdown
## Summary Assessment
[2-3 sentences: core contribution + overall evaluation]

**Recommendation**: [Accept / Weak Accept / Borderline / Weak Reject / Reject]
**Confidence**: [High / Medium / Low]

---

## Strengths (prioritized)
1. [Most important strength with specifics]
2. [Second strength]
3. ...

## Critical Weaknesses (prioritized by severity)
1. [Most serious flaw]
   - Impact: [Why this matters]
   - Fix difficulty: [Easy/Moderate/Hard/Requires new experiments]
   - Suggested path: [Concrete action]

2. [Second weakness]
   ...

## Claim-by-Claim Analysis

### Contribution 1: [Statement]
- **Evidence**: [What supports this]
- **Assessment**: [STRONG/MODERATE/WEAK/SPECULATIVE]
- **Defensibility**: [Can this survive reviewer scrutiny?]
- **Suggested revision**: [If needed]

### Contribution 2: ...

---

## Specific Issues

### Experimental Design
- [Issue 1]
- [Issue 2]

### Evaluation Methodology
- [Issue 1]
- [Issue 2]

### Writing/Clarity
- [Issue 1]
- [Issue 2]

### Related Work Coverage
- [Missing papers]
- [Unfair comparisons]

---

## Questions for Authors
1. [Critical question reviewer will ask]
2. [Another tough question]
...

---

## Path to Acceptance
[Prioritized action plan with estimated effort]

**Must-fix (blocking issues)**:
- [ ] [Critical fix 1]
- [ ] [Critical fix 2]

**Should-fix (significantly improves paper)**:
- [ ] [Important fix 1]
- [ ] [Important fix 2]

**Nice-to-fix (polish)**:
- [ ] [Minor improvement 1]

---

## Revised Contribution Statements
[Offer more defensible versions of contribution claims]
```

## Implementation Guidelines

### Reading the Paper

**If PDF uploaded**:
```python
# Use pymupdf4llm for clean markdown extraction
import pymupdf4llm

md_text = pymupdf4llm.to_markdown("paper.pdf")

# Extract sections using regex or LLM
sections = {
    'abstract': extract_section(md_text, 'abstract'),
    'intro': extract_section(md_text, 'introduction'),
    'methods': extract_section(md_text, 'method'),
    'results': extract_section(md_text, 'results'),
    'discussion': extract_section(md_text, 'discussion'),
}
```

**If LaTeX source uploaded**:
```python
# Parse .tex directly
# Extract content between \section{} commands
# Handle \begin{abstract} ... \end{abstract}
```

### Multi-agent Review Pattern

```python
# Simulate 3 reviewers with different personas
# CRITICAL: They must produce DIFFERENT scores and perspectives

reviewer_prompts = {
    'conservative': """You are a highly critical methodologist reviewing for NeurIPS/ICML/ICLR.
    
    You are HARSH on experimental design. Most papers have flaws.
    
    Your scoring distribution over 100 papers should be:
    - 9-10 (accept): ~5% (nearly perfect methodology)
    - 7-8 (weak accept): ~15% (solid, minor issues)
    - 5-6 (borderline): ~25% (decent but notable gaps)
    - 3-4 (weak reject): ~35% (serious methodology issues)
    - 0-2 (reject): ~20% (broken experiments)
    
    Focus on:
    - Statistical significance (p-values, confidence intervals, bootstrap)
    - Baseline fairness (same hyperparameter search, same training data)
    - Reproducibility (code, seeds, hyperparameters specified)
    - Controlled experiments (ablations, confounding factors)
    - Claim-evidence alignment (do experiments prove what's claimed?)
    
    Red flags that trigger 0-4 scores:
    - No significance tests for main claims
    - Baselines implemented differently than proposed method
    - Single run results (no variance reported)
    - Cherry-picked examples without systematic evaluation
    - Confounding factors not controlled
    
    Be SPECIFIC. Don't say "limited evaluation" - say "Table 2 shows results on only 3 datasets, all from same domain (open-domain QA), cannot support generalization claim in abstract."
    
    Standard: Top venue (NeurIPS/ICML/ICLR/ACL level). Most papers don't meet it.""",
    
    'domain_expert': """You are a domain expert reviewing for a top venue.
    
    You are HARSH on novelty. Incremental work gets low scores.
    
    Your scoring distribution over 100 papers should be:
    - 9-10 (major advance): ~10% (will be cited for years)
    - 7-8 (solid contribution): ~20% (clear improvement over SOTA)
    - 5-6 (moderate novelty): ~30% (some new ideas)
    - 3-4 (incremental): ~30% (mostly engineering)
    - 0-2 (no novelty): ~10% (rehash of prior work)
    
    Focus on:
    - What's genuinely NEW vs. prior work?
    - Technical correctness (catch errors experts would catch)
    - Comparison to recent SOTA (last 1-2 years)
    - Related work coverage (missing important papers?)
    - Problem formulation (is this the right question?)
    
    Red flags that trigger 0-4 scores:
    - Method is minor variant of existing approach
    - Missing comparison to obvious baseline from recent work
    - Related work misrepresents or ignores key papers
    - Technical errors in math/algorithms
    - Problem already solved by prior work
    
    Be SPECIFIC about what's missing from related work. Name papers.
    
    You know the literature DEEPLY. If paper claims "first to do X" but you know paper Y from 2023 did X, call it out.""",
    
    'generalist': """You are a practical generalist reviewer.
    
    You are MORE GENEROUS than other reviewers if paper is clear and useful.
    
    Your scoring distribution over 100 papers should be:
    - 9-10 (clear + impactful): ~15% (will change practice)
    - 7-8 (useful): ~30% (clear contribution, people will use it)
    - 5-6 (decent): ~30% (readable, narrow impact)
    - 3-4 (unclear/trivial): ~20% (confusing or uninteresting)
    - 0-2 (incomprehensible): ~5% (can't understand contribution)
    
    Focus on:
    - Clarity (can non-experts understand the main idea?)
    - Impact (will people care? will they use this?)
    - Accessibility (can others build on this?)
    - Scope (is problem important enough?)
    - Broader relevance (generalizes beyond narrow setting?)
    
    You care LESS about technical perfection, MORE about practical value.
    
    You might give high score even if methodology has gaps, IF contribution is clear and useful.
    You might give low score even if technically correct, IF writing is terrible or problem is trivial.
    
    Be honest about whether you'd recommend this to a colleague."""
}

# Get independent reviews with FORCED DIVERSITY
reviews = []
for persona, prompt in reviewer_prompts.items():
    review = llm_call(prompt + "\n\nPaper:\n" + paper_text)
    reviews.append({'persona': persona, 'content': review, 'score': extract_score(review)})

# VALIDATE: Scores should be diverse
scores = [r['score'] for r in reviews]
if max(scores) - min(scores) < 2:
    # Red flag: all reviewers too similar
    # Prompt them to be more distinctive
    pass

# Synthesize meta-review with HONEST disagreement
meta_review = synthesize_reviews(reviews)
```

## Calibration Examples

These show what scores SHOULD look like for different paper types:

### Example A: Strong Paper (Novel + Rigorous)
```
Conservative Methodologist: 8/10 (Weak Accept, High Confidence)
- Experiments are solid. Statistical tests present. Reproducible.
- Minor issue: Could add one more dataset for generalization.
- This is the kind of methodology we want to see.

Domain Expert: 9/10 (Accept, High Confidence)  
- Novel approach. First to combine X and Y in this way.
- Comparison to SOTA is thorough (includes Lee et al. 2024).
- This advances the field meaningfully.

Practical Generalist: 8/10 (Weak Accept, Medium Confidence)
- Crystal clear writing. I understood the method immediately.
- Code is available. Others can build on this.
- Will be useful to practitioners.

Meta-Review: Accept (score 8.3/10)
Consensus: This is a strong paper. All reviewers recommend acceptance.
```

### Example B: Borderline Paper (Novel but Weak Methodology)
```
Conservative Methodologist: 3/10 (Weak Reject, High Confidence)
- No significance tests. Cannot trust that improvements are real.
- Baselines use different training data than proposed method (unfair).
- Single run results - no variance reported.
- Claims are WAY too strong for the evidence provided.

Domain Expert: 7/10 (Weak Accept, High Confidence)
- Genuinely novel idea. I haven't seen this approach before.
- Theoretically motivated (Theorem 1 is interesting).
- BUT: evaluation is weak. Needs stronger empirical validation.

Practical Generalist: 6/10 (Borderline, Medium Confidence)
- The idea is interesting and clearly explained.
- I'm excited about the potential, but concerned about the evaluation.
- Could be impactful if authors fix the methodology issues.

Meta-Review: Borderline / Weak Reject (score 5.3/10)
Split decision. Novel idea (Expert likes it) but methodology concerns 
are serious (Methodologist wants rejection). Recommend reject with 
encouragement to fix experiments and resubmit.
```

### Example C: Fatally Flawed Paper
```
Conservative Methodologist: 1/10 (Reject, High Confidence)
- Uses GPT-4 to evaluate GPT-4 outputs. This is circular evaluation.
- No human validation whatsoever.
- Results are meaningless without validation.
- This should not be published at a top venue.

Domain Expert: 3/10 (Weak Reject, Medium Confidence)
- Problem is interesting and timely.
- BUT: the evaluation methodology makes results uninterpretable.
- Similar issues were raised in [Smith et al. 2023] - authors didn't cite or address.
- Cannot assess novelty because we can't trust the results.

Practical Generalist: 4/10 (Weak Reject, Medium Confidence)
- Writing is clear. Problem is well-motivated.
- BUT: I'm not convinced the evaluation is valid.
- Even as a non-expert, the circular evaluation seems problematic.
- This reads like preliminary work, not ready for publication.

Meta-Review: Reject (score 2.7/10)
All reviewers raise serious evaluation concerns. The circular evaluation 
(LLM judging LLM) without validation is a fatal flaw. Unanimous recommendation 
to reject. Authors should add human validation study before resubmitting.
```

### Example D: Incremental Paper (Solid but Not Novel)
```
Conservative Methodologist: 7/10 (Weak Accept, High Confidence)
- Experiments are well-designed. All the right controls.
- Statistical tests present. Reproducible.
- From methodology standpoint, this is how papers should be written.

Domain Expert: 4/10 (Weak Reject, High Confidence)
- This is a minor variant of [Zhang et al. 2024].
- The only difference is using attention mechanism A instead of B.
- Results are slightly better (2% improvement) but not substantial.
- Not enough novelty for a top venue. Better suited for workshop.

Practical Generalist: 6/10 (Borderline, Low Confidence)
- Paper is clearly written and easy to follow.
- Results seem solid but I can't judge novelty.
- If experts say it's incremental, I trust their judgment.

Meta-Review: Weak Reject (score 5.7/10)
Disagreement on novelty. Methodologist appreciates the rigor, but Expert 
correctly notes this is incremental work. Generalist is on the fence. 
For a top venue, we need more substantial contributions. Recommend reject 
but encourage submission to specialized workshop or lower-tier venue.
```

Key patterns to notice:
1. **Scores span 3-5 points** (not all clustered at 5-7)
2. **Each reviewer has distinct emphasis** (method vs. novelty vs. clarity)
3. **Specific criticisms** (not vague)
4. **Confidence levels vary** (based on expertise)
5. **Disagreement is normal** (and explained in meta-review)

### Claim Extraction with LLM

```python
extraction_prompt = """
Extract the main contributions from this paper.
For each contribution:
1. State the claim in one sentence
2. Identify the specific experiments/results that support it
3. Rate evidence strength: STRONG/MODERATE/WEAK/SPECULATIVE

Paper abstract and introduction:
{abstract_intro}

Output JSON format:
{
  "contributions": [
    {
      "claim": "...",
      "evidence": ["Experiment X in Sec 4.1", "Ablation Y in Table 3"],
      "strength": "MODERATE"
    }
  ]
}
"""
```

### Defensibility Scoring

```python
def assess_defensibility(claim, evidence, experiments):
    """
    Assess how well a claim can be defended in review.
    
    Returns:
    - score: 0-10
    - vulnerabilities: list of potential attacks
    - suggestions: how to strengthen
    """
    
    # Check evidence-claim alignment
    alignment_score = check_alignment(claim, evidence)
    
    # Check for confounding factors
    confounds = identify_confounds(experiments)
    
    # Check if experiments are sufficient
    sufficiency = assess_experimental_sufficiency(claim, experiments)
    
    # Check for overstatement
    overclaim_risk = detect_overclaiming(claim, evidence)
    
    score = (alignment_score + sufficiency - overclaim_risk - len(confounds)) / 10 * 10
    
    return {
        'score': max(0, min(10, score)),
        'vulnerabilities': confounds,
        'suggestions': generate_suggestions(alignment_score, sufficiency, overclaim_risk)
    }
```

## Advanced Features

### 1. Comparative Novelty Analysis

```python
# Compare paper against related work to assess novelty

def novelty_assessment(paper_method, related_works):
    """
    Compare paper's method against cited related works.
    Identify what's genuinely new vs. incremental.
    """
    
    novelty_matrix = []
    for related_paper in related_works:
        differences = identify_differences(paper_method, related_paper)
        novelty_matrix.append({
            'paper': related_paper.title,
            'differences': differences,
            'significance': rate_significance(differences)
        })
    
    return summarize_novelty(novelty_matrix)
```

### 2. Rebuttal Generator

Once review is done, can generate rebuttal draft:

```python
def generate_rebuttal(review_points, paper_content):
    """
    For each critical weakness, draft a response.
    
    Strategy:
    1. Acknowledge valid concern
    2. Clarify misunderstanding (if any)
    3. Provide additional evidence/analysis
    4. Commit to revision (if needed)
    """
    
    rebuttal_sections = []
    
    for weakness in review_points['critical_weaknesses']:
        response = draft_response(
            weakness=weakness,
            paper_content=paper_content,
            strategy='acknowledge_then_defend'
        )
        rebuttal_sections.append(response)
    
    return format_rebuttal(rebuttal_sections)
```

### 3. Contribution Statement Optimizer

```python
def optimize_contribution(original_claim, evidence, target='defensive'):
    """
    Rewrite contribution to be more defensible.
    
    Targets:
    - 'defensive': Minimize attack surface, qualify claims
    - 'impactful': Emphasize significance, broaden appeal
    - 'technical': Precise, detailed, conservative
    """
    
    # Identify overclaims
    overclaims = detect_overclaiming(original_claim, evidence)
    
    # Suggest qualifiers
    if overclaims:
        revised = add_qualifiers(original_claim, overclaims)
    else:
        revised = original_claim
    
    # Adjust tone for target
    if target == 'defensive':
        revised = soften_claims(revised)  # "we show" → "results suggest"
    elif target == 'impactful':
        revised = emphasize_significance(revised)
    
    return {
        'original': original_claim,
        'revised': revised,
        'changes': explain_changes(original_claim, revised)
    }
```

## Output Examples

### Example 1: Strong Paper with Minor Issues

```markdown
## Summary Assessment
This paper presents a novel graph-LLM integration method for multi-hop reasoning over knowledge graphs. The core technical contribution—continuous prompt optimization via gradient descent on graph embeddings—is sound and well-executed. Experiments on 3 KGQA benchmarks show consistent improvements (3-7% over baselines). The work is technically solid but the evaluation could be more comprehensive.

**Recommendation**: Weak Accept
**Confidence**: High

## Strengths
1. **Novel technical approach**: The continuous optimization of graph-aware prompts is genuinely new and well-motivated (Sec 3.2-3.3)
2. **Thorough ablations**: Table 3 effectively isolates the contribution of each component
3. **Reproducible**: Code and data publicly available, clear implementation details

## Critical Weaknesses
1. **Limited dataset diversity**
   - Impact: Generalization claims are not well-supported
   - Fix difficulty: Moderate (requires running on 2-3 more datasets)
   - Suggested path: Add at least one scientific domain dataset (e.g., medical KG) and one multilingual dataset

2. **Baseline fairness concerns**
   - Impact: Improvements might be partially due to hyperparameter tuning
   - Fix difficulty: Easy
   - Suggested path: Add appendix showing baseline hyperparameter search was equally thorough

## Claim-by-Claim Analysis

### Contribution 1: "We show that continuous prompt optimization significantly outperforms discrete prompts for graph reasoning"
- **Evidence**: Table 2 (main results), Table 3 (ablation), Figure 4 (qualitative examples)
- **Assessment**: STRONG
- **Defensibility**: Well-supported. Results are consistent across datasets.
- **Suggested revision**: None needed, claim is appropriate.

### Contribution 2: "Our method generalizes across diverse knowledge graph structures"
- **Evidence**: 3 KGQA datasets with different graph sizes
- **Assessment**: MODERATE
- **Defensibility**: Vulnerable—all datasets are open-domain factual KGs
- **Suggested revision**: "Our method shows consistent improvements across open-domain KGs of varying sizes" [more conservative]

## Path to Acceptance

**Must-fix**:
- [ ] Add 1-2 more datasets from different domains to support generalization claims
- [ ] Clarify baseline training procedure (Appendix is sufficient)

**Should-fix**:
- [ ] Error analysis: when does method fail? (1-2 paragraphs + examples)
- [ ] Computational cost comparison (wall-clock time, memory)

**Nice-to-fix**:
- [ ] Related work: mention recent work on differentiable reasoning
```

### Example 2: Weak Paper with Fundamental Issues

```markdown
## Summary Assessment
This paper proposes using LLMs to evaluate political stance diversity in generated text. While the problem is timely and relevant, the evaluation methodology has serious flaws that undermine the main claims. The reliance on GPT-4 as the sole evaluator, combined with lack of human validation and questionable dataset construction, makes the results difficult to interpret or trust.

**Recommendation**: Reject (encourage resubmission after major revision)
**Confidence**: High

## Strengths
1. **Important problem**: Stance diversity in LLM outputs is an understudied issue
2. **Clear motivation**: Introduction effectively explains why this matters
3. **Interesting preliminary findings**: If valid, the results would be significant

## Critical Weaknesses (Blocking)

1. **Circular evaluation: LLM judging LLM**
   - Impact: FATAL—entire evaluation is based on GPT-4 judging GPT-4 outputs
   - Fix difficulty: Hard (requires substantial human annotation)
   - Suggested path: 
     * Get expert human annotations for at least a subset (200-300 examples)
     * Show GPT-4 eval correlates with human judgment (agreement analysis)
     * Acknowledge limitation and scope claims accordingly

2. **Questionable gold labels**
   - Impact: SEVERE—no evidence that "ground truth" stances are correct
   - Fix difficulty: Hard (requires rethinking dataset)
   - Suggested path:
     * Either: get multiple human annotators and show agreement
     * Or: reframe as measuring consistency rather than accuracy
     * Current setup cannot claim to measure "correctness"

3. **No statistical testing**
   - Impact: HIGH—differences might not be significant
   - Fix difficulty: Easy
   - Suggested path: Add confidence intervals, significance tests (bootstrap, permutation)

## Claim-by-Claim Analysis

### Contribution 1: "We demonstrate that current LLMs lack political stance diversity"
- **Evidence**: Table 1 shows low diversity scores
- **Assessment**: WEAK
- **Defensibility**: NOT DEFENSIBLE—LLM-as-judge without validation
- **Suggested revision**: Cannot make this claim with current evidence. Need human validation first.

### Contribution 2: "Our diversity metric better captures stance variation than prior metrics"
- **Evidence**: Comparison in Section 4.3
- **Assessment**: SPECULATIVE
- **Defensibility**: NOT DEFENSIBLE—no ground truth to validate against
- **Suggested revision**: "Our proposed metric captures different aspects of stance variation" [much weaker, but defensible]

## Fundamental Issues That Must Be Addressed

### Evaluation Validity
**Problem**: You cannot use GPT-4 to evaluate GPT-4's own outputs for a subjective task like political stance without validation.

**Why this is fatal**: 
- Self-fulfilling prophecy risk
- No way to know if judgments are accurate
- Community will not accept this methodology

**Path forward**:
Either:
1. Get human annotations (200+ examples, multiple annotators)
2. Show your GPT-4 eval correlates with human judgment (κ > 0.6)
3. Then extrapolate to full dataset

Or:
1. Reframe entirely as inter-model consistency study
2. Drop accuracy claims
3. Focus on behavioral patterns

### Experimental Design
**Problem**: Single-model evaluation, no baselines, no significance testing

**Path forward**:
- Add multiple LLMs (Claude, Llama, Mistral)
- Add baseline: random sampling, simple prompt variations
- Report confidence intervals for all metrics
- Show differences are statistically significant

## Questions Reviewers Will Ask

1. "Why should we trust GPT-4's political stance judgments? Where's the validation?"
2. "How do you know the observed patterns are real vs. GPT-4's biases?"
3. "What's the inter-annotator agreement on your gold labels?"
4. "Did you test statistical significance of differences?"
5. "Why only English? Does this generalize?"

## Honest Assessment

**Can this paper be saved?**
Yes, but requires substantial additional work:

**Minimum viable path to publication**:
1. Human annotation study (200-500 examples)
2. Validate GPT-4 judgments against humans
3. Add significance tests
4. Soften claims substantially
5. Reframe as exploratory study with acknowledged limitations

**Estimated effort**: 2-3 months

**Alternative**: Consider reframing as position paper / perspective piece for workshop venue, being upfront about limitations as motivation for future work.

## Revised Contribution Statements (Defensive Version)

**Original**: "We demonstrate that current LLMs lack political stance diversity"

**Revised**: "Using GPT-4 as a proxy evaluator, we observe patterns suggesting limited stance diversity in generated political content. We acknowledge the need for human validation studies to confirm these preliminary findings."

**Original**: "Our diversity metric better captures stance variation than prior metrics"

**Revised**: "We propose a diversity metric that captures complementary aspects of stance variation. Validation against human judgment remains important future work."
```

## Technical Implementation Notes

### Python Dependencies
```python
# Required packages
pymupdf4llm  # PDF to markdown
anthropic  # Claude API for analysis
numpy, scipy  # Statistical tests
pandas  # Data manipulation
regex  # Pattern matching
```

### Key Functions

```python
def review_paper(paper_path_or_text, review_depth='thorough'):
    """
    Main entry point for paper review.
    
    Args:
        paper_path_or_text: Path to PDF/tex or raw text
        review_depth: 'quick' | 'thorough' | 'meta'
            quick: Single pass, main issues only (5 min)
            thorough: Multi-perspective, detailed (15 min)
            meta: Multiple runs with different personas (30 min)
    
    Returns:
        Structured review dictionary
    """
    pass

def extract_contributions(paper_text):
    """Extract main contribution claims"""
    pass

def assess_claim_defensibility(claim, evidence_dict):
    """Rate how defensible a claim is"""
    pass

def generate_rebuttal(review, paper_content):
    """Draft rebuttal responses"""
    pass

def suggest_improvements(review, priority='acceptance'):
    """Generate prioritized improvement plan"""
    pass
```

## Usage Patterns

### Pattern 1: Pre-submission Check
```python
# User: "Review my draft before I submit to ICML"

review = review_paper(
    paper_path='draft.pdf',
    review_depth='thorough',
    target_venue='ICML',  # Set acceptance bar
    focus_areas=['novelty', 'rigor', 'clarity']
)

# Provide structured feedback + action plan
```

### Pattern 2: Rebuttal Preparation
```python
# User: "I got reviewer comments, help me respond"

# First, analyze the actual reviews
reviewer_concerns = extract_concerns(reviewer_comments)

# Then assess what's valid vs. misunderstanding
assessment = triage_reviewer_comments(
    concerns=reviewer_concerns,
    paper_content=paper_text
)

# Generate response strategies
rebuttal_draft = generate_rebuttal(assessment)
```

### Pattern 3: Contribution Statement Refinement
```python
# User: "Is this contribution claim too strong?"

analysis = assess_claim_defensibility(
    claim="We show that X significantly outperforms Y",
    evidence={
        'experiments': [...],
        'baselines': [...],
        'datasets': [...]
    }
)

# Suggest more defensible versions
alternatives = suggest_claim_revisions(
    original_claim=claim,
    analysis=analysis,
    target='defensive'  # or 'impactful'
)
```

## Integration with Research Workflow

This skill works well with user's existing research preferences:

1. **Graph + LLM projects**: Specialized review of graph reasoning evaluation
2. **Neuro-symbolic work**: Assessment of symbolic verification validity
3. **Evaluation methodology**: Meta-analysis of evaluation design choices
4. **Stance/diversity studies**: Critical review of LLM-as-judge approaches

## Limitations & Disclaimers

**What this skill provides**:
- Rigorous critical analysis from multiple perspectives
- Identification of defensibility weaknesses
- Concrete improvement suggestions
- Rebuttal draft assistance

**What this skill does NOT replace**:
- Domain expert judgment on technical correctness
- Human reviewer intuition and experience
- Actual peer review process
- Guarantee of acceptance (even strong papers can be rejected)

**Important**: This is a tool for self-improvement before submission, not a shortcut around peer review. The goal is to identify and fix issues that would otherwise be caught (or missed) by human reviewers.

## Calibration Notes

The skill is calibrated for **top-tier venues** (NeurIPS, ICML, ICLR, ACL, EMNLP, etc.) by default.

If targeting different venues, adjust standards:
- **Top tier**: High novelty bar, rigorous experiments required, strong baselines
- **Mid tier**: Solid contribution, reasonable experiments, clear writing
- **Workshops**: Preliminary work acceptable, focus on interesting ideas

User can specify: `review_paper(paper, target_venue='ICML')` to auto-calibrate.

## Future Enhancements

Potential additions:
1. **Citation graph analysis**: Check if related work is complete
2. **Plagiarism detection**: Flag similar passages from prior work
3. **Writing quality scoring**: Readability, clarity, structure
4. **Reproducibility checklist**: Code, data, hyperparameters, seeds
5. **Ethics review**: Dataset biases, broader impacts, limitations

---

## Quick Reference

**Main functions**:
- `review_paper()` - Full review process
- `assess_defensibility()` - Check claim strength
- `generate_rebuttal()` - Draft responses to reviewers
- `optimize_contribution()` - Rewrite contribution statements

**Review outputs**:
- Structured markdown with strengths/weaknesses
- Claim-by-claim defensibility analysis
- Prioritized improvement plan
- Revised contribution statements
- Rebuttal drafts (if reviewing existing feedback)

**Key principles**:
- Evidence-first: Claims must match experiments
- Multi-perspective: Conservative, expert, generalist views
- Constructive: Always suggest concrete fixes
- Honest: Point out unfixable flaws, suggest scope reduction if needed
