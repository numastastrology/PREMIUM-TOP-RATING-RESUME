import resume_processor
import os

# Create dummy content (or use existing data in resume_processor)
# resume_processor.KANNAN_RESUME_DATA is used for generate_pdf

# Generate PDF
output_file = resume_processor.generate_pdf("dummy text", "Verification_Resume_Kannan")

if os.path.exists(output_file):
    print(f"Success: {output_file} generated.")
else:
    print("Failure: PDF not generated.")
