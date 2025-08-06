#!/usr/bin/env python3
"""
CV Evaluation System - Demo Mode (No API Required)
==================================================

A demo version that simulates CV evaluation without requiring OpenAI API access.
Useful for testing the interface and understanding the workflow.

Author: AI Assistant
Date: August 5, 2025
"""

import streamlit as st
import pandas as pd
import os
import tempfile
import zipfile
from io import BytesIO
import fitz  # PyMuPDF
import json
import random
import time
from typing import Dict, List, Optional

# Sample evaluation responses for demo
DEMO_RESPONSES = [
    {
        "candidate_name": "John Smith",
        "skills": "Python, Django, Flask, PostgreSQL, Git, Docker, AWS, REST APIs, HTML, CSS, JavaScript",
        "experience": "5+ years as Software Developer with expertise in web frameworks and database management",
        "education": "Bachelor of Science in Computer Science, University of California, Berkeley (2014-2018)",
        "projects": "E-commerce Platform, Task Management API, Data Analytics Dashboard",
        "certifications": "AWS Certified Developer Associate (2022), Python Professional Certification (2020)",
        "score": 92,
        "strengths": "Strong Python expertise, Extensive web framework experience, Cloud platform knowledge, Full-stack capabilities",
        "weaknesses": "Could benefit from more recent certifications, Limited mention of agile methodologies",
        "comment": "Excellent candidate with strong technical skills that align very well with the job requirements. Extensive experience in Python and web development makes this candidate ideal for the position."
    },
    {
        "candidate_name": "Sarah Johnson",
        "skills": "Python, JavaScript, TypeScript, React, Vue.js, Node.js, Express, Django, MySQL, PostgreSQL, Azure, Docker",
        "experience": "3 years as Full-Stack Developer with modern web technologies and cloud platforms",
        "education": "Associate Degree in Web Development, Community College of Technology (2018-2020), Full-Stack Bootcamp Graduate (2020)",
        "projects": "Recipe Sharing Platform, Inventory Management System, Weather Dashboard",
        "certifications": "Microsoft Azure Fundamentals (AZ-900), Responsive Web Design Certification",
        "score": 78,
        "strengths": "Modern technology stack, Full-stack capabilities, Cloud platform experience, Strong project portfolio",
        "weaknesses": "Shorter work experience, Non-traditional education path, Limited enterprise experience",
        "comment": "Solid candidate with good technical skills and modern technology exposure. The shorter experience is offset by strong project work and continuous learning mindset."
    },
    {
        "candidate_name": "Michael Chen",
        "skills": "Java, Spring Boot, Python, SQL, Oracle, Git, Jenkins, Linux, REST APIs",
        "experience": "7 years in enterprise software development with focus on backend systems and database optimization",
        "education": "Master of Science in Computer Science, Stanford University (2015-2017)",
        "projects": "Enterprise Resource Planning System, Payment Processing Gateway, Data Migration Tools",
        "certifications": "Oracle Certified Professional, Java SE 11 Developer",
        "score": 65,
        "strengths": "Strong enterprise experience, Advanced education, Database expertise, System architecture knowledge",
        "weaknesses": "Limited web framework experience, No cloud platform exposure, Traditional technology stack",
        "comment": "Experienced developer with strong enterprise background. Would need some training on modern web frameworks and cloud technologies to fully match the job requirements."
    }
]


