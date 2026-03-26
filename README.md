# Academic Reviewer Agent

> Stanford-style multi-perspective paper review system with defensibility-focused analysis

**✨ Now supports both Anthropic Claude and OpenAI GPT-4!**  
**🌐 Includes web interface for easy use!**

## Quick Start

### Option 1: Web Interface (Easiest)

```bash
# Install dependencies
pip install -r requirements.txt

# Start web server
python web_app.py

# Open browser to http://localhost:5000
# Upload PDF, enter API key, get review!
```

### Option 2: Command Line

```bash
# Set API key (use either one)
export ANTHROPIC_API_KEY='sk-ant-...'
# OR
export OPENAI_API_KEY='sk-...'

# Review a paper
python review_paper.py paper.pdf --output review.md

# Specify provider explicitly
python review_paper.py paper.pdf --provider openai --output review.md
```

## Features

✅ **Multi-API Support**
- Anthropic Claude (recommended)
- OpenAI GPT-4

✅ **Web Interface**
- Upload PDF files
- Choose provider and depth
- Real-time progress tracking
- Download results as Markdown

✅ **Multi-perspective Review**
- Conservative methodologist
- Domain expert
- Practical generalist

✅ **Defensibility Assessment**
- 0-10 scoring for each claim
- Vulnerability identification
- Fix difficulty estimation

✅ **Statistical Rigor Check**
- Significance tests
- Error bars / confidence intervals
- Multiple runs / variance

✅ **Contribution Optimizer**
- Rewrites claims to be more defensible
- Matches evidence to claims

✅ **Rebuttal Generator**
- Structured responses to reviewer comments

## Installation

```bash
# Clone or extract the project
cd academic-reviewer

# Install dependencies (includes both APIs and Flask)
pip install -r requirements.txt

# Get API key from:
# - https://console.anthropic.com/ (Claude)
# - https://platform.openai.com/ (GPT-4)
```

## Usage

### Web Interface

**Start the server:**
```bash
python web_app.py
```

**Then open your browser to:** `http://localhost:5000`

**Features:**
- 📤 Drag & drop or click to upload PDF
- 🔑 Enter API key (Anthropic or OpenAI)
- ⚙️ Choose review depth (quick/thorough)
- 🎯 Set target venue (NeurIPS, ICML, etc.)
- 📊 Real-time progress updates
- 💾 Download review as Markdown

### Command Line Interface

**Basic usage:**
```bash
# Auto-detect provider from environment
python review_paper.py paper.pdf

# Specify provider explicitly
python review_paper.py paper.pdf --provider anthropic
python review_paper.py paper.pdf --provider openai

# Full options
python review_paper.py paper.pdf \
    --provider openai \
    --depth thorough \
    --venue ICML \
    --output review.md
```

**Options:**
- `--provider`: `anthropic` or `openai` (default: auto-detect)
- `--depth`: `quick` (5-10 min) or `thorough` (15-20 min)
- `--venue`: Target venue (e.g., NeurIPS, ICML, ACL)
- `--output`: Output file path
- `--api-key`: Provide API key directly (optional)

### Python API

```python
from reviewer import AcademicReviewer, LLMClient

# Initialize with specific provider
llm_client = LLMClient(
    provider="openai",  # or "anthropic"
    api_key="your-key-here"
)

reviewer = AcademicReviewer(llm_client=llm_client)

# Use reviewer
contributions = reviewer.extract_contributions(paper_text)
review = reviewer.generate_review(paper_text, persona, venue)
```

## API Key Setup

### Option 1: Environment Variables (Recommended)

```bash
# For Claude
export ANTHROPIC_API_KEY='sk-ant-...'

# For GPT-4
export OPENAI_API_KEY='sk-...'

# Make permanent (add to ~/.bashrc or ~/.zshrc)
echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> ~/.bashrc
source ~/.bashrc
```

### Option 2: Pass Directly

```bash
# Command line
python review_paper.py paper.pdf --api-key sk-ant-...

# Python
llm_client = LLMClient(provider="anthropic", api_key="sk-ant-...")
```

### Option 3: Web Interface

Just paste your API key in the form. It's never stored.

## Example Output

