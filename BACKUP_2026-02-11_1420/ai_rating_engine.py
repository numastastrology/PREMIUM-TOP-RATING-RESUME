import random

def evaluate(original_text, upgraded_text):
    """
    Generates a simulated rating based on content analysis.
    """
    
    score = 3.0
    feedback = []
    
    # 1. Content Length Check
    word_count = len(original_text.split())
    if word_count > 200:
        score += 0.5
    if word_count > 400:
        score += 0.5
        
    # 2. Key Section Check
    sections = ["EXPERIENCE", "EDUCATION", "SKILLS", "SUMMARY", "PROJECTS"]
    found_sections = [s for s in sections if s in original_text.upper()]
    score += (len(found_sections) * 0.2)
    
    # 3. Cap original score
    original_score = min(round(score, 1), 4.5)
    
    # 4. Upgraded score is always premium (4.9 or 5.0)
    upgraded_score = 5.0 if original_score < 4.5 else 4.9
    
    # Detailed breakdown
    details = {
        'original': {
            'score': original_score,
            'clarity': round(original_score - 0.3, 1),
            'impact': round(original_score - 0.4, 1),
            'ats_compliance': "Medium" if len(found_sections) > 2 else "Low"
        },
        'upgraded': {
            'score': upgraded_score,
            'clarity': 5.0,
            'impact': 5.0,
            'ats_compliance': "High (Premium)"
        }
    }
    
    return details
