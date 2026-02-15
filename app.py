"""
Assignment Generator Flask Application
Professional architecture with service layers
"""

from flask import Flask, render_template, request, send_file, jsonify
import os
import uuid
from pathlib import Path
from datetime import datetime
import time

# Import our services
from services.content_service import ContentService
from services.reference_service import ReferenceService
from services.document_service import DocumentService
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Configuration
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-3.5-turbo')
OUTPUT_FOLDER = Path('outputs')
OUTPUT_FOLDER.mkdir(exist_ok=True)

# Initialize services
content_service = ContentService(api_key=OPENAI_API_KEY, model=OPENAI_MODEL)
reference_service = ReferenceService(api_key=OPENAI_API_KEY, model=OPENAI_MODEL)
document_service = DocumentService()


def cleanup_old_files(folder: Path, max_age_hours: int = 1):
    """Remove files older than specified hours"""
    current_time = time.time()
    for file_path in folder.glob('*'):
        if file_path.is_file():
            age_hours = (current_time - file_path.stat().st_mtime) / 3600
            if age_hours > max_age_hours:
                try:
                    file_path.unlink()
                except Exception:
                    pass


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    """
    Main endpoint to generate assignment
    
    Expected JSON:
    {
        "prompt": "string",
        "word_count": int (optional, default 1000),
        "num_references": int (optional, default 5)
    }
    """
    try:
        data = request.get_json()
        prompt = data.get('prompt', '').strip()
        word_count = int(data.get('word_count', 1000))
        num_references = int(data.get('num_references', 5))
        
        # Validation
        if not prompt:
            return jsonify({'error': 'Please enter a prompt'}), 400
        
        if word_count < 100 or word_count > 5000:
            return jsonify({'error': 'Word count must be between 100 and 5000'}), 400
        
        if num_references < 1 or num_references > 20:
            return jsonify({'error': 'Number of references must be between 1 and 20'}), 400
        
        # Step 1: Generate content
        try:
            content_data = content_service.generate_content(prompt, word_count)
            article = content_data['article']
            summary = content_data['summary_150_words']
        except Exception as e:
            return jsonify({
                'error': f'Error generating content: {str(e)}'
            }), 500
        
        # Step 2: Fetch references
        try:
            references = reference_service.get_references(
                topic=summary,
                n_refs=num_references,
                verify_dois=False  # Set to True for slower but verified DOIs
            )
            
            if not references:
                # Fallback to article without citations if no references found
                article_with_citations = article
            else:
                # Step 3: Add citations to article
                article_with_citations = content_service.add_citations(
                    article,
                    references
                )
        except Exception as e:
            # If references fail, proceed without them
            print(f"Reference error: {e}")
            article_with_citations = article
            references = []
        
        # Step 4: Create Word document
        try:
            file_id = str(uuid.uuid4())[:8]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f'assignment_{timestamp}_{file_id}.docx'
            output_path = OUTPUT_FOLDER / output_filename
            
            document_service.create_document(
                content=article_with_citations,
                references=references,
                output_path=output_path
            )
        except Exception as e:
            return jsonify({
                'error': f'Error creating document: {str(e)}'
            }), 500
        
        # Cleanup old files
        cleanup_old_files(OUTPUT_FOLDER)
        
        return jsonify({
            'success': True,
            'filename': output_filename,
            'download_url': f'/download/{output_filename}',
            'stats': {
                'word_count': len(article_with_citations.split()),
                'num_references': len(references)
            }
        })
    
    except Exception as e:
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500


@app.route('/download/<filename>')
def download(filename):
    """Serve generated document for download"""
    try:
        file_path = OUTPUT_FOLDER / filename
        
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404
        
        # Security: ensure file is in outputs folder
        if not file_path.resolve().parent == OUTPUT_FOLDER.resolve():
            return jsonify({'error': 'Invalid file path'}), 403
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
    except Exception as e:
        return jsonify({'error': f'Error downloading file: {str(e)}'}), 500


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'api_key_configured': bool(OPENAI_API_KEY),
        'model': OPENAI_MODEL
    })


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
