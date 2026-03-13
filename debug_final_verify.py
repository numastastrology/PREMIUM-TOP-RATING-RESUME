import resume_processor
import ai_rating_engine
import os

filename = 'T._GIRIBABU_Resume.pdf'
filepath = os.path.join('uploads', filename)

print(f"Testing with file: {filepath}")
text = resume_processor.extract_text(filepath)
data = resume_processor.parse_text_to_data(text, filename=filename)

print(f"\nNAME: {data['Name']}")
print(f"EXPERIENCE count: {len(data['Experience'])}")

# Check Name
if data['Name'] in ['T. GIRIBABU', 'T GIRIBABU']:
    print("SUCCESS: Name is correct!")
else:
    print(f"FAILURE: Name is '{data['Name']}'")

# Check Experience
companies = [exp['Company'] for exp in data['Experience']]
print(f"Companies found: {companies}")

expected_companies = ['Daimler', 'Ashok Leyland', 'Technical Stampings', 'Multi-Arc']
missing = [c for c in expected_companies if not any(c in found for found in companies)]

if not missing:
    print("SUCCESS: All companies found!")
else:
    print(f"FAILURE: Missing companies: {missing}")
