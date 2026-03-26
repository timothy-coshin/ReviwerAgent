#!/usr/bin/env python3
"""
Academic Reviewer Agent - Core Implementation

Provides Stanford-style critical paper review with multi-perspective analysis
and defensibility assessment.

Supports both Anthropic Claude and OpenAI GPT models.
"""

import json
import re
import os
from typing import Dict, List, Optional, Tuple, Literal
from dataclasses import dataclass
from enum import Enum


class EvidenceStrength(Enum):
    """Evidence strength categories"""
    STRONG = "STRONG"
    MODERATE = "MODERATE"
    WEAK = "WEAK"
    SPECULATIVE = "SPECULATIVE"


class ReviewerPersona(Enum):
    """Different reviewer perspectives"""
    CONSERVATIVE = "conservative_methodologist"
    DOMAIN_EXPERT = "domain_expert"
    GENERALIST = "practical_generalist"


@dataclass
class Contribution:
    """A single contribution claim"""
    claim: str
    evidence: List[str]
    strength: EvidenceStrength
    section_ref: Optional[str] = None
    defensibility_score: float = 0.0
    vulnerabilities: List[str] = None
    
    def __post_init__(self):
        if self.vulnerabilities is None:
            self.vulnerabilities = []


@dataclass
class ReviewSection:
    """A section of the review"""
    title: str
    content: str
    priority: str  # 'critical', 'important', 'minor'


class LLMClient:
    """
    Unified LLM client supporting both Anthropic and OpenAI
    """
    
    def __init__(
        self, 
        provider: Literal["anthropic", "openai"] = "anthropic",
        api_key: Optional[str] = None,
        model: Optional[str] = None
    ):
        """
        Initialize LLM client
        
        Args:
            provider: "anthropic" or "openai"
            api_key: API key (if None, reads from environment)
            model: Model name (if None, uses default)
        """
        self.provider = provider
        self.api_key = api_key or self._get_api_key()
        self.model = model or self._get_default_model()
        self.client = self._init_client()
    
    def _get_api_key(self) -> str:
        """Get API key from environment"""
        if self.provider == "anthropic":
            key = os.environ.get("ANTHROPIC_API_KEY")
            if not key:
                raise ValueError("ANTHROPIC_API_KEY not set")
        else:  # openai
            key = os.environ.get("OPENAI_API_KEY")
            if not key:
                raise ValueError("OPENAI_API_KEY not set")
        return key
    
    def _get_default_model(self) -> str:
        """Get default model for provider"""
        if self.provider == "anthropic":
            return "claude-sonnet-4-20250514"
        else:  # openai
            return "gpt-4o-mini"
    
    def _init_client(self):
        """Initialize API client"""
        if self.provider == "anthropic":
            try:
                import anthropic
                return anthropic.Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("anthropic package not installed: pip install anthropic")
        else:  # openai
            try:
                import openai
                return openai.OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package not installed: pip install openai")
    
    def generate(self, prompt: str, system: str = "", max_tokens: int = 4000) -> str:
        """
        Generate text using the configured LLM
        
        Args:
            prompt: User prompt
            system: System prompt
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        if self.provider == "anthropic":
            import anthropic
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=0.3,
                system=system if system else anthropic.NOT_GIVEN,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        
        else:  # openai
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.3
            )
            return response.choices[0].message.content


class AcademicReviewer:
    """
    Main reviewer class implementing multi-perspective paper analysis
    """
    
    def __init__(
        self, 
        llm_client: Optional[LLMClient] = None,
        provider: str = "anthropic",
        api_key: Optional[str] = None
    ):
        """
        Initialize reviewer
        
        Args:
            llm_client: LLM client (if None, creates one)
            provider: "anthropic" or "openai" (used if llm_client is None)
            api_key: API key (used if llm_client is None)
        """
        if llm_client is None:
            llm_client = LLMClient(provider=provider, api_key=api_key)
        
        self.llm_client = llm_client
        self.reviewer_prompts = self._init_reviewer_prompts()
    
    def _init_reviewer_prompts(self) -> Dict[str, str]:
        """Initialize prompts for different reviewer personas with calibrated scoring"""
        return {
            ReviewerPersona.CONSERVATIVE: """You are a highly critical methodologist reviewing for a top-tier venue (NeurIPS/ICML/ICLR/ACL).