class DemoCVEvaluator:
    """Demo CV Evaluator class that simulates API responses."""
    
    def __init__(self):
        """Initialize the demo evaluator."""
        self.demo_mode = True
    
    def extract_text_from_pdf(self, pdf_bytes: bytes) -> Optional[str]:
        """Extract text content from PDF bytes."""
        try:
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            text = ""
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text += page.get_text()
            doc.close()
            return text.strip()
        except Exception as e:
            return None
    
    def evaluate_cv_with_openai(self, cv_text: str, job_description: str) -> Dict:
        """Simulate CV evaluation with realistic responses based on actual CV content."""
        import hashlib
        
        # Simulate processing time
        time.sleep(random.uniform(1, 3))
        
        # Create a seed based on CV content to ensure consistent results for same CV
        cv_hash = hashlib.md5(cv_text.encode()).hexdigest()
        random.seed(cv_hash)
        
        # Extract actual candidate name
        candidate_name = self._extract_candidate_name(cv_text)
        
        # Analyze CV content
        skills_found = self._extract_skills_from_cv(cv_text)
        experience = self._generate_experience_from_cv(cv_text)
        education = self._generate_education_from_cv(cv_text)
        score = self._calculate_demo_score(cv_text, skills_found, job_description)
        
        # Generate realistic response based on CV content
        response = {
            "candidate_name": candidate_name,
            "skills": ", ".join(skills_found[:8]),
            "experience": experience,
            "education": education,
            "projects": self._generate_projects_from_cv(cv_text),
            "certifications": self._generate_certifications_from_cv(cv_text),
            "score": score,
            "strengths": self._generate_strengths_from_cv(skills_found, cv_text),
            "weaknesses": self._generate_weaknesses_from_cv(cv_text),
            "comment": self._generate_comment_from_cv(score, skills_found, candidate_name)
        }
        
        # Reset random seed
        random.seed()
        
        return response
    
    def _extract_candidate_name(self, cv_text: str) -> str:
        """Extract candidate name from CV text."""
        lines = cv_text.split('\n')
        for line in lines[:8]:
            line = line.strip()
            if line and len(line) > 3 and len(line) < 50:
                words = line.split()
                # Skip lines with email, contact info, or common CV headers
                if not any(keyword in line.lower() for keyword in [
                    'email', 'phone', 'contact', 'summary', 'objective', 
                    'address', 'linkedin', 'github', 'cv', 'resume', '@', 
                    'developer', 'engineer', 'analyst', 'manager'
                ]):
                    # Check if it looks like a name (1-3 words, proper case)
                    if 1 <= len(words) <= 3 and all(word[0].isupper() for word in words if word.isalpha()):
                        return line
        return "Demo Candidate"
    
    def _extract_skills_from_cv(self, cv_text: str) -> list:
        """Extract relevant skills from CV text."""
        cv_lower = cv_text.lower()
        skills_found = set()
        
        # Technical skills mapping
        skill_keywords = {
            'python': 'Python',
            'javascript': 'JavaScript',
            'java ': 'Java',
            'react': 'React',
            'angular': 'Angular',
            'vue': 'Vue.js',
            'django': 'Django',
            'flask': 'Flask',
            'node': 'Node.js',
            'express': 'Express.js',
            'sql': 'SQL',
            'postgresql': 'PostgreSQL',
            'mysql': 'MySQL',
            'mongodb': 'MongoDB',
            'git': 'Git',
            'docker': 'Docker',
            'kubernetes': 'Kubernetes',
            'aws': 'AWS',
            'azure': 'Azure',
            'html': 'HTML',
            'css': 'CSS',
            'typescript': 'TypeScript'
        }
        
        for keyword, skill in skill_keywords.items():
            if keyword in cv_lower:
                skills_found.add(skill)
        
        # Add soft skills based on content
        if 'team' in cv_lower or 'collaborate' in cv_lower:
            skills_found.add('Team Collaboration')
        if 'agile' in cv_lower or 'scrum' in cv_lower:
            skills_found.add('Agile Development')
        if 'rest' in cv_lower or 'api' in cv_lower:
            skills_found.add('REST API Development')
        if 'test' in cv_lower:
            skills_found.add('Software Testing')
        
        # Ensure minimum skills
        if not skills_found:
            skills_found = {'Software Development', 'Problem Solving', 'Programming'}
        
        return list(skills_found)
    
    def _calculate_demo_score(self, cv_text: str, skills: list, job_description: str) -> int:
        """Calculate realistic score based on CV content."""
        base_score = 55
        cv_lower = cv_text.lower()
        jd_lower = job_description.lower()
        
        # Skill matching bonus
        skill_matches = sum(1 for skill in skills if skill.lower() in jd_lower)
        base_score += min(skill_matches * 4, 20)
        
        # Experience level bonus
        if 'senior' in cv_lower:
            base_score += 12
        elif 'lead' in cv_lower or 'manager' in cv_lower:
            base_score += 15
        elif 'architect' in cv_lower:
            base_score += 18
        elif 'junior' in cv_lower:
            base_score += 5
        
        # Education bonus
        if 'master' in cv_lower or 'phd' in cv_lower:
            base_score += 8
        elif 'bachelor' in cv_lower:
            base_score += 5
        
        # Add some controlled randomness
        variation = random.randint(-8, 12)
        final_score = max(35, min(92, base_score + variation))
        
        return final_score
    
    def _generate_experience_from_cv(self, cv_text: str) -> str:
        """Generate experience description based on CV content."""
        cv_lower = cv_text.lower()
        
        # Determine experience level and years
        if 'senior' in cv_lower:
            years = random.randint(5, 8)
            level = "Senior"
        elif 'lead' in cv_lower or 'manager' in cv_lower:
            years = random.randint(6, 10)
            level = "Lead"
        elif 'junior' in cv_lower:
            years = random.randint(1, 3)
            level = "Junior"
        else:
            years = random.randint(2, 6)
            level = ""
        
        # Determine focus areas
        focus_areas = []
        if 'web' in cv_lower or 'frontend' in cv_lower:
            focus_areas.append('web development')
        if 'backend' in cv_lower or 'server' in cv_lower:
            focus_areas.append('backend systems')
        if 'full-stack' in cv_lower or 'fullstack' in cv_lower:
            focus_areas.append('full-stack development')
        if 'database' in cv_lower or 'sql' in cv_lower:
            focus_areas.append('database management')
        if 'api' in cv_lower:
            focus_areas.append('API development')
        
        if not focus_areas:
            focus_areas = ['software development']
        
        focus_text = focus_areas[0] if len(focus_areas) == 1 else f"{focus_areas[0]} and {focus_areas[1]}"
        
        templates = [
            f"{years} years of experience in {focus_text}",
            f"{years}+ years as a {level} developer specializing in {focus_text}".replace("  ", " "),
            f"{years} years building applications with focus on {focus_text}",
            f"Over {years} years of professional experience in {focus_text}"
        ]
        
        return random.choice(templates).strip()
    
    def _generate_education_from_cv(self, cv_text: str) -> str:
        """Generate education based on CV content."""
        cv_lower = cv_text.lower()
        
        if 'master' in cv_lower or 'msc' in cv_lower:
            degree_options = [
                "Master of Science in Computer Science",
                "Master of Software Engineering",
                "Master of Science in Information Technology"
            ]
        elif 'bachelor' in cv_lower or 'bsc' in cv_lower:
            degree_options = [
                "Bachelor of Science in Computer Science",
                "Bachelor of Engineering in Software Engineering",
                "Bachelor of Science in Information Technology",
                "Bachelor of Computer Engineering"
            ]
        elif 'bootcamp' in cv_lower:
            return "Full-Stack Web Development Bootcamp Certificate"
        else:
            degree_options = [
                "Bachelor of Science in Computer Science",
                "Bachelor of Engineering in Computer Engineering"
            ]
        
        universities = [
            "University of Technology",
            "State University",
            "Metropolitan University",
            "Institute of Technology",
            "City College"
        ]
        
        year_ranges = [
            "(2015-2019)",
            "(2016-2020)",
            "(2017-2021)",
            "(2018-2022)"
        ]
        
        degree = random.choice(degree_options)
        university = random.choice(universities)
        years = random.choice(year_ranges)
        
        return f"{degree}, {university} {years}"
    
    def _generate_projects_from_cv(self, cv_text: str) -> str:
        """Generate projects based on CV content."""
        cv_lower = cv_text.lower()
        
        project_types = []
        if 'web' in cv_lower or 'website' in cv_lower:
            project_types.extend(['E-commerce platform', 'Portfolio website', 'Web application'])
        if 'api' in cv_lower:
            project_types.extend(['REST API development', 'Microservices architecture'])
        if 'mobile' in cv_lower:
            project_types.extend(['Mobile app development', 'Cross-platform application'])
        if 'database' in cv_lower or 'sql' in cv_lower:
            project_types.extend(['Database optimization project', 'Data migration system'])
        if 'analytics' in cv_lower or 'dashboard' in cv_lower:
            project_types.extend(['Analytics dashboard', 'Business intelligence tool'])
        
        if not project_types:
            project_types = ['Web application development', 'Software tool creation', 'System integration project']
        
        # Select 2-3 projects
        selected_projects = random.sample(project_types, min(3, len(project_types)))
        return ', '.join(selected_projects)
    
    def _generate_certifications_from_cv(self, cv_text: str) -> str:
        """Generate certifications based on CV content."""
        cv_lower = cv_text.lower()
        
        cert_options = []
        if 'aws' in cv_lower:
            cert_options.extend(['AWS Certified Developer', 'AWS Solutions Architect'])
        if 'azure' in cv_lower:
            cert_options.extend(['Microsoft Azure Fundamentals', 'Azure Developer Associate'])
        if 'google' in cv_lower or 'gcp' in cv_lower:
            cert_options.extend(['Google Cloud Professional', 'Google Cloud Associate'])
        if 'python' in cv_lower:
            cert_options.extend(['Python Institute Certification', 'Python Professional Certificate'])
        if 'scrum' in cv_lower or 'agile' in cv_lower:
            cert_options.extend(['Scrum Master Certification', 'Agile Certified Practitioner'])
        
        if not cert_options:
            cert_options = ['Professional Development Certificate', 'Industry Certification']
        
        # Select 1-2 certifications
        selected_certs = random.sample(cert_options, min(2, len(cert_options)))
        return ', '.join(selected_certs)
    
    def _generate_strengths_from_cv(self, skills: list, cv_text: str) -> str:
        """Generate strengths based on skills and CV content."""
        cv_lower = cv_text.lower()
        
        strengths = []
        
        # Technical strengths
        if 'python' in [s.lower() for s in skills]:
            strengths.append('Strong Python programming skills')
        if 'javascript' in [s.lower() for s in skills]:
            strengths.append('Proficient in modern JavaScript frameworks')
        if any('sql' in s.lower() for s in skills):
            strengths.append('Solid database design and optimization experience')
        if any('api' in s.lower() for s in skills):
            strengths.append('Experienced in API development and integration')
        
        # Soft skills strengths
        if 'team' in cv_lower or 'collaborate' in cv_lower:
            strengths.append('Excellent collaboration and teamwork abilities')
        if 'lead' in cv_lower or 'mentor' in cv_lower:
            strengths.append('Leadership and mentoring experience')
        if 'project' in cv_lower:
            strengths.append('Strong project management capabilities')
        
        # Ensure we have strengths
        if not strengths:
            strengths = ['Technical problem-solving skills', 'Adaptability to new technologies', 'Strong work ethic']
        
        return ', '.join(strengths[:4])  # Limit to 4 strengths
    
    def _generate_weaknesses_from_cv(self, cv_text: str) -> str:
        """Generate constructive weaknesses/areas for improvement."""
        cv_lower = cv_text.lower()
        
        weaknesses = []
        
        # Check for missing skills in job requirements
        if 'docker' not in cv_lower and 'container' not in cv_lower:
            weaknesses.append('Limited containerization experience')
        if 'cloud' not in cv_lower and 'aws' not in cv_lower and 'azure' not in cv_lower:
            weaknesses.append('Could benefit from more cloud platform experience')
        if 'test' not in cv_lower:
            weaknesses.append('Testing methodologies could be strengthened')
        if 'agile' not in cv_lower and 'scrum' not in cv_lower:
            weaknesses.append('Agile methodology experience not clearly demonstrated')
        
        # Generic improvement areas
        fallback_weaknesses = [
            'Could expand knowledge in emerging technologies',
            'More experience with large-scale systems would be beneficial',
            'Additional certifications would strengthen profile'
        ]
        
        if not weaknesses:
            weaknesses = random.sample(fallback_weaknesses, 2)
        
        return ', '.join(weaknesses[:3])  # Limit to 3 weaknesses
    
    def _generate_comment_from_cv(self, score: int, skills: list, candidate_name: str) -> str:
        """Generate an overall comment based on the evaluation."""
        name = candidate_name if candidate_name != "Demo Candidate" else "This candidate"
        
        if score >= 80:
            templates = [
                f"{name} demonstrates excellent technical skills and strong alignment with the job requirements. The combination of relevant experience and technical expertise makes them a strong candidate.",
                f"{name} shows outstanding qualifications with comprehensive skills in the required technologies. Their experience profile suggests they would be highly effective in this role.",
                f"Impressive profile with {name} showing advanced technical capabilities and relevant project experience. They appear well-suited for the position requirements."
            ]
        elif score >= 65:
            templates = [
                f"{name} has solid technical foundations and relevant experience. With some additional development in specific areas, they could be a good fit for the role.",
                f"{name} demonstrates good technical skills and shows potential. Their background aligns reasonably well with the job requirements.",
                f"Good candidate profile with {name} showing competent technical skills. Some gaps exist but overall shows promise for the position."
            ]
        else:
            templates = [
                f"{name} has basic technical skills but may need significant development to meet all job requirements. Consider for roles requiring less experience.",
                f"{name} shows some relevant experience but gaps in key technical areas may require additional training and support.",
                f"While {name} has foundational skills, substantial skill development would be needed to fully meet the position requirements."
            ]
        
        return random.choice(templates)
    

