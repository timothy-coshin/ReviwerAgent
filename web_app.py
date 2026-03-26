#!/usr/bin/env python3
"""
Academic Reviewer - Web Interface

Simple Flask app for uploading papers and getting reviews
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import tempfile
import json
from pathlib import Path
import threading
from datetime import datetime

# Import our reviewer
from reviewer import AcademicReviewer, LLMClient, ReviewerPersona
from review_paper import read_paper, review_paper_complete

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()

# Store review results temporarily
review_results = {}


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/api/review', methods=['POST'])
def review_paper_api():
    """
    API endpoint for paper review
    
    Expects:
    - file: PDF file
    - api_key: API key
    - provider: 'anthropic' or 'openai'
    - depth: 'quick' or 'thorough'
    - venue: target venue
    """
    
    # Validate request
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.endswith('.pdf'):
        return jsonify({'error': 'Only PDF files supported'}), 400
    
    # Get parameters
    api_key = request.form.get('api_key')
    provider = request.form.get('provider', 'anthropic')
    depth = request.form.get('depth', 'quick')
    venue = request.form.get('venue', 'top-tier')
    
    if not api_key:
        return jsonify({'error': 'API key required'}), 400
    
    # Save uploaded file
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(upload_path)
    
    # Generate unique review ID
    review_id = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Store initial status
    review_results[review_id] = {
        'status': 'processing',
        'progress': 0,
        'message': 'Starting review...'
    }
    
    # Start review in background thread
    def run_review():
        try:
            # Update progress
            review_results[review_id].update({
                'progress': 10,
                'message': 'Reading paper...'
            })
            
            # Read paper
            paper_text = read_paper(upload_path)
            
            review_results[review_id].update({
                'progress': 20,
                'message': 'Initializing reviewer...'
            })
            
            # Initialize reviewer with provided API key
            llm_client = LLMClient(provider=provider, api_key=api_key)
            reviewer = AcademicReviewer(llm_client=llm_client)
            
            review_results[review_id].update({
                'progress': 30,
                'message': 'Extracting contributions...'
            })
            
            # Extract contributions
            contrib_prompt = reviewer.extract_contributions(paper_text)
            contrib_json = llm_client.generate(contrib_prompt)
            
            try:
                contrib_data = json.loads(contrib_json)
                contributions = contrib_data.get('contributions', [])
            except:
                contributions = []
            
            review_results[review_id].update({
                'progress': 50,
                'message': 'Generating multi-perspective reviews...'
            })
            
            # Generate reviews
            reviews = []
            personas = [ReviewerPersona.CONSERVATIVE]
            if depth == 'thorough':
                personas = [
                    ReviewerPersona.CONSERVATIVE,
                    ReviewerPersona.DOMAIN_EXPERT,
                    ReviewerPersona.GENERALIST
                ]
            
            for i, persona in enumerate(personas):
                progress = 50 + (i + 1) * (30 // len(personas))
                review_results[review_id].update({
                    'progress': progress,
                    'message': f'Review from {persona.value}...'
                })
                
                review_prompt = reviewer.generate_review(paper_text, persona, venue)
                review_text = llm_client.generate(review_prompt)
                reviews.append((persona, review_text))
            
            review_results[review_id].update({
                'progress': 85,
                'message': 'Synthesizing meta-review...'
            })
            
            # Synthesize meta-review
            synthesis_prompt = reviewer.synthesize_meta_review(reviews, paper_text)
            meta_review = llm_client.generate(synthesis_prompt)
            
            review_results[review_id].update({
                'progress': 95,
                'message': 'Finalizing...'
            })
            
            # Check statistical rigor
            sections = {'results': paper_text[paper_text.find('Results'):] if 'Results' in paper_text else paper_text}
            stat_check = reviewer.check_statistical_rigor(sections.get('results', ''))
            
            # Format output
            output = []
            output.append("# Academic Paper Review\n")
            output.append(f"**Target Venue**: {venue}\n")
            output.append(f"**Review Depth**: {depth}\n\n")
            output.append("---\n\n")
            
            output.append("# Meta-Review\n\n")
            output.append(meta_review)
            output.append("\n\n---\n\n")
            
            if contributions:
                output.append("# Contributions Analysis\n\n")
                for i, contrib in enumerate(contributions, 1):
                    output.append(f"## Contribution {i}\n")
                    output.append(f"**Claim**: {contrib.get('claim', 'N/A')}\n\n")
                    output.append(f"**Evidence**: {', '.join(contrib.get('evidence', []))}\n\n")
                    output.append(f"**Strength**: {contrib.get('strength', 'N/A')}\n\n")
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
            
            final_review = "".join(output)
            
            # Save to file
            output_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{review_id}_review.md")
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(final_review)
            
            # Update final status
            review_results[review_id].update({
                'status': 'completed',
                'progress': 100,
                'message': 'Review complete!',
                'review_text': final_review,
                'output_path': output_path
            })
            
        except Exception as e:
            review_results[review_id].update({
                'status': 'error',
                'progress': 0,
                'message': f'Error: {str(e)}'
            })
        
        finally:
            # Clean up uploaded file
            try:
                os.remove(upload_path)
            except:
                pass
    
    # Start background thread
    thread = threading.Thread(target=run_review)
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'review_id': review_id,
        'status': 'processing',
        'message': 'Review started'
    })


@app.route('/api/status/<review_id>')
def get_status(review_id):
    """Get review status"""
    if review_id not in review_results:
        return jsonify({'error': 'Review not found'}), 404
    
    result = review_results[review_id]
    response = {
        'status': result['status'],
        'progress': result['progress'],
        'message': result['message']
    }
    
    if result['status'] == 'completed':
        response['review_text'] = result['review_text']
    
    return jsonify(response)


@app.route('/api/download/<review_id>')
def download_review(review_id):
    """Download review as markdown file"""
    if review_id not in review_results:
        return jsonify({'error': 'Review not found'}), 404
    
    result = review_results[review_id]
    if result['status'] != 'completed':
        return jsonify({'error': 'Review not completed'}), 400
    
    return send_file(
        result['output_path'],
        as_attachment=True,
        download_name=f'review_{review_id}.md',
        mimetype='text/markdown'
    )


if __name__ == '__main__':
    print("="*80)
    print("Academic Reviewer - Web Interface")
    print("="*80)
    print("\nStarting server...")
    print("Open your browser and go to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("="*80)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
