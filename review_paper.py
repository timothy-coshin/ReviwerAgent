#!/usr/bin/env python3
"""
End-to-end Academic Paper Review System

Usage:
    python review_paper.py paper.pdf --depth thorough --venue NeurIPS
    python review_paper.py draft.txt --focus defensibility --output review.md
"""

import os
import sys
import argparse
import json
from pathlib import Path
from typing import List, Dict, Optional

# Import the reviewer module
from reviewer import (
    AcademicReviewer,
    ReviewerPersona,
    EvidenceStrength,
    format_review_output
)


def read_paper(file_path: str) -> str:
    """
    Read paper from various formats
    
    Args:
        file_path: Path to paper (PDF, txt, md, tex)
        
    Returns:
        Extracted text content
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Paper not found: {file_path}")
    
    suffix = path.suffix.lower()
    
    if suffix == '.pdf':
        # Use pymupdf4llm for PDF extraction
        try:
            import pymupdf4llm
            return pymupdf4llm.to_markdown(file_path)
        except ImportError:
            print("Warning: pymupdf4llm not installed, using basic extraction")
            # Fallback to basic PyMuPDF
            import fitz
            doc = fitz.open(file_path)
            text = []
            for page in doc:
                text.append(page.get_text())
            return "\n\n".join(text)
    
    elif suffix in ['.txt', '.md', '.tex']:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    else:
        raise ValueError(f"Unsupported file format: {suffix}")


def call_llm(prompt: str, system: str = "", llm_client=None) -> str:
    """
    Call LLM API for tasks
    
    Args:
        prompt: User prompt
        system: System prompt
        llm_client: LLM client (if None, creates new)
        
    Returns:
        LLM response
    """
    if llm_client is None:
        from reviewer import LLMClient
        # Try to determine provider from environment
        if os.environ.get("ANTHROPIC_API_KEY"):
            llm_client = LLMClient(provider="anthropic")
        elif os.environ.get("OPENAI_API_KEY"):
            llm_client = LLMClient(provider="openai")
        else:
            raise ValueError("No API key found. Set ANTHROPIC_API_KEY or OPENAI_API_KEY")
    
    return llm_client.generate(prompt, system)


def review_paper_complete(
    paper_path: str,
    depth: str = "thorough",
    target_venue: str = "top-tier",
    focus_areas: Optional[List[str]] = None,
    output_path: Optional[str] = None
) -> str:
    """
    Complete paper review workflow
    
    Args:
        paper_path: Path to paper file
        depth: 'quick' | 'thorough' | 'meta'
        target_venue: Target venue for calibration
        focus_areas: List of areas to emphasize
        output_path: Where to save review (optional)
        
    Returns:
        Complete review text
    """
    
    print(f"Reading paper from {paper_path}...")
    paper_text = read_paper(paper_path)
    
    print(f"Paper length: {len(paper_text)} characters")
    
    # Initialize reviewer
    reviewer = AcademicReviewer()
    
    # Step 1: Extract contributions
    print("\n[1/5] Extracting contributions...")
    contrib_prompt = reviewer.extract_contributions(paper_text)
    contrib_json = call_llm(contrib_prompt)
    
    # Parse contributions
    try:
        contrib_data = json.loads(contrib_json)
        contributions = []
        for c in contrib_data.get('contributions', []):
            contributions.append({
                'claim': c['claim'],
                'evidence': c['evidence'],
                'strength': c['strength']
            })
        print(f"   Found {len(contributions)} contributions")
    except json.JSONDecodeError:
        print("   Warning: Could not parse contributions, using fallback")
        contributions = []
    
    # Step 2: Multi-perspective review
    print("\n[2/5] Generating multi-perspective reviews...")
    reviews = []
    
    personas_to_use = [
        ReviewerPersona.CONSERVATIVE,
        ReviewerPersona.DOMAIN_EXPERT,
        ReviewerPersona.GENERALIST
    ]
    
    if depth == "quick":
        personas_to_use = [ReviewerPersona.CONSERVATIVE]  # Only methodologist for quick
    
    for persona in personas_to_use:
        print(f"   {persona.value}...")
        review_prompt = reviewer.generate_review(paper_text, persona, target_venue)
        review_text = call_llm(review_prompt)
        reviews.append((persona, review_text))
    
    # Step 3: Synthesize meta-review
    print("\n[3/5] Synthesizing meta-review...")
    synthesis_prompt = reviewer.synthesize_meta_review(reviews, paper_text)
    meta_review = call_llm(synthesis_prompt)
    
    # Step 4: Identify vulnerabilities
    print("\n[4/5] Identifying vulnerabilities...")
    
    # Extract sections (simple heuristic)
    sections = {}
    if "# Method" in paper_text or "## Method" in paper_text:
        sections['methods'] = paper_text[
            paper_text.find("Method"):paper_text.find("Method")+2000
        ]
    if "# Results" in paper_text or "## Results" in paper_text:
        sections['results'] = paper_text[
            paper_text.find("Results"):paper_text.find("Results")+2000
        ]
    
    vuln_prompt = reviewer.identify_vulnerabilities(sections)
    vuln_json = call_llm(vuln_prompt)
    
    try:
        vulnerabilities = json.loads(vuln_json)
        if isinstance(vulnerabilities, dict):
            vulnerabilities = vulnerabilities.get('vulnerabilities', [])
        print(f"   Found {len(vulnerabilities)} potential issues")
    except json.JSONDecodeError:
        vulnerabilities = []
    
    # Step 5: Statistical rigor check
    print("\n[5/5] Checking statistical rigor...")
    results_text = sections.get('results', paper_text)
    stat_check = reviewer.check_statistical_rigor(results_text)
    print(f"   Rigor score: {stat_check['rigor_score']:.1%}")
    
    # Format final output
    print("\nFormatting final review...")
    
    # Simple formatting (in real version would use format_review_output)
    output = []
    output.append("# Academic Paper Review\n")
    output.append(f"**Target Venue**: {target_venue}\n")
    output.append(f"**Review Depth**: {depth}\n\n")
    output.append("---\n\n")
    
    output.append("# Meta-Review\n\n")
    output.append(meta_review)
    output.append("\n\n---\n\n")
    
    output.append("# Contributions Analysis\n\n")
    for i, contrib in enumerate(contributions, 1):
        output.append(f"## Contribution {i}\n")
        output.append(f"**Claim**: {contrib['claim']}\n\n")
        output.append(f"**Evidence**: {', '.join(contrib['evidence'])}\n\n")
        output.append(f"**Initial Strength**: {contrib['strength']}\n\n")
    
    output.append("---\n\n")
    
    output.append("# Individual Reviewer Perspectives\n\n")
    for persona, review in reviews:
        output.append(f"## {persona.value.replace('_', ' ').title()}\n\n")
        output.append(review)
        output.append("\n\n")
    
    output.append("---\n\n")
    
    output.append("# Statistical Rigor Assessment\n\n")
    output.append(f"**Score**: {stat_check['rigor_score']:.0%}\n\n")
    for issue in stat_check['issues']:
        output.append(f"- **{issue['type']}** ({issue['severity']}): {issue['description']}\n")
        output.append(f"  - Fix: {issue['fix']}\n\n")
    
    if vulnerabilities:
        output.append("---\n\n")
        output.append("# Identified Vulnerabilities\n\n")
        for vuln in vulnerabilities[:10]:  # Top 10
            if isinstance(vuln, dict):
                output.append(f"### {vuln.get('issue', 'Unknown issue')}\n")
                output.append(f"- Category: {vuln.get('category', 'N/A')}\n")
                output.append(f"- Severity: {vuln.get('severity', 'N/A')}\n")
                output.append(f"- Fix: {vuln.get('suggestion', 'N/A')}\n\n")
    
    final_review = "".join(output)
    
    # Save if output path provided
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_review)
        print(f"\nReview saved to: {output_path}")
    
    return final_review


def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Academic Paper Reviewer - Critical analysis tool"
    )
    
    parser.add_argument(
        'paper',
        help='Path to paper (PDF, txt, md, tex)'
    )
    
    parser.add_argument(
        '--depth',
        choices=['quick', 'thorough', 'meta'],
        default='thorough',
        help='Review depth (default: thorough)'
    )
    
    parser.add_argument(
        '--venue',
        default='top-tier',
        help='Target venue (e.g., NeurIPS, ICML, ACL) for calibration'
    )
    
    parser.add_argument(
        '--focus',
        nargs='+',
        help='Focus areas: novelty, rigor, clarity, defensibility'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Output file path for review'
    )
    
    parser.add_argument(
        '--provider',
        choices=['anthropic', 'openai'],
        help='LLM provider (default: auto-detect from environment)'
    )
    
    parser.add_argument(
        '--api-key',
        help='API key (default: read from environment)'
    )
    
    args = parser.parse_args()
    
    try:
        review = review_paper_complete(
            paper_path=args.paper,
            depth=args.depth,
            target_venue=args.venue,
            focus_areas=args.focus,
            output_path=args.output
        )
        
        if not args.output:
            print("\n" + "="*80)
            print("REVIEW OUTPUT")
            print("="*80 + "\n")
            print(review)
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
