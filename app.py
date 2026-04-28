import os
import csv
from datetime import datetime

JOB_DIR = "input_jobs"
RESUME_DIR = "input_resumes"
KB_DIR = "input_kb"
OUTPUT_DIR = "outputs"
TRACKER_DIR = "tracker"

KEYWORDS = [
    "python", "machine learning", "data preprocessing", "github", "git",
    "api", "prompt engineering", "sql", "communication", "problem solving",
    "oop", "database", "jupyter", "pandas", "numpy", "deep learning",
    "html", "css", "flask", "streamlit", "resume", "interview"
]


def ensure_folders():
    for folder in [JOB_DIR, RESUME_DIR, KB_DIR, OUTPUT_DIR, TRACKER_DIR]:
        os.makedirs(folder, exist_ok=True)


def read_text_files(folder):
    combined_text = ""
    file_count = 0

    for filename in os.listdir(folder):
        if filename.lower().endswith(".txt"):
            path = os.path.join(folder, filename)
            with open(path, "r", encoding="utf-8") as file:
                combined_text += f"\\n\\n--- FILE: {filename} ---\\n"
                combined_text += file.read()
                file_count += 1

    return combined_text, file_count


def save_text(path, content):
    with open(path, "w", encoding="utf-8") as file:
        file.write(content)


def extract_keywords(text):
    text_lower = text.lower()
    found = []
    for keyword in KEYWORDS:
        if keyword in text_lower:
            found.append(keyword)
    return found


def compare_skills(job_skills, resume_skills):
    matched = [skill for skill in job_skills if skill in resume_skills]
    missing = [skill for skill in job_skills if skill not in resume_skills]
    score = 0 if not job_skills else round((len(matched) / len(job_skills)) * 100, 2)
    return matched, missing, score


def generate_job_analysis(job_text, job_skills):
    report = "Job Analysis Report\\n===================\\n\\n"
    report += "Skills/keywords found in job posters:\\n"
    for skill in job_skills:
        report += f"- {skill}\\n"
    return report


def generate_skill_gap_report(job_skills, resume_skills, matched, missing, score):
    report = "Skill Gap Report\\n================\\n\\n"
    report += f"Match Score: {score}%\\n\\n"
    report += "Matched Skills:\\n"
    for skill in matched:
        report += f"- {skill}\\n"
    report += "\\nMissing Skills:\\n"
    for skill in missing:
        report += f"- {skill}\\n"
    return report


def generate_resume_suggestions(job_skills, missing):
    output = "Tailored Resume Suggestions\\n===========================\\n\\n"
    output += "Suggested improvements according to job posters:\\n"
    for skill in job_skills:
        output += f"- Add or improve resume evidence related to {skill}.\\n"

    output += "\\nSuggested resume bullets:\\n"
    output += "- Developed Python-based academic projects with clear documentation.\\n"
    output += "- Used GitHub for project version control and README-based documentation.\\n"
    output += "- Applied problem-solving skills to complete course and project tasks.\\n"

    if missing:
        output += "\\nSkills to improve before applying/interview:\\n"
        for skill in missing:
            output += f"- {skill}\\n"

    return output


def generate_interview_questions(job_skills, kb_text):
    questions = "Interview Questions\\n===================\\n\\n"
    questions += "Technical questions based on job posters:\\n"
    for skill in job_skills:
        questions += f"- Explain your understanding of {skill}.\\n"
        questions += f"- How have you used {skill} in a project or course activity?\\n"

    questions += "\\nHR and behavioral questions:\\n"
    questions += "- Tell me about yourself.\\n"
    questions += "- Why are you interested in this role?\\n"
    questions += "- Describe your best academic/project work.\\n"
    questions += "- What are your strengths and weaknesses?\\n"
    questions += "- Why should we select you?\\n"

    questions += "\\nQuestions inspired by KB/slides:\\n"
    kb_lines = [line.strip("- ").strip() for line in kb_text.splitlines() if line.strip()]
    for line in kb_lines[:10]:
        questions += f"- How would you explain this point in an interview: {line}?\\n"

    return questions


