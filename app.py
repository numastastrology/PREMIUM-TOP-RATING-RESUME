import os
import json
from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
import resume_processor
import ai_rating_engine

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB limit

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'docx', 'doc'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Handle photo upload if provided
        photo_filename = None
        if 'photo' in request.files:
            photo = request.files['photo']
            if photo.filename != '' and photo.filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg'}:
                photo_ext = photo.filename.rsplit('.', 1)[1].lower()
                photo_filename = f"{os.path.splitext(filename)[0]}_photo.{photo_ext}"
                photo_path = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
                photo.save(photo_path)
        
        # Extract text immediately for preview/processing
        text = resume_processor.extract_text(filepath)
        
        return jsonify({
            'message': 'File uploaded successfully',
            'filename': filename,
            'photo_filename': photo_filename,
            'text_preview': text[:500] + '...' if text else "No text extracted."
        })
    return jsonify({'error': 'File type not allowed'}), 400

@app.route('/process', methods=['POST'])
def process_resume():
    data = request.json
    filename = data.get('filename')
    edited_content = data.get('edited_content')
    
    if not filename:
        return jsonify({'error': 'Filename missing'}), 400
        
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404

    # If user provided edited content, use it!
    if edited_content:
        upgraded_text = edited_content
        original_text = resume_processor.extract_text(filepath)
        # Save edited content to JSON immediately so downloads use it
        json_path = os.path.splitext(filepath)[0] + '.json'
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(upgraded_text, f, indent=4)
    else:
        # Check for saved profile first
        json_path = os.path.splitext(filepath)[0] + '.json'
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                upgraded_text = json.load(f)
            original_text = resume_processor.extract_text(filepath)
        else:
            # Simulate AI Processing
            original_text = resume_processor.extract_text(filepath)
            if original_text.startswith("Note: Legacy .doc"):
                return jsonify({'error': original_text}), 400
                
            upgraded_text = resume_processor.upgrade_content(original_text, filename=filename)
    
    # Calculate ratings (based on current state - original vs whatever we have now)
    rating_data = ai_rating_engine.evaluate(original_text, upgraded_text)
    
    return jsonify({
        'message': 'Resume processed successfully',
        'rating': rating_data,
        'upgraded_data': upgraded_text,
        'upgraded_text_preview': f"Premium Resume for {upgraded_text.get('Name', 'User')}",
        'is_saved': os.path.exists(json_path)
    })

@app.route('/save', methods=['POST'])
def save_resume():
    data = request.json
    filename = data.get('filename')
    content = data.get('content')
    
    if not filename or not content:
        return jsonify({'error': 'Missing filename or content'}), 400
        
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    json_path = os.path.splitext(filepath)[0] + '.json'
    
    try:
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(content, f, indent=4)
        return jsonify({'message': 'Profile saved successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<format_type>', methods=['POST'])
def download_resume(format_type):
    # In a real app, we'd probably use a session or database to retrieve the content
    # For this stateless demo, we'll re-process or accept the content from the client (less secure but ok for proto)
    # Better: re-read the uploaded file and re-upgrade.
    
    data = request.json
    filename = data.get('filename')
    sidebar_color = data.get('sidebar_color', '#2D4B7A')
    accent_color = data.get('accent_color', '#000080')
    main_bg_color = data.get('main_bg_color', '#FFFFFF')
    photo_filename = data.get('photo_filename')
    
    if not filename:
        return jsonify({'error': 'Filename missing'}), 400
        
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
    
    # Resolve photo path
    photo_path = None
    if photo_filename:
        candidate = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
        if os.path.exists(candidate):
            photo_path = candidate
    
    # Prioritize saved JSON if available
    json_path = os.path.splitext(filepath)[0] + '.json'
    if os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            upgraded_text = json.load(f)
    else:
        original_text = resume_processor.extract_text(filepath)
        upgraded_text = resume_processor.upgrade_content(original_text, filename=filename)
    
    output_filename = f"Premium_Resume_{os.path.splitext(filename)[0]}"
    
    if format_type == 'docx':
        output_path = resume_processor.generate_docx(upgraded_text, output_filename)
        return send_file(output_path, as_attachment=True, download_name=f"{output_filename}.docx")
    elif format_type == 'pdf':
        output_path = resume_processor.generate_pdf(upgraded_text, output_filename, 
                                                    sidebar_color=sidebar_color, 
                                                    accent_color=accent_color,
                                                    main_bg_color=main_bg_color,
                                                    photo_path=photo_path)
        return send_file(output_path, as_attachment=True, download_name=f"{output_filename}.pdf")
    else:
        return jsonify({'error': 'Invalid format'}), 400

if __name__ == '__main__':
    app.run(debug=True, port=9091)
