import resume_processor
import ai_rating_engine

text = resume_processor.extract_text(r'uploads\T._GIRIBABU_Resume.pdf')
data = resume_processor.parse_text_to_data(text)
rating = ai_rating_engine.evaluate(text, data)

with open('debug_output_full.txt', 'w', encoding='utf-8') as f:
    f.write("=== RATING ===\n")
    f.write(f"Original: {rating['original']['score']}  Upgraded: {rating['upgraded']['score']}\n\n")
    
    f.write(f"NAME: {data['Name']}\n")
    f.write(f"CONTACT: {data['Contact']}\n\n")
    
    f.write(f"SUMMARY ({len(data['Summary'])} items):\n")
    for s in data['Summary']:
        f.write(f"  {s[:100]}...\n" if len(s)>100 else f"  {s}\n")
    
    f.write(f"\nEXPERIENCE ({len(data['Experience'])} companies):\n")
    for exp in data['Experience']:
        f.write(f"  [{exp['Company']}] | {exp.get('Role','')} | {exp.get('Date','')}\n")
        f.write(f"    {len(exp['Points'])} bullet points\n")
        for p in exp['Points'][:2]:
            f.write(f"    - {p[:90]}...\n" if len(p)>90 else f"    - {p}\n")
        f.write("\n")
    
    f.write(f"COMPETENCIES ({len(data['CoreCompetencies'])}): {data['CoreCompetencies'][:5]}\n")
    f.write(f"EDUCATION: {data['Education']}\n")
    f.write(f"CERTIFICATIONS: {data['Certifications']}\n")
    f.write(f"ACHIEVEMENTS: {data['Achievements']}\n")
    f.write(f"CAREER HIGHLIGHTS: {data['CareerHighlights']}\n")
    f.write(f"SOFT SKILLS: {data['SoftSkills']}\n")
    f.write(f"\nNO BSNL: {'BSNL' not in str(data)}\n")

print("Done - check debug_output_full.txt")