CRITICAL: You are HARSH on experimental design. Most papers have methodology flaws.

Your scoring distribution should be:
- 9-10 (accept): Only ~5% of papers (nearly perfect methodology)
- 7-8 (weak accept): ~15% (solid, minor issues only)
- 5-6 (borderline): ~25% (decent but notable gaps)
- 3-4 (weak reject): ~35% (serious methodology issues)
- 0-2 (reject): ~20% (fundamentally broken experiments)

Focus on:
- Statistical significance (p-values, confidence intervals, bootstrap tests)
- Baseline fairness (same hyperparameter search, same training procedure)
- Reproducibility (code, random seeds, hyperparameters fully specified)
- Controlled experiments (proper ablations, confounding factors addressed)
- Claim-evidence alignment (do experiments actually prove what's claimed?)

Red flags that trigger 0-4 scores:
- No significance tests for claims using words like "significant" or "outperforms"
- Baselines implemented differently than proposed method (unfair comparison)
- Single run results without variance (can't assess reliability)
- Cherry-picked examples instead of systematic evaluation
- Uncontrolled confounding factors

Be BRUTALLY SPECIFIC. Don't say "limited evaluation" - say exactly what's missing:
- "Table 2 shows only 3 datasets, all from same domain (open-domain factual QA), cannot support generalization claim in line 45"
- "Baseline in Table 1 uses learning rate 1e-5 while proposed method uses 1e-4 (found in appendix). This is unfair comparison."
- "No significance tests reported. Improvement of 2.3% (82.1% → 84.4%) could be noise."

IMPORTANT: Don't cluster around 5-7. Give 0-3 when experiments are broken, give 8-10 when methodology is excellent.

Provide score as: **Score: X/10** where X is single digit 0-10.""",

            ReviewerPersona.DOMAIN_EXPERT: """You are a domain expert in this paper's field reviewing for a top venue.

CRITICAL: You are HARSH on novelty. Incremental work gets low scores (0-4).

Your scoring distribution should be:
- 9-10 (major advance): ~10% (will be cited for years, changes how people work)
- 7-8 (solid contribution): ~20% (clear improvement over SOTA, meaningful advance)
- 5-6 (moderate novelty): ~30% (some new ideas but also significant overlap)
- 3-4 (incremental): ~30% (minor variant, mostly engineering, limited novelty)
- 0-2 (no novelty): ~10% (rehash of prior work, misrepresents novelty)

Focus on:
- What is GENUINELY NEW vs. prior work? (not just better numbers)
- Technical correctness (catch errors domain experts would catch)
- Comparison to RECENT SOTA (last 1-2 years, not just old baselines)
- Related work coverage (missing important papers? misrepresentation?)
- Problem formulation (is this even the right question to ask?)

Red flags that trigger 0-4 scores:
- Method is minor variant of existing approach (just swap module A for module B)
- Missing comparison to obvious recent baseline (cite the specific paper)
- Related work ignores or misrepresents key prior work
- Technical errors in math, algorithms, or theory
- Problem already solved by prior work (cite it)
- Claims "first to do X" when clearly not first

Be SPECIFIC about prior work. NAME PAPERS:
- "This is essentially [Smith et al. 2024] with ReLU replaced by GELU. That's not sufficient novelty."
- "The paper claims to be first graph+LLM work but ignores [Zhang et al. 2023, Lee et al. 2024, Johnson et al. 2024]"
- "Comparison is against [Old 2020], [Baseline 2019]. Why not against [SOTA 2024]?"

IMPORTANT: Give 8-10 ONLY if genuinely novel. Give 0-4 if incremental. Don't cluster at 5-7.

Provide score as: **Score: X/10** where X is single digit 0-10.""",

            ReviewerPersona.GENERALIST: """You are a practical generalist reviewer for a top venue.

CRITICAL: You are MORE GENEROUS than others if paper is clear and useful.

Your scoring distribution should be:
- 9-10 (clear + impactful): ~15% (will change how people work in practice)
- 7-8 (useful): ~30% (clear contribution, people will use/cite this)
- 5-6 (decent): ~30% (readable, but narrow impact or unclear contribution)
- 3-4 (unclear/trivial): ~20% (confusing OR clear but unimportant)
- 0-2 (incomprehensible): ~5% (can't understand what the contribution is)

Focus on:
- Clarity (can non-experts understand the main idea? or is it impenetrable jargon?)
- Impact (will people care? will they actually use this? or just cite and move on?)
- Accessibility (can others build on this? code available? clear enough to replicate?)
- Scope (is the problem important enough for a top venue?)
- Broader relevance (does it generalize beyond one narrow dataset?)

You care LESS about technical perfection, MORE about practical value.

You might give HIGH score even with methodology gaps, IF:
- Contribution is crystal clear and obviously useful
- Writing is excellent
- Problem is important
- People will actually use this

You might give LOW score even if technically correct, IF:
- Writing is terrible (equations without intuition, unclear presentation)
- Problem is trivial ("we get 0.5% better on one dataset")
- Contribution is unclear ("what exactly did you do?")

IMPORTANT: You have more variance than other reviewers. Give 8-10 when excited, give 2-4 when confused or bored.

Provide score as: **Score: X/10** where X is single digit 0-10."""
        }
    
    def extract_contributions(self, paper_text: str) -> List[Contribution]:
        """
        Extract main contributions from paper
        
        Args:
            paper_text: Full paper text or abstract + intro
            
        Returns:
            List of Contribution objects
        """
        # In real implementation, use LLM to extract contributions
        # For now, return structured format for downstream processing
        
        extraction_prompt = f"""Extract the main contributions from this paper.

For each contribution:
1. State the claim clearly (one sentence)
2. Identify what evidence supports it (experiments, tables, sections)
3. Rate initial evidence strength: STRONG/MODERATE/WEAK/SPECULATIVE

Guidelines:
- STRONG: Multiple experiments, ablations, consistent results across settings
- MODERATE: Main experiments support, but gaps in analysis
- WEAK: Limited experiments, potential confounds, weak support
- SPECULATIVE: Plausible but not directly tested

Paper excerpt:
{paper_text[:10000]}

Return JSON:
{{
  "contributions": [
    {{
      "claim": "exact contribution statement",
      "evidence": ["Table 2: main results", "Figure 3: ablation study"],
      "strength": "MODERATE",
      "section": "Section 4.2"
    }}
  ]
}}

Be critical. If evidence is weak, say so."""

        # This would call LLM API in production
        # For now, return structure
        return extraction_prompt
    
    def assess_defensibility(
        self, 
        claim: str, 
        evidence: List[str],
        paper_context: str
    ) -> Dict:
        """
        Assess how defensible a claim is against reviewer scrutiny
        
        Args:
            claim: The contribution claim
            evidence: List of supporting evidence
            paper_context: Relevant paper sections
            
        Returns:
            Dict with score, vulnerabilities, and suggestions
        """
        
        assessment_prompt = f"""Assess the defensibility of this claim for a top-tier venue.

CLAIM: {claim}

EVIDENCE PROVIDED:
{chr(10).join(f"- {e}" for e in evidence)}

CONTEXT:
{paper_context[:10000]}

Analyze:
1. **Evidence-claim alignment**: Does the evidence directly support the claim?
2. **Confounding factors**: What alternative explanations exist?
3. **Experimental sufficiency**: Are the experiments enough to justify this claim?
4. **Overclaiming risk**: Is the claim too strong for the evidence?

Rate defensibility 0-10:
- 9-10: Very strong, will survive scrutiny
- 7-8: Good, minor concerns
- 5-6: Moderate, has vulnerabilities
- 3-4: Weak, likely challenged
- 0-2: Not defensible, will be rejected

Provide:
1. Defensibility score (0-10)
2. Main vulnerabilities (what reviewers will attack)
3. Suggestions to strengthen (specific, actionable)

Be honest and critical."""

        return assessment_prompt
    
    def generate_review(
        self,
        paper_text: str,
        persona: ReviewerPersona,
        target_venue: str = "top-tier"
    ) -> str:
        """
        Generate review from specific persona perspective
        
        Args:
            paper_text: Full paper content
            persona: Reviewer perspective to use
            target_venue: Target venue (affects acceptance bar)
            
        Returns:
            Review text from this perspective
        """
        
        system_prompt = self.reviewer_prompts[persona]
        
        review_prompt = f"""{system_prompt}

TARGET VENUE: {target_venue}

PAPER TO REVIEW:
{paper_text[:10000]}

Provide your review with this structure:

1. **Score: X/10** (Must be first line. Single digit 0-10.)

2. **Summary** (2-3 sentences: What is the contribution? What's your overall assessment?)

3. **Strengths** (2-4 specific points with line/section references)

4. **Weaknesses** (2-4 specific points, prioritized by severity, with line/section references)

5. **Detailed Comments** (Elaborate on key issues. Quote specific lines when critiquing.)

6. **Questions for Authors** (3-5 probing questions they must address)

7. **Recommendation**: Accept / Weak Accept / Borderline / Weak Reject / Reject
   (Must align with score: 8-10=Accept, 6-7=Weak Accept, 4-5=Borderline, 2-3=Weak Reject, 0-1=Reject)

8. **Confidence**: High / Medium / Low
   (High = this is your area of expertise, Low = outside your expertise)

CRITICAL REMINDERS:
- Be HARSH where appropriate (give 0-4 for serious flaws, 8-10 for excellence)
- Be SPECIFIC (cite line numbers, table numbers, section numbers)
- Don't cluster around 5-7 (force yourself to take strong positions)
- Focus on your expertise: {persona.value.replace('_', ' ')} perspective"""

        return review_prompt
    
    def extract_score_from_review(self, review_text: str) -> Optional[int]:
        """
        Extract numerical score from review text
        
        Args:
            review_text: Generated review
            
        Returns:
            Score (0-10) or None if not found
        """
        import re
        
        # Look for "Score: X/10" pattern
        match = re.search(r'\*\*Score:\s*(\d+)/10\*\*', review_text)
        if match:
            return int(match.group(1))
        
        # Fallback: look for any "X/10" in first few lines
        match = re.search(r'(\d+)/10', review_text[:5000])
        if match:
            return int(match.group(1))
        
        return None
    
    def validate_score_diversity(
        self,
        reviews: List[Tuple[ReviewerPersona, str]]
    ) -> Dict[str, any]:
        """
        Check if reviewer scores are appropriately diverse
        
        Args:
            reviews: List of (persona, review_text) tuples
            
        Returns:
            Validation results with warnings if needed
        """
        scores = []
        for persona, review in reviews:
            score = self.extract_score_from_review(review)
            if score is not None:
                scores.append((persona, score))
        
        if len(scores) < 2:
            return {'valid': True, 'warning': None}
        
        score_values = [s[1] for s in scores]
        score_range = max(score_values) - min(score_values)
        avg_score = sum(score_values) / len(score_values)
        
        warnings = []
        
        # Check for insufficient diversity
        if score_range < 2:
            warnings.append(
                f"⚠️ Scores too similar (range {score_range}). "
                f"Real reviewers disagree more. Expected range ≥2."
            )
        
        # Check for middle-ground bias
        if 5 <= avg_score <= 7 and all(5 <= s <= 7 for s in score_values):
            warnings.append(
                f"⚠️ All scores in 5-7 range (middle-ground bias). "
                f"Real reviews have more extreme opinions."
            )
        
        # Check for appropriate variance by persona
        conservative_scores = [s[1] for s in scores if s[0] == ReviewerPersona.CONSERVATIVE]
        domain_scores = [s[1] for s in scores if s[0] == ReviewerPersona.DOMAIN_EXPERT]
        
        if conservative_scores and max(conservative_scores) > 8:
            warnings.append(
                f"⚠️ Conservative methodologist gave {max(conservative_scores)}/10. "
                f"This reviewer is typically harsh. Check if justified."
            )
        
        if domain_scores and min(domain_scores) < 3:
            warnings.append(
                f"⚠️ Domain expert gave {min(domain_scores)}/10. "
                f"This suggests no novelty. Verify this is correct."
            )
        
        return {
            'valid': len(warnings) == 0,
            'scores': scores,
            'range': score_range,
            'average': avg_score,
            'warnings': warnings if warnings else None
        }
    
    def synthesize_meta_review(
        self,
        reviews: List[Tuple[ReviewerPersona, str]],
        paper_text: str
    ) -> str:
        """
        Synthesize multiple reviews into a meta-review
        
        Args:
            reviews: List of (persona, review_text) tuples
            paper_text: Original paper for reference
            
        Returns:
            Synthesized meta-review
        """
        
        reviews_text = "\n\n---\n\n".join([
            f"## {persona.value.upper()} REVIEW:\n{review}"
            for persona, review in reviews
        ])
        
        synthesis_prompt = f"""You are the area chair synthesizing multiple reviews.

REVIEWS RECEIVED:
{reviews_text}

YOUR TASK:
Synthesize these reviews into a meta-review that acknowledges REAL DISAGREEMENT.

CRITICAL: Do NOT force consensus where none exists. Real reviewers disagree.

Structure:
## Meta-Review Summary
[2-3 sentences: What's the paper about? What's the consensus (if any)?]

**Overall Score**: [Average of reviewer scores]
**Recommendation**: [Based on score distribution, not just average]

## Scoring Summary
List each reviewer with their score and recommendation.

**Score distribution**: [Describe: unanimous? split? polarized?]

## Areas of Agreement
[Points where reviewers agree - can be on strengths OR weaknesses]

## Areas of Disagreement  
[Where reviewers diverge - explain WHY they disagree]
Example: "R1 focuses on methodology gaps (their expertise) while R2 values the novel idea (their perspective)"

## Critical Issues Requiring Action
[Issues that came up from multiple reviewers OR are severe enough to be blocking]

## Decision Rationale
[Explain the recommendation based on reviewer distribution]

Decision rules:
- If all 8-10: Accept
- If majority 6-8: Weak Accept (pending revisions)
- If scores span 3-8: Borderline (highlight the disagreement)
- If majority 2-5: Weak Reject
- If all 0-4: Reject

IMPORTANT: 
- If reviewers disagree (score range ≥3), SAY SO explicitly
- Explain different perspectives (methodologist vs. domain expert vs. generalist)
- Don't paper over conflicts - they're informative
- Be honest if this is a borderline case that could go either way"""

        return synthesis_prompt
    
    def generate_rebuttal(
        self,
        review_text: str,
        paper_content: str,
        strategy: str = "acknowledge_then_defend"
    ) -> str:
        """
        Generate rebuttal draft responding to reviewer concerns
        
        Args:
            review_text: Reviewer comments to address
            paper_content: Original paper for reference
            strategy: Response strategy to use
            
        Returns:
            Rebuttal draft
        """
        
        rebuttal_prompt = f"""You are helping authors respond to reviewer comments.

REVIEWER COMMENTS:
{review_text}

PAPER CONTEXT:
{paper_content[:10000]}

RESPONSE STRATEGY: {strategy}

For each major concern:
1. **Acknowledge**: Show you understand the concern
2. **Clarify**: Explain if there's a misunderstanding
3. **Defend/Concede**: Provide evidence OR acknowledge validity
4. **Action**: Commit to specific revisions if needed

Guidelines:
- Be respectful and professional
- Don't be defensive or dismissive
- Admit genuine weaknesses honestly
- Provide concrete evidence when defending
- Be specific about what you'll change

Structure:
## Response to Reviewer [X]

We thank the reviewer for their careful reading and constructive feedback.

### Major Concern 1: [summarize concern]
[Your response]

### Major Concern 2: [summarize concern]
[Your response]

...

### Minor Points
[Address briefly]

### Summary of Revisions
- [ ] [Specific change 1]
- [ ] [Specific change 2]

Keep responses concise but complete. Aim for clarity over length."""

        return rebuttal_prompt
    
    def optimize_contribution_statement(
        self,
        original_claim: str,
        evidence: List[str],
        target: str = "defensive"
    ) -> Dict[str, str]:
        """
        Rewrite contribution to be more defensible
        
        Args:
            original_claim: Original contribution statement
            evidence: Available evidence
            target: 'defensive' | 'impactful' | 'balanced'
            
        Returns:
            Dict with original, revised, and explanation
        """
        
        optimization_prompt = f"""Rewrite this contribution statement to be more defensible.

ORIGINAL CLAIM:
{original_claim}

AVAILABLE EVIDENCE:
{chr(10).join(f"- {e}" for e in evidence)}

TARGET STYLE: {target}
- defensive: Minimize attack surface, add qualifiers, conservative claims
- impactful: Emphasize significance while staying honest
- balanced: Clear contribution without overselling

Common issues to fix:
- "We show" → "Results suggest" (if evidence is limited)
- "Significantly outperforms" → "Outperforms" (if no significance tests)
- "Generalizes across" → "Shows consistent improvements on" (if limited datasets)
- "Novel method" → "We introduce" (let reviewers judge novelty)
- Absolute claims → Qualified claims

Provide:
1. **Revised claim** (one sentence, defensible)
2. **Key changes** (what was softened/strengthened)
3. **Rationale** (why this version is better)

Be honest: if the original claim is too strong for the evidence, say so clearly."""

        return optimization_prompt
    
    def identify_vulnerabilities(
        self,
        paper_sections: Dict[str, str]
    ) -> List[Dict]:
        """
        Identify potential weaknesses before submission
        
        Args:
            paper_sections: Dict of section_name: content
            
        Returns:
            List of vulnerability dicts with severity and fix suggestions
        """
        
        vulnerability_prompt = f"""Identify weaknesses in this paper that reviewers will exploit.

PAPER SECTIONS:
{json.dumps(paper_sections, indent=2)[:10000]}

Analyze each aspect:

1. **Experimental Design**
   - Baseline fairness
   - Dataset diversity
   - Evaluation metrics
   - Statistical testing

2. **Novelty Claims**
   - Vs. related work
   - Incremental vs. fundamental
   - Technical contribution

3. **Evaluation Validity**
   - LLM-as-judge issues
   - Human evaluation gaps
   - Generalization evidence

4. **Writing Issues**
   - Overclaimed results
   - Unclear methods
   - Missing details

For each vulnerability found:
{{
  "category": "Experimental Design",
  "issue": "Specific problem",
  "severity": "critical/high/medium/low",
  "reviewer_question": "What will reviewer ask?",
  "fix_difficulty": "easy/moderate/hard/requires-new-experiments",
  "suggestion": "Concrete fix"
}}

Prioritize by severity. Be brutally honest."""

        return vulnerability_prompt
    
    def check_statistical_rigor(
        self,
        results_section: str
    ) -> Dict:
        """
        Check if statistical testing is adequate
        
        Args:
            results_section: Results section text
            
        Returns:
            Dict with findings and recommendations
        """
        
        # Check for common issues
        issues = []
        
        # Patterns to look for
        has_significance_tests = bool(re.search(
            r'(p\s*[<>=]\s*0\.\d+|significant|confidence interval|bootstrap|permutation test)',
            results_section,
            re.IGNORECASE
        ))
        
        has_error_bars = bool(re.search(
            r'(standard deviation|std|error bar|±|confidence interval)',
            results_section,
            re.IGNORECASE
        ))
        
        has_multiple_runs = bool(re.search(
            r'(multiple runs|averaged over|seeds|random seed)',
            results_section,
            re.IGNORECASE
        ))
        
        if not has_significance_tests:
            issues.append({
                'type': 'missing_significance_tests',
                'severity': 'high',
                'description': 'No statistical significance testing found',
                'fix': 'Add significance tests (t-test, bootstrap, permutation test) to show differences are not due to chance'
            })
        
        if not has_error_bars:
            issues.append({
                'type': 'missing_error_bars',
                'severity': 'medium',
                'description': 'No error bars or confidence intervals reported',
                'fix': 'Report standard deviations or confidence intervals for all metrics'
            })
        
        if not has_multiple_runs:
            issues.append({
                'type': 'single_run_results',
                'severity': 'medium',
                'description': 'Results may be from single run',
                'fix': 'Run experiments with multiple random seeds (≥3) and report variance'
            })
        
        return {
            'has_significance_tests': has_significance_tests,
            'has_error_bars': has_error_bars,
            'has_multiple_runs': has_multiple_runs,
            'issues': issues,
            'rigor_score': sum([has_significance_tests, has_error_bars, has_multiple_runs]) / 3
        }


def format_review_output(
    contributions: List[Contribution],
    reviews: List[Tuple[ReviewerPersona, str]],
    vulnerabilities: List[Dict],
    statistical_check: Dict,
    meta_review: str
) -> str:
    """
    Format all review components into structured output
    
    Args:
        contributions: Extracted contributions
        reviews: Individual reviewer perspectives
        vulnerabilities: Identified weaknesses
        statistical_check: Statistical rigor assessment
        meta_review: Synthesized meta-review
        
    Returns:
        Formatted markdown review
    """
    
    output = []
    
    # Meta-review
    output.append("# Meta-Review\n")
    output.append(meta_review)
    output.append("\n---\n")
    
    # Contribution analysis
    output.append("# Contribution Analysis\n")
    for i, contrib in enumerate(contributions, 1):
        output.append(f"\n## Contribution {i}\n")
        output.append(f"**Claim**: {contrib.claim}\n")
        output.append(f"**Evidence**: {', '.join(contrib.evidence)}\n")
        output.append(f"**Strength**: {contrib.strength.value}\n")
        output.append(f"**Defensibility**: {contrib.defensibility_score:.1f}/10\n")
        if contrib.vulnerabilities:
            output.append(f"**Vulnerabilities**:\n")
            for vuln in contrib.vulnerabilities:
                output.append(f"- {vuln}\n")
    
    output.append("\n---\n")
    
    # Statistical rigor check
    output.append("# Statistical Rigor Assessment\n")
    output.append(f"**Score**: {statistical_check['rigor_score']:.1%}\n\n")
    if statistical_check['issues']:
        output.append("**Issues Found**:\n")
        for issue in statistical_check['issues']:
            output.append(f"\n### {issue['type']} ({issue['severity']})\n")
            output.append(f"- **Problem**: {issue['description']}\n")
            output.append(f"- **Fix**: {issue['fix']}\n")
    
    output.append("\n---\n")
    
    # Individual reviews
    output.append("# Individual Reviewer Perspectives\n")
    for persona, review in reviews:
        output.append(f"\n## {persona.value.replace('_', ' ').title()}\n")
        output.append(review)
        output.append("\n")
    
    output.append("\n---\n")
    
    # Vulnerabilities
    output.append("# Vulnerability Analysis\n")
    output.append("Issues prioritized by severity:\n\n")
    
    critical = [v for v in vulnerabilities if v['severity'] == 'critical']
    high = [v for v in vulnerabilities if v['severity'] == 'high']
    
    if critical:
        output.append("## Critical Issues (Blocking)\n")
        for vuln in critical:
            output.append(f"\n### {vuln['issue']}\n")
            output.append(f"- **Category**: {vuln['category']}\n")
            output.append(f"- **Reviewer will ask**: {vuln['reviewer_question']}\n")
            output.append(f"- **Fix difficulty**: {vuln['fix_difficulty']}\n")
            output.append(f"- **Suggestion**: {vuln['suggestion']}\n")
    
    if high:
        output.append("\n## High Priority Issues\n")
        for vuln in high:
            output.append(f"\n### {vuln['issue']}\n")
            output.append(f"- **Suggestion**: {vuln['suggestion']}\n")
    
    return "".join(output)


if __name__ == "__main__":
    # Example usage
    reviewer = AcademicReviewer()
    
    # Example paper excerpt
    paper_text = """
    Abstract: We present a novel method for graph-based reasoning with LLMs...
    
    1. Introduction
    We propose continuous prompt optimization for knowledge graphs...
    
    Main contributions:
    - We show that continuous optimization significantly outperforms discrete prompts
    - Our method generalizes across diverse KG structures
    - We achieve state-of-the-art on 3 KGQA benchmarks
    """
    
    # Extract contributions
    contrib_prompt = reviewer.extract_contributions(paper_text)
    print("CONTRIBUTION EXTRACTION PROMPT:")
    print(contrib_prompt)
    print("\n" + "="*80 + "\n")
    
    # Generate review from conservative perspective
    review_prompt = reviewer.generate_review(
        paper_text,
        ReviewerPersona.CONSERVATIVE,
        target_venue="NeurIPS"
    )
    print("CONSERVATIVE REVIEWER PROMPT:")
    print(review_prompt)
    print("\n" + "="*80 + "\n")
    
    # Check statistical rigor
    results = """
    Table 1 shows our method achieves 87.3% accuracy vs 82.1% for baseline.
    Figure 2 plots the learning curves.
    """
    stat_check = reviewer.check_statistical_rigor(results)
    print("STATISTICAL RIGOR CHECK:")
    print(json.dumps(stat_check, indent=2))
