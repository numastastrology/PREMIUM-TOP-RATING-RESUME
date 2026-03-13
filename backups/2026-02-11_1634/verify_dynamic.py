import resume_processor
import os

# Dummy text for Dinesh
dinesh_text = """
DINESH KUMAR
dinesh.kumar@example.com | +91 12345 67890
Chennai, Tamil Nadu

SUMMARY
Experienced Mechanical Engineer with a focus on automotive manufacturing and assembly line optimization.

EXPERIENCE
AutoTech Solutions | Senior Engineer | 2018 - Present
- Led a team of 15 technicians to improve throughput by 25%.
- Implemented lean manufacturing principles.

EDUCATION
B.E. Mechanical Engineering, Anna University
"""

# Generate PDF for Dinesh
data = resume_processor.upgrade_content(dinesh_text)
output_file = resume_processor.generate_pdf(data, "Dinesh_Premium_Resume")

print(f"Generated: {output_file}")
if os.path.exists(output_file):
    print("Verification Success: Dinesh_Premium_Resume.pdf created.")
else:
    print("Verification Failure: PDF not found.")
