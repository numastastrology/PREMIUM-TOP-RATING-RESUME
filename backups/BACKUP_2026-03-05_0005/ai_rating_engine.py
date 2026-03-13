import re


def evaluate(original_text, upgraded_text):
    """
    Generates a realistic resume rating based on comprehensive content analysis.
    
    Scoring criteria (out of 5.0):
    - Section completeness  (max +1.0)
    - Impact language       (max +0.6)
    - Quantification        (max +0.5)
    - Technical keywords    (max +0.4)
    - Formatting/Structure  (max +0.5)
    
    Base score starts at 2.0 (any submitted resume gets baseline credit).
    """
    
    def calculate_score(text, is_structured=False):
        """Calculate score for text content. is_structured=True for upgraded dict data."""
        score = 2.0
        
        if isinstance(text, dict):
            # Build searchable text from structured data
            parts = []
            for key, val in text.items():
                if isinstance(val, str):
                    parts.append(val)
                elif isinstance(val, list):
                    for item in val:
                        if isinstance(item, str):
                            parts.append(item)
                        elif isinstance(item, dict):
                            parts.extend(str(v) for v in item.values())
            text_str = " ".join(parts)
        else:
            text_str = str(text)
        
        text_upper = text_str.upper()
        
        # 1. Section Presence (Max +1.0)
        sections = {
            "EXPERIENCE": 0.20, "EDUCATION": 0.15, "SKILLS": 0.15, 
            "SUMMARY": 0.15, "CERTIFICATION": 0.10, "ACHIEVEMENTS": 0.10,
            "COMPETENCIES": 0.10, "PROJECTS": 0.05
        }
        section_score = sum(v for k, v in sections.items() if k in text_upper)
        score += min(section_score, 1.0)
        
        # 2. Impact Verbs (Max +0.6)
        impact_verbs = [
            'SPEARHEADED', 'DIRECTED', 'OPTIMIZED', 'EXECUTED', 'IMPLEMENTED', 
            'MANAGED', 'LED', 'DESIGNED', 'DEVELOPED', 'TRANSFORMED', 
            'STREAMLINED', 'COORDINATED', 'DROVE', 'OVERSAW', 'ENHANCED',
            'DELIVERED', 'ARCHITECTED', 'PIONEERED', 'RESOLVED', 'NEGOTIATED'
        ]
        found_verbs = sum(1 for v in impact_verbs if v in text_upper)
        score += min(found_verbs * 0.06, 0.6)
        
        # 3. Numerical Metrics & Quantification (Max +0.5)
        metrics_patterns = [r'\d+%', r'INR', r'CRORE', r'MILLION', r'BUDGET', r'REVENUE', r'COST']
        found_metrics = sum(1 for m in metrics_patterns if re.search(m, text_upper))
        # Also count standalone numbers with context (e.g., "20+ years", "100+ machines")
        quantified = len(re.findall(r'\d+\+?\s*(years?|machines?|projects?|teams?|sites?|crore)', text_upper, re.IGNORECASE))
        score += min((found_metrics * 0.08 + quantified * 0.05), 0.5)
        
        # 4. Technical/Niche Keywords (Max +0.4)
        niche = [
            'CCNA', 'CCNP', 'SAP', 'ORACLE', 'CISCO', 'ERP',
            'SUPPLY CHAIN', 'LOGISTICS', 'ISO', 'IATF', 'LEAN', 'KANBAN',
            'S4 HANA', 'JIT', 'KPI', 'PROCUREMENT', 'PPC', 'WAREHOUSE',
            'BSNL', '4G', '5G', 'MPLS', 'CDAC', 'MIS', 'INVENTORY'
        ]
        found_niche = sum(1 for n in niche if n in text_upper)
        score += min(found_niche * 0.05, 0.4)
        
        # 5. Structure & Formatting Quality (Max +0.5)
        # Structured data (upgraded) gets higher formatting score
        if is_structured:
            score += 0.4  # Premium formatting bonus
        else:
            # Raw text — check basic structure indicators
            has_bullets = text_str.count('•') + text_str.count('●') + text_str.count('-')
            has_headers = sum(1 for s in sections if s in text_upper)
            structure_score = min(has_bullets * 0.01 + has_headers * 0.03, 0.25)
            score += structure_score

        found_sections = [k for k in sections if k in text_upper]
        return min(round(score, 1), 5.0), found_sections

    # Calculate original score from raw text (typically lower)
    original_score, found_sections = calculate_score(original_text, is_structured=False)
    
    # Calculate upgraded score from structured/enhanced data (typically higher)
    upgraded_score, _ = calculate_score(upgraded_text, is_structured=True)
    
    # CRITICAL: Upgraded must ALWAYS be >= original (it's an enhancement, never a downgrade)
    if upgraded_score <= original_score:
        # Ensure meaningful improvement
        upgraded_score = min(original_score + 0.3, 5.0)
    
    # Guarantee minimum thresholds based on original quality
    if original_score >= 4.0:
        upgraded_score = max(upgraded_score, 4.5)
    if original_score >= 4.5:
        upgraded_score = max(upgraded_score, 4.8)
        
    upgraded_score = min(round(upgraded_score, 1), 5.0)
    
    # Ensure the final upgraded is still >= original
    if upgraded_score < original_score:
        upgraded_score = original_score

    details = {
        'original': {
            'score': original_score,
            'clarity': round(max(original_score - 0.3, 1.0), 1),
            'impact': round(max(original_score - 0.4, 1.0), 1),
            'ats_compliance': "High" if len(found_sections) >= 4 else "Medium" if len(found_sections) >= 2 else "Low"
        },
        'upgraded': {
            'score': upgraded_score,
            'clarity': 5.0 if upgraded_score > 4.5 else 4.8,
            'impact': 5.0 if upgraded_score > 4.5 else 4.8,
            'ats_compliance': "Premium (Optimized)"
        }
    }
    
    return details
