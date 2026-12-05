
def analyze_skill_gap(resume_text, job_skills):

    # Convert resume text into lowercase
    resume_text = resume_text.lower()

    # Convert required job skills into a list
    required_skills = job_skills.lower().split()

    # Remove duplicate skills
    required_skills = list(set(required_skills))

    # Identify skills already present in resume
    matched_skills = []

    # Identify skills missing from resume
    missing_skills = []

    for skill in required_skills:

        if skill in resume_text:
            matched_skills.append(skill)

        else:
            missing_skills.append(skill)

    return matched_skills, missing_skills
