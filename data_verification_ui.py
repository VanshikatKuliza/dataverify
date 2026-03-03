#!/usr/bin/env python3
"""
Data Verification UI - View images and edit extracted data
"""
from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import os
from document_schemas import get_schema

app = Flask(__name__)

# CSV file path
CSV_FILE = "UG_Marksheets_Updated.csv"
DOCUMENTS_FOLDER = "UG_Marksheets_Kuliza"

def load_data():
    """Load CSV data"""
    return pd.read_csv(CSV_FILE)

def save_data(df):
    """Save CSV data"""
    df.to_csv(CSV_FILE, index=False)

def get_app_documents(app_id):
    """Get all document files for an application ID"""
    app_folder = os.path.join(DOCUMENTS_FOLDER, app_id, "Student")
    print(f"Looking for documents in: {app_folder}")
    print(f"Folder exists: {os.path.exists(app_folder)}")
    
    if os.path.exists(app_folder):
        files = [f for f in os.listdir(app_folder) if f.endswith(('.pdf', '.jpeg', '.jpg', '.png'))]
        file_paths = [os.path.join(app_folder, f) for f in sorted(files)]
        print(f"Found {len(file_paths)} documents: {file_paths}")
        return file_paths
    return []



@app.route('/')
def index():
    """Main page"""
    return render_template('verification.html')

def safe_value(val):
    """Convert pandas types to Python native types"""
    if pd.isna(val):
        return ''
    if isinstance(val, (pd.Int64Dtype, int)):
        return int(val)
    if isinstance(val, (pd.Float64Dtype, float)):
        return float(val)
    return str(val)

@app.route('/api/data')
def get_data():
    """Get all data"""
    df = load_data()
    records = []
    
    for idx, row in df.iterrows():
        records.append({
            'index': int(idx),
            'application_id': safe_value(row['application_id']),
            'scope_id': safe_value(row['scope_id_']),
            'university': safe_value(row['University_Institute_Name']),
            'first_name': safe_value(row['First Name']),
            'middle_name': safe_value(row['Middle Name']),
            'last_name': safe_value(row['Last Name']),
            'total_semesters': safe_value(row['Total Number of Semesters']),
            'flagged_for_review': safe_value(row['Flagged for Review']),
            'unique_id': safe_value(row['Unique ID']),
            'final_cgpa': safe_value(row['Final CGPA/Percentage: Whichever is explicitly mentioned (e.g., if the marksheet uses CGPA, extract CGPA; otherwise, use percentage).']),
            'cgpa_format': safe_value(row['CGPA/Percentage Format: Indicate the scoring format used.']),
            'branch': safe_value(row['Branch/Program Name']),
            'degree_name': safe_value(row['Degree Name']),
            'backlogs': safe_value(row['Overall Number of Backlogs/ATKT']),
            'tenure': safe_value(row['Course tenure (in months)']),
            'university_address': safe_value(row['University Address (As appearing on the marksheet).']),
            'semester_wise': safe_value(row['Semester-wise SGPA/Percentage']),
            'calculated_sgpa': safe_value(row['Calculated SGPA (Conditional): For backlog cases where SGPA is not provided, please calculate it based on total marks. (Logic is demonstrated in the sample sheet below).'])
        })
    
    return jsonify(records)

