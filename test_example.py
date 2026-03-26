#!/usr/bin/env python3
"""
Test example showing the academic reviewer in action
"""

from reviewer import AcademicReviewer, ReviewerPersona, EvidenceStrength

# Example paper excerpt
EXAMPLE_PAPER = """
# Graph-Enhanced LLM Reasoning for Knowledge Graphs

## Abstract
We present GraphPrompt, a novel method for integrating knowledge graphs with 
large language models through continuous prompt optimization. Our approach 
significantly outperforms all baselines across diverse datasets, achieving 
state-of-the-art results on knowledge graph question answering tasks.

## 1. Introduction
Knowledge graph question answering (KGQA) remains a challenging problem...

Our main contributions are:
1. We show that continuous prompt optimization significantly outperforms 
   discrete prompt methods for graph reasoning
2. Our method generalizes across diverse knowledge graph structures
3. We achieve state-of-the-art performance on multiple KGQA benchmarks

## 4. Experiments

### 4.1 Datasets
We evaluate on three datasets: WebQuestions, ComplexWebQuestions, and MetaQA.

### 4.2 Results
Table 1 shows our method achieves 87.3% accuracy on WebQuestions vs. 82.1% 
for the strongest baseline. Similar improvements are observed on other datasets.

[Note: No error bars, no significance tests, no mention of multiple runs]

## 5. Conclusion
We have demonstrated that GraphPrompt significantly improves KGQA performance...
"""

def test_contribution_extraction():
    """Test contribution extraction"""
    print("="*80)
    print("TEST 1: Contribution Extraction")
    print("="*80)
    
    reviewer = AcademicReviewer()
    prompt = reviewer.extract_contributions(EXAMPLE_PAPER)
    
    print("\nGenerated prompt for LLM:")
    print("-" * 40)
    print(prompt[:500] + "...")
    print("\n✓ Contribution extraction prompt generated")

def test_statistical_rigor():
    """Test statistical rigor check"""
    print("\n" + "="*80)
    print("TEST 2: Statistical Rigor Check")
    print("="*80)
    
    results_section = """
    Table 1 shows our method achieves 87.3% accuracy on WebQuestions vs. 82.1% 
    for the strongest baseline. Similar improvements are observed on other datasets.
    Figure 2 plots the learning curves.
    """
    
    reviewer = AcademicReviewer()
    check = reviewer.check_statistical_rigor(results_section)
    
    print("\nStatistical Rigor Assessment:")
    print("-" * 40)
    print(f"Has significance tests: {check['has_significance_tests']}")
    print(f"Has error bars: {check['has_error_bars']}")
    print(f"Has multiple runs: {check['has_multiple_runs']}")
    print(f"Overall rigor score: {check['rigor_score']:.1%}")
    
    print("\nIssues found:")
    for issue in check['issues']:
        print(f"\n- {issue['type']} ({issue['severity']})")
        print(f"  Description: {issue['description']}")
        print(f"  Fix: {issue['fix']}")
    
    print("\n✓ Statistical rigor check complete")

def test_review_generation():
    """Test review generation"""
    print("\n" + "="*80)
    print("TEST 3: Review Generation (Conservative Methodologist)")
    print("="*80)
    
    reviewer = AcademicReviewer()
    prompt = reviewer.generate_review(
        EXAMPLE_PAPER,
        ReviewerPersona.CONSERVATIVE,
        target_venue="NeurIPS"
    )
    
    print("\nGenerated review prompt:")
    print("-" * 40)
    print(prompt[:800] + "...")
    print("\n✓ Review generation prompt created")

def test_defensibility_assessment():
    """Test claim defensibility assessment"""
    print("\n" + "="*80)
    print("TEST 4: Defensibility Assessment")
    print("="*80)
    
    claim = "We show that continuous optimization significantly outperforms discrete prompts"
    evidence = [
        "Table 1: 87.3% vs 82.1% accuracy",
        "Similar improvements on 2 other datasets"
    ]
    context = """
    Experiments on 3 datasets. No significance tests reported.
    No error bars. Results might be from single run.
    """
    
    reviewer = AcademicReviewer()
    prompt = reviewer.assess_defensibility(claim, evidence, context)
    
    print("\nClaim:", claim)
    print("\nEvidence:", evidence)
    
    print("\nGenerated defensibility assessment prompt:")
    print("-" * 40)
    print(prompt[:500] + "...")
    print("\n✓ Defensibility assessment prompt created")

def test_contribution_optimization():
    """Test contribution statement optimization"""
    print("\n" + "="*80)
    print("TEST 5: Contribution Statement Optimization")
    print("="*80)
    
    original = "We show that our method significantly outperforms all baselines across diverse datasets"
    evidence = [
        "3 datasets tested (all open-domain factual KGs)",
        "Improvements: 5.2%, 3.8%, 7.1%",
        "No significance tests performed"
    ]
    
    reviewer = AcademicReviewer()
    prompt = reviewer.optimize_contribution_statement(
        original,
        evidence,
        target='defensive'
    )
    
    print("\nOriginal claim:")
    print(f"  {original}")
    
    print("\nAvailable evidence:")
    for e in evidence:
        print(f"  - {e}")
    
    print("\nGenerated optimization prompt:")
    print("-" * 40)
    print(prompt[:600] + "...")
    print("\n✓ Contribution optimization prompt created")
    
    print("\nExpected improvements:")
    print("  - Remove 'significantly' (no stat tests)")
    print("  - 'all baselines' → 'baselines' (safer)")
    print("  - 'diverse datasets' → 'three benchmarks' (more precise)")
    print("  - Could become: 'Our method shows consistent improvements'")
    print("    '(3-7%) over baselines on three KGQA benchmarks'")

