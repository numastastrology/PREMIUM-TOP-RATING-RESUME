import resume_processor
import re

def test_contact_merge():
    print("Testing Robust Contact Merge...")
    
    # Simulating a resume text with its own email but NO phone
    test_text = """
R. KANNAN
kannancsr4@gmail.com
Chennai, India
"""
    
    # Parse the text
    data = resume_processor.parse_text_to_data(test_text)
    
    print(f"\nDetected Name: {data['Name']}")
    print(f"Contact Entries: {data['Contact']}")
    
    # Check if phone is present in the merged output
    has_phone = any("+91 98410 33514" in c for c in data['Contact'])
    print(f"\nMobile Number Present? {has_phone}")
    
    if has_phone:
        print("SUCCESS: Mobile number was preserved via smart merge!")
    else:
        print("FAILURE: Mobile number was lost in the merge.")

if __name__ == "__main__":
    test_contact_merge()