@app.route('/api/record/<int:record_index>')
def get_record(record_index):
    """Get single record"""
    df = load_data()
    row = df.iloc[record_index]
    
    app_id = safe_value(row['application_id'])
    documents = get_app_documents(app_id)
    
    return jsonify({
        'index': int(record_index),
        'application_id': app_id,
        'scope_id': safe_value(row['scope_id_']),
        'university': safe_value(row['University_Institute_Name']),
        'first_name': safe_value(row['First Name']),
        'middle_name': safe_value(row['Middle Name']),
        'last_name': safe_value(row['Last Name']),
        'total_semesters': safe_value(row['Total Number of Semesters']),
        'flagged_for_review': safe_value(row['Flagged for Review']),
        'unique_id': safe_value(row['Unique ID']),
        'final_cgpa': safe_value(row['Final CGPA/Percentage: Whichever is explicitly mentioned (e.g., if the marksheet uses CGPA, extract CGPA; otherwise, use percentage).']),
        'cgpa_format': safe_value(row['CGPA/Percentage Format: Indicate the scoring format used.']),
        'branch': safe_value(row['Branch/Program Name']),
        'degree_name': safe_value(row['Degree Name']),
        'backlogs': safe_value(row['Overall Number of Backlogs/ATKT']),
        'tenure': safe_value(row['Course tenure (in months)']),
        'university_address': safe_value(row['University Address (As appearing on the marksheet).']),
        'semester_wise': safe_value(row['Semester-wise SGPA/Percentage']),
        'calculated_sgpa': safe_value(row['Calculated SGPA (Conditional): For backlog cases where SGPA is not provided, please calculate it based on total marks. (Logic is demonstrated in the sample sheet below).']),
        'documents': documents
    })

@app.route('/api/save', methods=['POST'])
def save_record():
    """Save edited record"""
    data = request.json
    record_index = data['index']
    
    df = load_data()
    
    # Update the record with all fields
    df.at[record_index, 'University_Institute_Name'] = data.get('university', '')
    df.at[record_index, 'First Name'] = data.get('first_name', '')
    df.at[record_index, 'Middle Name'] = data.get('middle_name', '')
    df.at[record_index, 'Last Name'] = data.get('last_name', '')
    df.at[record_index, 'Total Number of Semesters'] = data.get('total_semesters', '')
    df.at[record_index, 'Flagged for Review'] = data.get('flagged_for_review', '')
    df.at[record_index, 'Unique ID'] = data.get('unique_id', '')
    df.at[record_index, 'Final CGPA/Percentage: Whichever is explicitly mentioned (e.g., if the marksheet uses CGPA, extract CGPA; otherwise, use percentage).'] = data.get('final_cgpa', '')
    df.at[record_index, 'CGPA/Percentage Format: Indicate the scoring format used.'] = data.get('cgpa_format', '')
    df.at[record_index, 'Branch/Program Name'] = data.get('branch', '')
    df.at[record_index, 'Degree Name'] = data.get('degree_name', '')
    df.at[record_index, 'Overall Number of Backlogs/ATKT'] = data.get('backlogs', '')
    df.at[record_index, 'Course tenure (in months)'] = data.get('tenure', '')
    df.at[record_index, 'University Address (As appearing on the marksheet).'] = data.get('university_address', '')
    df.at[record_index, 'Semester-wise SGPA/Percentage'] = data.get('semester_wise', '')
    df.at[record_index, 'Calculated SGPA (Conditional): For backlog cases where SGPA is not provided, please calculate it based on total marks. (Logic is demonstrated in the sample sheet below).'] = data.get('calculated_sgpa', '')
    
    save_data(df)
    
    return jsonify({'success': True, 'message': 'Record saved successfully'})

@app.route('/api/image/<path:image_path>')
def get_image(image_path):
    """Serve image or PDF file"""
    if os.path.exists(image_path):
        # Get file extension
        ext = os.path.splitext(image_path)[1].lower()
        
        # Set appropriate mimetype
        if ext == '.pdf':
            return send_file(image_path, mimetype='application/pdf')
        elif ext in ['.jpg', '.jpeg']:
            return send_file(image_path, mimetype='image/jpeg')
        elif ext == '.png':
            return send_file(image_path, mimetype='image/png')
        else:
            return send_file(image_path)
    else:
        return jsonify({'error': 'File not found'}), 404

@app.route('/api/schema/<doc_type>')
def get_doc_schema(doc_type):
    """Get schema for document type"""
    schema = get_schema(doc_type)
    if schema:
        return jsonify({
            'fields': list(schema['fields'].keys()),
            'description': schema['description']
        })
    return jsonify({'fields': [], 'description': 'Unknown'})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5007))
    app.run(host="0.0.0.0", port=port, debug=True)