```markdown
# Meta-Review

This paper presents a graph-LLM integration method for multi-hop 
reasoning. The core contribution—continuous prompt optimization—is 
technically sound and well-executed. However, evaluation is limited 
to 3 similar datasets, weakening generalization claims.

**Recommendation**: Weak Accept
**Confidence**: High

## Critical Issues

1. **Limited dataset diversity** (High severity)
   - Impact: Cannot support "generalizes across diverse KGs" claim
   - Fix: Add 2+ datasets from different domains
   - Difficulty: Moderate (2-3 weeks)

2. **Missing significance tests** (High severity)
   - Impact: "Significantly outperforms" is not defensible
   - Fix: Add bootstrap/permutation tests
   - Difficulty: Easy (1-2 days)

## Contribution Analysis

### Contribution 1: "Continuous optimization outperforms discrete"
- Evidence: Table 2, Figure 3, Table 4 ablation
- Strength: STRONG
- Defensibility: 8.5/10
- Verdict: Well-supported, keep as-is

### Contribution 2: "Generalizes across diverse KG structures"
- Evidence: 3 open-domain factual KGs
- Strength: MODERATE
- Defensibility: 4.5/10
- Suggested revision: "shows consistent improvements on three benchmarks"
```

## Architecture

```
Web Interface (Flask)
    ↓
LLMClient (unified API)
    ↓
├─ Anthropic Claude API
└─ OpenAI GPT-4 API
    ↓
AcademicReviewer
    ↓
├─ Multi-perspective Review
├─ Defensibility Assessment
├─ Statistical Rigor Check
└─ Output Generation
```

## Files

```
academic-reviewer/
├── web_app.py            # Flask web interface
├── templates/
│   └── index.html        # Web UI
├── reviewer.py           # Core implementation (multi-API)
├── review_paper.py       # CLI tool
├── test_example.py       # Tests
├── requirements.txt      # Dependencies
├── README.md             # This file
├── USAGE.md              # Detailed usage guide
├── SUMMARY.md            # Comparison with Stanford
└── SKILL.md              # Complete documentation
```

## Requirements

- Python 3.8+
- One of:
  - Anthropic API key (recommended)
  - OpenAI API key

**Dependencies:**
```
anthropic>=0.40.0
openai>=1.0.0
pymupdf4llm>=0.0.10
PyMuPDF>=1.24.0
flask>=3.0.0
```

## When to Use Which Provider

### Anthropic Claude (Recommended)
- ✅ More critical and detailed reviews
- ✅ Better at following structured prompts
- ✅ Longer context window (200K tokens)
- ✅ More consistent output

### OpenAI GPT-4
- ✅ Faster response times
- ✅ More accessible API
- ✅ Good general performance
- ⚠️ May be less critical than Claude

**Our recommendation:** Use Claude for thorough reviews, GPT-4 for quick checks.

## Troubleshooting

### Web Interface

**Port 5000 already in use:**
```bash
# Use different port
python web_app.py
# Then edit the app.run line in web_app.py to use port 5001
```

**File upload fails:**
- Check file size (max 16MB)
- Ensure file is PDF
- Try from command line instead

### API Issues

**"API key not found":**
```bash
# Check environment
echo $ANTHROPIC_API_KEY
echo $OPENAI_API_KEY

# Or provide directly
python review_paper.py paper.pdf --api-key sk-...
```

**"Rate limit exceeded":**
- Wait a few minutes
- Use different API key
- Try other provider

### General Issues

**"No module named 'anthropic'":**
```bash
pip install -r requirements.txt
```

**PDF reading fails:**
```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get install libmupdf-dev

# Then reinstall
pip install --upgrade pymupdf pymupdf4llm
```

## Cost Estimates

### Anthropic Claude
- Quick review: ~$0.10-0.30
- Thorough review: ~$0.50-1.00
- Model: claude-sonnet-4

### OpenAI GPT-4
- Quick review: ~$0.20-0.50
- Thorough review: ~$0.80-1.50
- Model: gpt-4o

*Costs vary based on paper length and review depth*

## Security Notes

- API keys are never stored by the web interface
- Keys in environment are local to your machine
- All processing happens on your computer
- Only API calls go to Anthropic/OpenAI servers
- Uploaded files are deleted after review

## Contributing

Improvements welcome! Priority areas:
- Additional LLM providers (Gemini, etc.)
- Better PDF parsing
- More reviewer personas
- Field-specific calibrations

## License

MIT License

## Citation

If this tool helps your research:

```bibtex
@software{academic_reviewer_2024,
  title={Academic Reviewer Agent: Multi-perspective Paper Analysis},
  author={},
  year={2024},
  note={Supports Anthropic Claude and OpenAI GPT-4}
}
```

## Support

- 📖 See USAGE.md for detailed guide
- 📝 See SUMMARY.md for comparison with Stanford
- 🔧 See SKILL.md for full documentation
- 🐛 Issues? Check troubleshooting section above

---

**Remember:** This tool finds issues that would otherwise come from reviewers. Better to find them yourself first.
