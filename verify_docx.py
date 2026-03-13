import resume_processor
import os

def test_docx_completeness():
    print("Testing Word Export Completeness...")
    
    # We'll use the benchmark data
    data = resume_processor.KANNAN_RESUME_DATA
    filename = "Test_Word_Export"
    
    output_path = resume_processor.generate_docx(data, filename)
    print(f"Word file generated at: {output_path}")
    
    # Check if file exists and has size
    if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
        print("SUCCESS: Word file generated with content.")
    else:
        print("FAILURE: Word file is missing or too small.")

    # In a more advanced test we'd use docx2txt to verify sections, 
    # but presence and size is a good first step.
    
if __name__ == "__main__":
    test_docx_completeness()