def test_rebuttal_generation():
    """Test rebuttal generation"""
    print("\n" + "="*80)
    print("TEST 6: Rebuttal Generation")
    print("="*80)
    
    review = """
    Major concerns:
    1. The paper claims "significant" improvements but provides no significance tests
    2. Why not compare to recent method X from 2024?
    3. All three datasets are similar (open-domain factual KGs) - generalization claims are not supported
    """
    
    reviewer = AcademicReviewer()
    prompt = reviewer.generate_rebuttal(review, EXAMPLE_PAPER)
    
    print("\nReviewer comments:")
    print(review)
    
    print("\nGenerated rebuttal prompt:")
    print("-" * 40)
    print(prompt[:600] + "...")
    print("\n✓ Rebuttal generation prompt created")
    
    print("\nExpected rebuttal structure:")
    print("  1. Acknowledge concern about significance tests")
    print("  2. Commit to adding them in revision")
    print("  3. Clarify why method X wasn't compared (if valid reason)")
    print("  4. Acknowledge generalization limitation, soften claim")

def demonstrate_workflow():
    """Demonstrate complete review workflow"""
    print("\n" + "="*80)
    print("COMPLETE WORKFLOW DEMONSTRATION")
    print("="*80)
    
    print("\nScenario: Researcher has a draft paper about Graph+LLM")
    print("Goal: Review before submission to NeurIPS")
    print()
    
    print("Step 1: Extract contributions")
    print("  → Identifies 3 main contribution claims")
    print("  → Maps each to supporting evidence")
    print()
    
    print("Step 2: Generate multi-perspective reviews")
    print("  → Conservative methodologist identifies:")
    print("    - Missing significance tests")
    print("    - No error bars or variance")
    print("    - Single run results suspected")
    print()
    print("  → Domain expert identifies:")
    print("    - Missing comparison to recent work")
    print("    - Limited dataset diversity")
    print("    - Overclaimed generalization")
    print()
    print("  → Generalist identifies:")
    print("    - Clear motivation (strength)")
    print("    - Results would be impactful if valid")
    print("    - Clarity issues in methods section")
    print()
    
    print("Step 3: Synthesize meta-review")
    print("  → Consensus weaknesses:")
    print("    1. CRITICAL: No statistical validation")
    print("    2. HIGH: Dataset diversity for generalization claims")
    print("    3. MEDIUM: Missing recent baselines")
    print()
    print("  → Recommendation: BORDERLINE / WEAK REJECT")
    print("  → Reason: Fixable issues but requires new experiments")
    print()
    
    print("Step 4: Assess defensibility of contributions")
    print("  → Contribution 1: 'continuous > discrete'")
    print("    Defensibility: 6/10 (needs significance tests)")
    print()
    print("  → Contribution 2: 'generalizes across diverse KGs'")
    print("    Defensibility: 3/10 (not defensible with current evidence)")
    print()
    print("  → Contribution 3: 'SOTA performance'")
    print("    Defensibility: 7/10 (reasonable if true, but needs validation)")
    print()
    
    print("Step 5: Generate action plan")
    print("\n  MUST-FIX (blocking):")
    print("    [ ] Add significance tests (bootstrap/permutation)")
    print("    [ ] Report error bars from multiple runs (≥3 seeds)")
    print()
    print("  SHOULD-FIX (substantially improves):")
    print("    [ ] Add 1-2 datasets from different domains")
    print("    [ ] Soften 'diverse KGs' → 'three benchmarks'")
    print("    [ ] Add recent baseline comparison")
    print()
    print("  NICE-TO-FIX (polish):")
    print("    [ ] Clarify methods section")
    print("    [ ] Add error analysis (when does method fail?)")
    print()
    
    print("Step 6: Revised contribution statements")
    print("\n  Original:")
    print("    'We show continuous optimization significantly outperforms'")
    print("    'discrete prompts across diverse datasets'")
    print()
    print("  Revised (defensive):")
    print("    'Our continuous optimization approach shows consistent'")
    print("    'improvements (3-7%, p<0.05) over discrete prompts on'")
    print("    'three KGQA benchmarks'")
    print()
    
    print("="*80)
    print("WORKFLOW COMPLETE")
    print("="*80)
    print("\nNext steps for researcher:")
    print("  1. Address MUST-FIX items (run new experiments)")
    print("  2. Revise contribution statements")
    print("  3. Re-run review to verify fixes")
    print("  4. Submit with confidence")

if __name__ == "__main__":
    print("\n" + "="*80)
    print("ACADEMIC REVIEWER AGENT - TEST SUITE")
    print("="*80)
    print("\nThis demonstrates the reviewer's capabilities without")
    print("actually calling the API (shows generated prompts instead)")
    print()
    
    test_contribution_extraction()
    test_statistical_rigor()
    test_review_generation()
    test_defensibility_assessment()
    test_contribution_optimization()
    test_rebuttal_generation()
    
    print("\n" + "="*80)
    demonstrate_workflow()
    
    print("\n" + "="*80)
    print("ALL TESTS PASSED")
    print("="*80)
    print("\nTo use with real API:")
    print("  export ANTHROPIC_API_KEY='your-key'")
    print("  python review_paper.py your_paper.pdf")
    print()
