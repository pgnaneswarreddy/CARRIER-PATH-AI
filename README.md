# CareerPath AI

**From Job Search to Job Readiness**

CareerPath AI is an IT-focused career-readiness website prototype with two journeys: **Freshers** and **Career Gap Candidates**. Both guide users through recruiter expectations, resume and job-description review, job-application preparation, and interview practice.

## Features
- Separate Freshers and Career Gap journeys
- Recruiter expectation guidance
- Resume and job-description text comparison using TF-IDF and cosine similarity
- Skill coverage and skill-gap review
- IT role explorer and career-path suggestions
- Role-specific interview practice
- SQLite application tracker

## Technology
Python, Streamlit, SQL/SQLite, pandas, scikit-learn, TF-IDF, cosine similarity and descriptive statistics.

## Run locally
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Deploy
This repository is structured for Streamlit Community Cloud. Select this repository, branch `main`, and `app.py` as the main file.

## Honest limitations
The role catalogue is illustrative sample data, not live vacancies or verified Indian job-market statistics. Resume similarity is a text-comparison aid, not an ATS score or hiring prediction. The prototype does not submit applications or guarantee shortlisting, interviews or employment. Use truthful resume details and avoid entering sensitive personal data into a demo.
