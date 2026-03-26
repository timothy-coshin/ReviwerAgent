# Academic Reviewer Agent - Usage Guide

## Quick Start

### Basic Usage

```bash
# Review a paper (thorough mode)
python review_paper.py paper.pdf

# Quick review (single perspective)
python review_paper.py paper.pdf --depth quick

# Save review to file
python review_paper.py paper.pdf --output review.md

# Target specific venue
python review_paper.py draft.pdf --venue ICML --output icml_review.md
```

### Installation

```bash
# Required packages
pip install anthropic pymupdf4llm

# Set API key
export ANTHROPIC_API_KEY='your-key-here'
```

## Review Modes

### 1. Quick Review (5-10 minutes)
- Single conservative methodologist perspective
- Focus on critical flaws only
- Good for: rapid feasibility check before investing more effort

```bash
python review_paper.py paper.pdf --depth quick
```

### 2. Thorough Review (15-20 minutes)
- Three perspectives: conservative, domain expert, generalist
- Detailed analysis with meta-review synthesis
- Statistical rigor check
- Vulnerability mapping
- Good for: pre-submission final check

```bash
python review_paper.py paper.pdf --depth thorough
```

### 3. Meta Review (30-40 minutes)
- Multiple runs with different random seeds
- Consensus extraction across runs
- Highest confidence analysis
- Good for: borderline decisions, controversial papers

```bash
python review_paper.py paper.pdf --depth meta
```

## Understanding Review Output

### Structure

```
# Meta-Review
[Synthesized assessment from all perspectives]
Recommendation: Accept / Weak Accept / Borderline / Weak Reject / Reject
Confidence: High / Medium / Low

# Contributions Analysis
For each contribution:
- Claim statement
- Supporting evidence
- Strength rating (STRONG/MODERATE/WEAK/SPECULATIVE)
- Defensibility score (0-10)

# Individual Perspectives
- Conservative Methodologist: experimental rigor focus
- Domain Expert: novelty and technical correctness focus
- Practical Generalist: clarity and impact focus

# Statistical Rigor Assessment
- Presence of significance tests
- Error bars / confidence intervals
- Multiple runs / variance reporting

# Vulnerabilities
- Critical issues (blocking)
- High priority issues
- Medium/low issues
```

### Interpreting Recommendations

**Accept** (Score 9-10)
- Strong contribution, rigorous experiments
- Minor revisions only
- High confidence will survive review

**Weak Accept** (Score 7-8)
- Good work with some concerns
- Addressable issues
- Likely acceptance with revisions

**Borderline** (Score 5-6)
- Significant concerns but salvageable
- Requires substantial revision or new experiments
- Depends on reviewer assignment

**Weak Reject** (Score 3-4)
- Fundamental issues present
- Would need major rework
- Consider lower-tier venue or workshop

**Reject** (Score 0-2)
- Critical flaws in methodology or claims
- Not suitable even with revision
- Needs complete redesign

## Common Use Cases

### Use Case 1: Pre-submission Check

**Goal**: Identify and fix issues before submission

```python
from reviewer import AcademicReviewer

reviewer = AcademicReviewer()

# Get review
review = review_paper_complete(
    'draft.pdf',
    depth='thorough',
    target_venue='NeurIPS'
)

# Focus on "must-fix" items
# Address critical vulnerabilities
# Strengthen weak contributions
# Add missing statistical tests
```

### Use Case 2: Contribution Statement Refinement

**Goal**: Make claims more defensible

```python
# Extract current contribution
claim = "We show that our method significantly outperforms all baselines across diverse datasets"

evidence = [
    "Table 2: 3 datasets tested",
    "Figure 3: improvements range 3-7%",
    "No significance tests reported"
]

# Optimize for defensibility
optimized = reviewer.optimize_contribution_statement(
    claim, 
    evidence, 
    target='defensive'
)

# Result might be:
# "Our method shows consistent improvements (3-7%) over baselines on three benchmarks"
# - Removed "significantly" (no statistical tests)
# - Changed "diverse datasets" to "three benchmarks" (more precise)
# - Removed absolute claim "outperforms all" → "improvements over"
```

### Use Case 3: Responding to Reviewer Comments

**Goal**: Draft rebuttals to actual reviews

```python
# You received reviews and need to respond

reviewer_comments = """
The paper claims to achieve "significant" improvements but provides no 
significance tests. The baselines also seem weak - why not compare to 
recent method X from 2024?
"""

paper_content = load_paper("paper.pdf")

# Generate rebuttal
rebuttal = reviewer.generate_rebuttal(
    review_text=reviewer_comments,
    paper_content=paper_content,
    strategy='acknowledge_then_defend'
)

# Output will structure response with:
# 1. Acknowledgment of concern
# 2. Clarification or defense
# 3. Commitment to revision
```

### Use Case 4: Vulnerability Analysis

**Goal**: Find weaknesses before reviewers do

```python
# Identify all potential attack vectors

sections = {
    'abstract': paper['abstract'],
    'methods': paper['methods'],
    'results': paper['results'],
    'related_work': paper['related_work']
}

vulnerabilities = reviewer.identify_vulnerabilities(sections)

# Prioritize by severity
critical = [v for v in vulnerabilities if v['severity'] == 'critical']
high = [v for v in vulnerabilities if v['severity'] == 'high']

# Address critical issues first (blocking)
# Then high priority (significantly improves chances)
```

## Advanced Features

### Custom Reviewer Personas

You can add your own reviewer perspective:

```python
custom_persona = """
You are a reviewer focused on reproducibility and open science.

Your priorities:
- Is code available?
- Are datasets properly documented?
- Can others replicate this work?
- Are hyperparameters fully specified?
- Is the evaluation protocol clear?

Standard: All experiments must be reproducible.
"""

# Use custom persona
review = reviewer.generate_review(
    paper_text,
    persona_prompt=custom_persona,
    target_venue='NeurIPS'
)
```

### Focus on Specific Aspects

```bash
# Focus on novelty assessment
python review_paper.py paper.pdf --focus novelty

# Focus on experimental rigor
python review_paper.py paper.pdf --focus rigor

# Focus on multiple aspects
python review_paper.py paper.pdf --focus novelty rigor clarity
```

### Venue-Specific Calibration

Different venues have different standards:

```bash
# Top-tier ML conferences (high bar)
python review_paper.py paper.pdf --venue NeurIPS
python review_paper.py paper.pdf --venue ICML
python review_paper.py paper.pdf --venue ICLR

# Top-tier NLP conferences
python review_paper.py paper.pdf --venue ACL
python review_paper.py paper.pdf --venue EMNLP

# Workshops (lower bar, preliminary work OK)
python review_paper.py paper.pdf --venue "NeurIPS Workshop"
```

## Integration with Research Workflow

### Recommended Workflow

1. **Initial Draft Complete** (Day 0)
   - Run quick review
   - Identify obvious issues
   - Check if idea is fundamentally sound

2. **First Revision** (Week 1)
   - Run thorough review
   - Address critical vulnerabilities
   - Strengthen weak contributions

3. **Near Final** (Week 2)
   - Run thorough review again
   - Check all previous issues are resolved
   - Polish contribution statements

4. **Pre-submission** (Day before deadline)
   - Run final thorough review
   - Verify no new issues introduced
   - Generate pre-emptive rebuttals for anticipated questions

5. **Post-rejection** (After reviews)
   - Compare reviewer concerns to tool's predictions
   - Use rebuttal generator for response
   - Identify what tool missed for future improvement

### Integration with Version Control

```bash
# Add review checkpoint to git workflow

git commit -m "Initial draft"
python review_paper.py draft.pdf --output reviews/v1.md

# Fix issues
git commit -m "Address critical vulnerabilities"
python review_paper.py draft.pdf --output reviews/v2.md

# Compare reviews
diff reviews/v1.md reviews/v2.md
```

## Tips for Best Results

### 1. Provide Complete Context

The tool works best with:
- Full paper (including related work, methods, results)
- Complete experimental details
- All tables and figures (with captions)

Minimal/incomplete drafts will get less useful feedback.

### 2. Run Multiple Times

For borderline cases, run the review 2-3 times:
- LLMs have variance
- Different runs may catch different issues
- Consensus across runs = high confidence

### 3. Don't Just Accept Feedback

The tool is critical by design, but:
- Not all criticisms are valid
- Consider your specific context
- Use judgment on what to fix vs. defend

### 4. Combine with Human Review

The tool is a complement, not replacement:
- Still get human co-author feedback
- Still send to trusted colleagues
- Tool is best at finding obvious issues

### 5. Iterate on Contributions

Use the contribution optimizer iteratively:

```python
# Round 1
original = "We show X significantly outperforms Y"
v1 = optimize(original, evidence, target='defensive')

# Round 2 - balance defensibility with impact
v2 = optimize(v1, evidence, target='balanced')

# Pick the version that fits your evidence
```

## Limitations

### What the Tool Does Well

✓ Identify methodological weaknesses
✓ Check claim-evidence alignment
✓ Spot missing statistical tests
✓ Flag overclaimed results
✓ Suggest more defensible phrasing
✓ Generate structured rebuttal drafts

### What the Tool Cannot Do

✗ Verify technical correctness (needs domain expertise)
✗ Check mathematical proofs rigorously
✗ Validate experimental code
✗ Assess true novelty (needs deep literature knowledge)
✗ Make final accept/reject decisions (needs human judgment)

### Known Issues

- May be overly critical on exploratory work
- Cannot fully assess visual/graphical content
- Limited understanding of domain-specific conventions
- May miss subtle novelty if not explicitly stated

## Troubleshooting

### Issue: Review is too harsh

**Solution**: The tool is calibrated for top-tier venues by default. For other venues:
```bash
python review_paper.py paper.pdf --venue "mid-tier"
```

### Issue: Missing key problems

**Solution**: Try:
- Running multiple times (variance in LLM)
- Using `--depth meta` for highest rigor
- Adding `--focus` to emphasize specific aspects

### Issue: Contradictory feedback

**Solution**: This is expected - different reviewers have different perspectives. Look for:
- Consensus issues (multiple perspectives agree)
- Perspective-specific feedback (only one perspective complains)

Prioritize consensus issues.

### Issue: Cannot parse contributions

**Solution**: Make sure your paper has clear contribution statements:
- Explicit "contributions" section or bullet points
- Clear claims in abstract/intro
- Well-defined problem and solution

## Examples

See `examples/` directory for:
- `strong_paper.pdf` + review
- `weak_paper.pdf` + review  
- `borderline_paper.pdf` + review
- Sample rebuttals

## Support

For issues or questions:
- Check this guide first
- Review the SKILL.md documentation
- Examine the code comments in `reviewer.py`

## Citation

If you find this tool useful for your research:

```bibtex
@software{academic_reviewer_2024,
  title={Academic Reviewer Agent: Multi-perspective Paper Analysis},
  author={Your Name},
  year={2024},
  url={https://github.com/yourusername/academic-reviewer}
}
```