def create_or_update_tracker():
    path = os.path.join(TRACKER_DIR, "applications.csv")
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "application_id", "company", "role", "source", "status",
                "applied_date", "interview_date", "follow_up_date", "next_action", "notes"
            ])
            writer.writerow([
                "APP-001", "Sample Company", "AI Intern", "Job Poster",
                "Not Applied", "", "", "", "Tailor resume and apply", "Sample row"
            ])
    return path

from datetime import datetime

def generate_reminders():
    tracker_path = os.path.join(TRACKER_DIR, "applications.csv")
    reminders = "Application Reminders\n=====================\n\n"

    if not os.path.exists(tracker_path):
        return "No tracker file found."

    today = datetime.now().date()

    with open(tracker_path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            app_id = row.get("application_id", "")
            company = row.get("company", "")
            role = row.get("role", "")
            status = row.get("status", "")
            interview_date = row.get("interview_date", "")
            follow_up_date = row.get("follow_up_date", "")

            # Interview reminder
            if interview_date:
                try:
                    interview_dt = datetime.strptime(interview_date, "%Y-%m-%d").date()
                    diff = (interview_dt - today).days

                    if diff == 0:
                        reminders += f"🔥 {app_id}: Interview TODAY at {company} for {role}\n"
                    elif diff == 1:
                        reminders += f"⚠️ {app_id}: Interview TOMORROW at {company}\n"
                    elif diff < 0:
                        reminders += f"❗ {app_id}: Interview date PASSED for {company}\n"
                except:
                    pass

            # Follow-up reminder
            if follow_up_date:
                try:
                    follow_dt = datetime.strptime(follow_up_date, "%Y-%m-%d").date()
                    if follow_dt <= today:
                        reminders += f"📩 {app_id}: Follow up with {company} now\n"
                except:
                    pass

            if status.lower() == "not applied":
                reminders += f"📝 {app_id}: Apply to {company} for {role}\n"

    return reminders


def run_agent():
    ensure_folders()

    job_text, job_count = read_text_files(JOB_DIR)
    resume_text, resume_count = read_text_files(RESUME_DIR)
    kb_text, kb_count = read_text_files(KB_DIR)

    if job_count == 0 or resume_count == 0 or kb_count == 0:
        print("Please add .txt files in input_jobs, input_resumes, and input_kb folders.")
        return

    job_skills = extract_keywords(job_text)
    resume_skills = extract_keywords(resume_text)
    matched, missing, score = compare_skills(job_skills, resume_skills)

    job_report = generate_job_analysis(job_text, job_skills)
    gap_report = generate_skill_gap_report(job_skills, resume_skills, matched, missing, score)
    resume_suggestions = generate_resume_suggestions(job_skills, missing)
    interview_questions = generate_interview_questions(job_skills, kb_text)

    create_or_update_tracker()
    reminders = generate_reminders()

    final_report = "CareerPrep Job-Hunting Agent Report\\n"
    final_report += f"Generated on: {datetime.now()}\\n"
    final_report += "====================================\\n\\n"
    final_report += job_report + "\\n"
    final_report += gap_report + "\\n"
    final_report += resume_suggestions + "\\n"
    final_report += interview_questions + "\\n"
    final_report += reminders + "\\n"

    save_text(os.path.join(OUTPUT_DIR, "job_analysis_report.txt"), job_report)
    save_text(os.path.join(OUTPUT_DIR, "skill_gap_report.txt"), gap_report)
    save_text(os.path.join(OUTPUT_DIR, "tailored_resume_suggestions.txt"), resume_suggestions)
    save_text(os.path.join(OUTPUT_DIR, "interview_questions.txt"), interview_questions)
    save_text(os.path.join(OUTPUT_DIR, "final_agent_report.txt"), final_report)
    save_text(os.path.join(TRACKER_DIR, "reminders.txt"), reminders)

    print("Agent completed successfully.")
    print(f"Job files read: {job_count}")
    print(f"Resume files read: {resume_count}")
    print(f"KB files read: {kb_count}")
    print(f"Match score: {score}%")
    print("Outputs saved in outputs/ and tracker/ folders.")


if __name__ == "__main__":
    run_agent()
