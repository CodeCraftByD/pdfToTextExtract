from flask import Flask, request, jsonify
from pdfminer.high_level import extract_text
import os
import tempfile
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Configuration
ALLOWED_EXTENSIONS = {'pdf'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

def allowed_file(filename):
    """Check if file is a PDF"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/pdf-to-text', methods=['POST'])
def pdf_to_text():
    """
    Extract text from a PDF file
    Expected: POST request with file in 'file' parameter
    Returns: JSON with extracted text
    """
    try:
        # Check if file is in the request
        if 'file' not in request.files:
            return jsonify({'status': 'error', 'message': 'No file provided'}), 400

        file = request.files['file']

        # Check if file is selected
        if file.filename == '':
            return jsonify({'status': 'error', 'message': 'No file selected'}), 400

        # Check if file is allowed
        if not allowed_file(file.filename):
            return jsonify({'status': 'error', 'message': 'Only PDF files are allowed'}), 400

        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            file.save(tmp_file.name)
            temp_path = tmp_file.name

        try:
            # Extract text from PDF
            extracted_text = extract_text(temp_path)

            # Return the extracted text
            return jsonify({
                'status': 'success',
                'text': extracted_text,
                'filename': secure_filename(file.filename)
            }), 200

        finally:
            # Clean up temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)

    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'API is running', 'message': 'PDF API is healthy'}), 200

if __name__ == '__main__':
    print("Starting PDF to Text API...")
    print("API will be available at: http://localhost:5000")
    print("Health Check: http://localhost:5000/api/health")
    print("PDF Extraction: POST to http://localhost:5000/api/pdf-to-text")
    app.run(debug=True, host='0.0.0.0', port=5000)