import resume_processor
import ai_rating_engine
import os

filename = 'T._GIRIBABU_Resume.pdf'
filepath = os.path.join('uploads', filename)

print(f"Testing with file: {filepath}")
text = resume_processor.extract_text(filepath)
data = resume_processor.parse_text_to_data(text, filename=filename)

print(f"\nNAME: {data['Name']}")
print(f"CONTACT: {data['Contact']}")
print(f"SUMMARY start: {data['Summary'][:1]}")
print(f"EXPERIENCE count: {len(data['Experience'])}")
for exp in data['Experience']:
    print(f"  {exp['Company']} ({exp['Date']})")

if data['Name'] == 'T. GIRIBABU':
    print("\nSUCCESS: Name correctly extracted from filename!")
else:
    print(f"\nFAILURE: Name is '{data['Name']}', expected 'T. GIRIBABU'")
