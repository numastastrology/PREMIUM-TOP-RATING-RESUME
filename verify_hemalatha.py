import resume_processor

# Use the exact text from the user's uploaded resume
test_text = """C. Hemalatha
Sub Divisional Engineer (SDE), BSNL
Tamilnadu Telecom Circle
Phone: 9486100153 | Email: hemalathachinnaraj1@gmail.com
________________________________________
Objective
To secure a deputation posting in a CDAC, where I can utilize my 22 years of BSNL experience, including expertise in mobile and enterprise telecom projects, and technical certifications to contribute effectively to national infrastructure development.
________________________________________
Professional Summary
Accomplished and dedicated Sub Divisional Engineer with 21 years of progressive experience in BSNL, including 10 years in mobile project execution and 10 years in Enterprise Business verticals. Proven expertise in large-scale telecom projects like the All India MPLS Network rollout, USOF 4G Saturation Project, and 4G Phase IX.2 network deployment. Cisco certified (CCNA, CCNP) and trained in 4G and 5G technologies.
________________________________________
Educational Qualifications
Degree	Institution	Year of Passing	Specialization	Remarks
Bachelor of Engineering (B.E.)	Arunai Engineering College	1998	Electrical & Electronics	Passed with Distinction
________________________________________
Professional Experience
Bharat Sanchar Nigam Limited (BSNL)
Designation: Sub Divisional Engineer (SDE)
Period: [22 years] - Present
Location: Tamilnadu Telecom Circle
Key Projects & Responsibilities:
Mobile Project Execution (10 Years)
Enterprise Business Vertical (10 Years)
Executed USOF 4G Saturation Project for Tamilnadu Telecom Circle
Planning and execution of 4G Phase IX.2 network in BSNL
Led All India MPLS project execution (UIIC, LVB, Ramaco Systems MPLS networks)
Implemented call center solutions, vanity numbers, and PRI for enterprise clients
________________________________________
Trainings & Certifications
Cisco Certified Network Associate (CCNA)
Cisco Certified Network Professional (CCNP - Routing)
5G Certification, NTIPRIT, Ghaziabad
4G Technology Training, BSNL Training Centre
________________________________________
Personal Details
Date of Birth: 28-03-1977
Gender: Female
Marital Status: Married
Nationality: Indian
"""

data = resume_processor.parse_text_to_data(test_text)

print("=" * 60)
print(f"NAME: {data['Name']}")
print(f"\nCONTACT ({len(data['Contact'])} items):")
for c in data["Contact"]:
    print(f"  - {c}")

print(f"\nSUMMARY ({len(data['Summary'])} points):")
for s in data["Summary"]:
    print(f"  - {s[:80]}...")

print(f"\nCORE COMPETENCIES ({len(data['CoreCompetencies'])} items):")
for c in data["CoreCompetencies"]:
    print(f"  - {c}")

print(f"\nEXPERIENCE POINTS ({len(data['Experience'][0]['Points'])} items):")
for p in data["Experience"][0]["Points"]:
    print(f"  - {p[:80]}")

print(f"\nEDUCATION ({len(data['Education'])} items):")
for e in data["Education"]:
    print(f"  - {e}")

print(f"\nACHIEVEMENTS ({len(data['Achievements'])} items):")
for a in data["Achievements"]:
    print(f"  - {a[:80]}")

print(f"\nCAREER HIGHLIGHTS ({len(data['CareerHighlights'])} items):")
for h in data["CareerHighlights"]:
    print(f"  - {h}")

# Check for known regressions
print("\n" + "=" * 60)
print("REGRESSION CHECKS:")
has_email = any("hemalatha" in c.lower() for c in data["Contact"])
has_phone = any("9486100153" in c for c in data["Contact"])
no_dup_company = not any("Bharat Sanchar" in p for p in data["Experience"][0]["Points"])
no_dup_designation = not any("Designation" in p for p in data["Experience"][0]["Points"])
no_dup_period = not any("Period" in p for p in data["Experience"][0]["Points"])
has_competencies = len(data["CoreCompetencies"]) >= 4
has_5pt_summary = len(data["Summary"]) >= 5

print(f"  Email present: {'PASS' if has_email else 'FAIL'}")
print(f"  Phone present: {'PASS' if has_phone else 'FAIL'}")
print(f"  No company name in bullets: {'PASS' if no_dup_company else 'FAIL'}")
print(f"  No 'Designation:' in bullets: {'PASS' if no_dup_designation else 'FAIL'}")
print(f"  No 'Period:' in bullets: {'PASS' if no_dup_period else 'FAIL'}")
print(f"  Core Competencies populated: {'PASS' if has_competencies else 'FAIL'}")
print(f"  Full 5-point summary: {'PASS' if has_5pt_summary else 'FAIL'}")
