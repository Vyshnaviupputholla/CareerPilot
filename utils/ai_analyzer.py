
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Find and load the project's .env file
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def analyze_resume(resume_text):

    # Get the API key
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("Groq API key not found. Check your .env file.")

    # Connect to Groq
    client = Groq(api_key=api_key)

    # Send resume text to the AI model
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert AI career advisor. "
                    "Analyze resumes accurately and give practical advice."
                )
            },
            {
                "role": "user",
                "content": f"""
                Analyze the following resume:

                {resume_text[:12000]}

                Provide the analysis in these sections:

                1. Professional Summary
                2. Technical Skills Identified
                3. Strengths
                4. Missing or Recommended Skills
                5. Suitable Job Roles
                6. Personalized Career Improvement Plan

                Use clear headings and bullet points.
                Do not invent qualifications or experience.
                """
            }
        ],
        temperature=0.3,
        max_completion_tokens=1500
    )

    # Return the AI-generated analysis
    return response.choices[0].message.content
