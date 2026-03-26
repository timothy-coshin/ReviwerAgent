# Changelog

## Version 2.1 (Calibration Update) - 2024-03-26

### Major Changes

**Problem**: System was producing too many "borderline" / "weak accept" reviews (5-7 scores). All three reviewers converged on similar middle-ground opinions, which doesn't reflect real peer review.

**Solution**: Completely redesigned scoring calibration to match real review distributions.

### What Changed

#### 1. Persona-Specific Scoring Distributions

Each reviewer now has a realistic scoring distribution:

**Conservative Methodologist** (Harsh on methodology):
- 9-10: 5% (nearly perfect)
- 7-8: 15% (solid)
- 5-6: 25% (decent but gaps)
- 3-4: 35% (serious issues) ← Most common
- 0-2: 20% (broken)

**Domain Expert** (Harsh on novelty):
- 9-10: 10% (major advance)
- 7-8: 20% (solid contribution)
- 5-6: 30% (moderate novelty)
- 3-4: 30% (incremental) ← Most common
- 0-2: 10% (no novelty)

**Practical Generalist** (More generous):
- 9-10: 15% (clear + impactful)
- 7-8: 30% (useful) ← Most common
- 5-6: 30% (decent)
- 3-4: 20% (unclear/trivial)
- 0-2: 5% (incomprehensible)

#### 2. Forced Score Diversity

- System now validates that reviewers DON'T all give similar scores
- Expected score range: ≥2 points (e.g., 4, 6, 8 instead of 6, 6, 7)
- Warnings if all scores cluster in 5-7 range

#### 3. Specific Calibration Triggers

**Fatal flaws that trigger low scores (0-4):**
- LLM-as-judge without validation
- No statistical significance tests
- Unfair baseline comparisons
- Incremental novelty (minor variant of prior work)
- Missing recent related work

**Excellence that triggers high scores (8-10):**
- Novel + rigorous + clear
- Proper statistical tests + strong baselines
- Major advance over prior work
- Crystal clear writing + impactful contribution

#### 4. Explicit Disagreement Handling

Meta-reviews now:
- Report exact scores from each reviewer
- Acknowledge disagreements explicitly
- Explain WHY reviewers disagree (different expertise areas)
- Don't force artificial consensus

#### 5. Detailed Scoring Rubrics

Each persona now has explicit scoring guides:
- What earns 9-10 vs 7-8 vs 5-6 vs 3-4 vs 0-2
- Red flags that trigger rejection
- Standards for acceptance

### Example Outputs

**Before (v2.0):**
```
Reviewer A: 6/10 (Borderline)
Reviewer B: 6/10 (Weak Accept)
Reviewer C: 7/10 (Weak Accept)
Meta-review: Weak Accept (6.3/10)
```

**After (v2.1):**
```
Reviewer A (Conservative): 4/10 (Weak Reject)
  - "No significance tests. Table 2 baseline uses different hyperparameters."
  
Reviewer B (Domain Expert): 7/10 (Weak Accept)
  - "Novel idea, but evaluation could be stronger. Missing comparison to [Smith 2024]."
  
Reviewer C (Generalist): 6/10 (Borderline)
  - "Clear writing, interesting problem, but methodology concerns are valid."

Meta-review: Borderline (5.7/10)
  - Split decision. Methodologist raises valid experimental concerns while 
    Expert appreciates novelty. Recommend conditional accept if experiments improved.
```

### Calibration Examples Added

Added 4 complete worked examples showing expected score distributions:
1. **Strong paper**: 8-8-9 (unanimous accept)
2. **Borderline paper**: 3-6-7 (split, legitimate disagreement)
3. **Fatally flawed**: 1-3-4 (unanimous reject)
4. **Incremental paper**: 4-6-7 (disagreement on novelty)

### Technical Changes

**New functions in `reviewer.py`:**
- `extract_score_from_review()`: Parse numerical scores
- `validate_score_diversity()`: Check for middle-ground bias
- Updated prompts with scoring distributions

**Updated prompts:**
- All three personas now include scoring distributions
- Explicit anti-clustering instructions
- Specific examples of fatal flaws and excellence triggers

### Files Modified

- `SKILL.md`: Added calibration section (30+ new examples)
- `reviewer.py`: New scoring validation functions
- All reviewer prompts rewritten with distributions

### Backward Compatibility

✅ All existing functionality preserved
✅ CLI interface unchanged
✅ Web interface unchanged
✅ API unchanged

The update only affects the quality/diversity of generated reviews, not the interface.

### Migration Guide

No migration needed. Just use the updated code.

If you want the old behavior (more lenient, converging scores), you can:
1. Remove the distribution text from prompts
2. Skip the `validate_score_diversity()` check

### Testing

Recommended tests:
1. Review 10 different papers
2. Check score distributions:
   - Should NOT all be 5-7
   - Should have range ≥2 points
   - Should match persona patterns (Conservative harsh, Generalist generous)

### Known Issues

None. This is a prompt engineering update with no code breaking changes.

### Future Improvements

Potential next steps:
- Learn from user feedback (which scores match real reviews?)
- Add field-specific calibrations (ML vs NLP vs Theory)
- Add venue-specific calibrations (NeurIPS vs ICML vs Workshops)

---

## Version 2.0 - 2024-03-26

- Added OpenAI GPT-4 support
- Added web interface
- Dual API support (Anthropic + OpenAI)

## Version 1.0 - 2024-03-26

- Initial release
- Multi-perspective review
- Defensibility assessment
- Statistical rigor checking
