def parse_resume(resume_text):
    """Simple resume parser - extracts basic information"""
    # This is a basic implementation
    # In a real app, you'd use NLP libraries like spaCy or NLTK
    lines = resume_text.split('\n')
    parsed_data = {
        'skills': [],
        'experience': [],
        'education': []
    }
    
    for line in lines:
        line = line.strip().lower()
        if any(skill in line for skill in ['python', 'java', 'javascript', 'react', 'node', 'sql']):
            parsed_data['skills'].append(line)
        elif any(exp in line for exp in ['experience', 'worked', 'job', 'intern']):
            parsed_data['experience'].append(line)
        elif any(edu in line for edu in ['university', 'college', 'degree', 'bachelor', 'master']):
            parsed_data['education'].append(line)
    
    return parsed_data
