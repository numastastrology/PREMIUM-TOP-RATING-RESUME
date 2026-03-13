import resume_processor
import re

def test_dynamic_certs():
    print("Testing Dynamic Certifications...")
    
    # Simulating a resume text with its own certifications
    test_text = """
R. KANNAN
Chennai, India

CERTIFICATIONS
• AWS Certified Solutions Architect
• Google Cloud Professional Data Engineer
• HashiCorp Certified: Terraform Associate
"""
    
    # Parse the text
    data = resume_processor.parse_text_to_data(test_text)
    
    print(f"\nDetected Name: {data['Name']}")
    print(f"Certifications Count: {len(data['Certifications'])}")
    
    for cert in data['Certifications']:
        print(f" - {cert}")
        
    # Check if benchmark certs were overridden
    benchmark_certs = resume_processor.KANNAN_RESUME_DATA['Certifications']
    is_overridden = data['Certifications'] != benchmark_certs
    print(f"\nBenchmark Overridden? {is_overridden}")
    
    if is_overridden and "AWS" in data['Certifications'][0]:
        print("SUCCESS: Uploaded certifications took precedence!")
    else:
        print("FAILURE: Hardcoded certifications still present or priority wrong.")

    # Test empty upload fallback for Kannan
    empty_text = "R. KANNAN"
    empty_data = resume_processor.parse_text_to_data(empty_text)
    print(f"\nEmpty Upload Fallback Count: {len(empty_data['Certifications'])}")
    if empty_data['Certifications'] == benchmark_certs:
        print("SUCCESS: Correctly fell back to benchmark for empty upload.")
    else:
         print("FAILURE: No fallback or wrong data.")

if __name__ == "__main__":
    test_dynamic_certs()
