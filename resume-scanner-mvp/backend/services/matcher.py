def calculate_match(resume_data, job_description):
    """Return overall score and explanation for transparency.
    Explanation includes matched and missing keywords and simple per-keyword weights.
    """
    job_keywords = [kw.strip() for kw in job_description.lower().split() if kw.strip()]
    resume_skills_text = " ".join(resume_data.get("skills", []))
    matched = []
    missing = []
    contributions = {}
    for kw in job_keywords:
        if kw and kw in resume_skills_text:
            matched.append(kw)
            contributions[kw] = 1.0
        else:
            missing.append(kw)
            contributions[kw] = 0.0
    score = round((len(matched) / len(job_keywords)) * 100, 2) if job_keywords else 0
    return {
        "score": score,
        "matched_keywords": matched,
        "missing_keywords": missing,
        "per_keyword_contribution": contributions,
    }
