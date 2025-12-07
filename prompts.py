def get_resume_prompt(resume_text: str):
    return f"""
Extract structured information from the resume text below and return ONLY valid JSON.

Return a JSON object with the following keys:

name: string
email: string
phone: string
skills: list of strings
education: list of objects containing:
    degree, institution, start_year, end_year
experience: list of objects containing:
    title, company, start_year, end_year, description
certifications: list of strings

Resume:
\"\"\"
{resume_text}
\"\"\"

Rules:
- Do NOT add fields that are not present.
- Do NOT guess extra details beyond the resume.
- For missing values, use null.
- Output must be ONLY JSON. No explanations.
"""



def get_match_prompt(parsed_resume_json: str, job_description: str):
    return f"""
You are an expert HR matcher. Compare the resume and job description and produce a JSON object with:
- score (0-100)
- matched_skills: list
- missing_skills: list
- short_summary: a 1-2 sentence explanation

Resume JSON:
\"\"\" 
{parsed_resume_json}
\"\"\"

Job Description:
\"\"\" 
{job_description}
\"\"\"

Return only valid JSON.
"""
