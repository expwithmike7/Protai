import os
from django.shortcuts import render
from django.http import HttpResponse
from .models import Userprofile
from PyPDF2 import PdfReader
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def home(request):

    if request.method == "POST":

        username = request.POST.get("username")

        role = request.POST.get("role")

        resume = request.FILES.get("resume")

        user = Userprofile.objects.create(
            username=username,
            email="default@gmail.com",
            resume=resume
        )

        pdf = PdfReader(user.resume.path)

        extracted_text = ""

        for page in pdf.pages:
            extracted_text += page.extract_text()

        resume_text_lower = extracted_text.lower()

        role_skills = {

            "backend": [
                "python",
                "django",
                "sql",
                "api",
                "git",
                "backend"
            ],

            "data_science": [
                "python",
                "machine learning",
                "pandas",
                "numpy",
                "nlp",
                "statistics"
            ],

            "frontend": [
                "html",
                "css",
                "javascript",
                "react",
                "angular",
                "vue"
            ],

            "devops": [
                "docker",
                "kubernetes",
                "aws",
                "azure",
                "ci/cd",
                "linux"
            ]
        }

        required_skills = role_skills.get(role, [])

        found_skills = []

        for skill in required_skills:

            if skill in resume_text_lower:
                found_skills.append(skill)

        score = int(
            (len(found_skills) / len(required_skills)) * 100
        )
        prompt = f"""
        You are an ATS resume analyzer.

        Analyze this resume for the role of {role}.

        Resume Text:
        {extracted_text}

        Current ATS Score:
        {score}/100

        Provide:

        1. Strengths of the resume
        2. Missing skills
        3. Weak areas
        4. Suggestions for improvement
        5. Overall impression

        Keep response concise and professional.
        """ 
        try:
            chat_completion = client.chat.completions.create(
                messages=[
                    {"role": "user", "content": prompt}
                ],
                model="llama-3.3-70b-versatile"
            )
            ai_feedback = chat_completion.choices[0].message.content
        except Exception as e:
            print("Gemini Error:", str(e))
            ai_feedback = F"gemini error: {str(e)}"

        return render(request, 'users/result.html', {
            "username": username,
            "role": role,
            "score": score,
            "found_skills": found_skills,
            "ai_feedback": ai_feedback
        })

    return render(request, 'users/home.html')