def main():
    """Main Streamlit application for demo mode."""
    st.set_page_config(
        page_title="CV Evaluation System - Demo Mode",
        page_icon="🎭",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .demo-banner {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 2rem;
        text-align: center;
    }
    .section-header {
        font-size: 1.5rem;
        color: #333;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 0.5rem;
    }
    .score-box {
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .score-high { background-color: #d4edda; color: #155724; }
    .score-medium { background-color: #fff3cd; color: #856404; }
    .score-low { background-color: #f8d7da; color: #721c24; }
    </style>
    """, unsafe_allow_html=True)
    
    # Header with demo banner
    st.markdown('<h1 class="main-header">🎭 CV Evaluation System - Demo Mode</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="demo-banner">
        <h3>🎭 Demo Mode Active</h3>
        <p>This is a demonstration version that simulates AI evaluation without requiring OpenAI API access.<br>
        Results are generated using sample data for testing and demonstration purposes.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for configuration
    st.sidebar.header("🎭 Demo Configuration")
    st.sidebar.success("✅ Demo mode initialized")
    st.sidebar.info("💡 No API key required for demo")
    
    # Initialize demo evaluator
    evaluator = DemoCVEvaluator()
    
    # Job Description Input
    st.markdown('<div class="section-header">📋 Job Description</div>', unsafe_allow_html=True)
    
    # Use sample job description by default in demo mode
    sample_jd = """
Software Developer Position

We are seeking a skilled Software Developer to join our dynamic team. The ideal candidate should have:

Required Skills:
- 3+ years of experience in Python programming
- Strong knowledge of web frameworks (Django/Flask)
- Experience with database management (SQL, PostgreSQL)
- Proficiency in version control systems (Git)
- Understanding of RESTful APIs and web services
- Knowledge of frontend technologies (HTML, CSS, JavaScript)

Preferred Qualifications:
- Bachelor's degree in Computer Science or related field
- Experience with cloud platforms (AWS, Azure, GCP)
- Knowledge of containerization (Docker, Kubernetes)
- Familiarity with agile development methodologies
- Strong problem-solving and analytical skills
- Excellent communication and teamwork abilities
    """
    
    job_description = st.text_area(
        "Job Description (Pre-filled for demo):",
        value=sample_jd,
        height=300,
        help="This is a sample job description. You can modify it to test different scenarios."
    )
    
    # File Upload Section
    st.markdown('<div class="section-header">📤 Upload CV Files</div>', unsafe_allow_html=True)
    
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type="pdf",
        accept_multiple_files=True,
        help="Upload one or more PDF files containing CVs to evaluate. Demo responses will be generated."
    )
    
    if not uploaded_files:
        st.info("👆 Please upload at least one PDF file to start the demo evaluation.")
        
        # Show sample files available
        st.markdown("### 📁 Sample Files Available")
        st.markdown("You can test with the sample CV files in the `cv_files/` directory:")
        
        if os.path.exists("cv_files"):
            sample_files = [f for f in os.listdir("cv_files") if f.endswith('.txt')]
            for file in sample_files:
                st.markdown(f"- {file}")
        
        st.stop()
    
    st.success(f"✅ {len(uploaded_files)} CV file(s) uploaded successfully!")
    
    # Evaluation Section
    st.markdown('<div class="section-header">🎭 Demo Evaluation</div>', unsafe_allow_html=True)
    
    if st.button("🚀 Start Demo Evaluation", type="primary", use_container_width=True):
        
        results = []
        
        # Create progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Process each CV
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"Processing: {uploaded_file.name} (Demo mode)")
            
            # Extract text from PDF
            pdf_bytes = uploaded_file.getvalue()
            cv_text = evaluator.extract_text_from_pdf(pdf_bytes)
            
            if cv_text is None:
                result = {
                    "File Name": uploaded_file.name,
                    "Candidate Name": "PDF extraction failed",
                    "Skills": "PDF extraction failed",
                    "Experience": "PDF extraction failed",
                    "Education": "PDF extraction failed",
                    "Projects": "PDF extraction failed",
                    "Certifications": "PDF extraction failed",
                    "Score": 0,
                    "Strengths": "PDF extraction failed",
                    "Weaknesses": "PDF extraction failed",
                    "Comment": "Failed to extract text from PDF file"
                }
            else:
                # Simulate evaluation
                evaluation = evaluator.evaluate_cv_with_openai(cv_text, job_description)
                
                result = {
                    "File Name": uploaded_file.name,
                    "Candidate Name": evaluation.get("candidate_name", "N/A"),
                    "Skills": evaluation.get("skills", "N/A"),
                    "Experience": evaluation.get("experience", "N/A"),
                    "Education": evaluation.get("education", "N/A"),
                    "Projects": evaluation.get("projects", "N/A"),
                    "Certifications": evaluation.get("certifications", "N/A"),
                    "Score": evaluation.get("score", 0),
                    "Strengths": evaluation.get("strengths", "N/A"),
                    "Weaknesses": evaluation.get("weaknesses", "N/A"),
                    "Comment": evaluation.get("comment", "No comment provided")
                }
            
            results.append(result)
            
            # Update progress
            progress_bar.progress((i + 1) / len(uploaded_files))
        
        status_text.text("✅ Demo evaluation completed!")
        
        # Create DataFrame
        df = pd.DataFrame(results)
        
        # Results Section
        st.markdown('<div class="section-header">📊 Demo Evaluation Results</div>', unsafe_allow_html=True)
        
        # Summary Statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total CVs", len(df))
        
        with col2:
            avg_score = df['Score'].mean()
            st.metric("Average Score", f"{avg_score:.1f}")
        
        with col3:
            max_score = df['Score'].max()
            st.metric("Highest Score", f"{max_score}")
        
        with col4:
            min_score = df['Score'].min()
            st.metric("Lowest Score", f"{min_score}")
        
        # Top Candidates
        st.subheader("🏆 Top 3 Candidates (Demo Results)")
        top_candidates = df.nlargest(3, 'Score')[['File Name', 'Candidate Name', 'Score']]
        
        for idx, row in top_candidates.iterrows():
            score = row['Score']
            if score >= 80:
                score_class = "score-high"
            elif score >= 60:
                score_class = "score-medium"
            else:
                score_class = "score-low"
            
            st.markdown(f"""
            <div class="score-box {score_class}">
                <strong>{row['File Name']}</strong><br>
                {row['Candidate Name']}<br>
                Score: {score}/100 (Demo)
            </div>
            """, unsafe_allow_html=True)
        
        # Detailed Results
        st.subheader("📋 Detailed Demo Results")
        
        # Interactive table
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
        
        # Export to Excel
        st.subheader("📥 Export Demo Results")
        
        # Create Excel file in memory
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Demo CV Evaluations', index=False)
        
        excel_data = output.getvalue()
        
        st.download_button(
            label="📊 Download Demo Excel Report",
            data=excel_data,
            file_name="demo_cv_evaluation_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
        
        st.info("🎭 **Note:** These are demo results generated for testing purposes. In the full version with OpenAI API, results would be based on actual AI analysis of CV content.")


if __name__ == "__main__":
    main()
