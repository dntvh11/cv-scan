#!/usr/bin/env python3
"""
CV Evaluation System - Streamlit Web Application
===============================================

A user-friendly web interface for evaluating CVs again            response = self.client.chat.completions.create(
                model=self.model,  # Use the model we verified works
                messages=[
                    {"role": "system", "content": "You are an expert HR recruiter who evaluates CVs professionally and provides structured feedback."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.3
            )scriptions
using OpenAI's GPT-4 API.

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
from openai import OpenAI
import json
from dotenv import load_dotenv
import logging
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


class StreamlitCVEvaluator:
    """Streamlit-compatible CV Evaluator class."""
    
    def __init__(self):
        """Initialize the CV Evaluator with OpenAI client."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here":
            st.error("❌ Please set your OPENAI_API_KEY in the .env file")
            st.stop()
        
        self.client = OpenAI(api_key=api_key)
        
        # Test API access
        try:
            # Try a minimal test call to check quota and access
            test_response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "test"}],
                max_tokens=1
            )
            self.model = "gpt-3.5-turbo"
        except Exception as e:
            error_msg = str(e)
            if "insufficient_quota" in error_msg or "exceeded your current quota" in error_msg:
                st.error("❌ **OpenAI API Quota Exceeded**")
                st.markdown("""
                **Your OpenAI account has insufficient credits. To fix this:**
                
                1. 🔗 Visit [OpenAI Platform](https://platform.openai.com/account/billing)
                2. 💳 Add a payment method to your account
                3. 💰 Add credits or set up auto-recharge
                4. 🔄 Refresh this page after adding credits
                
                **Note:** New OpenAI accounts typically start with $0 balance and require payment setup.
                """)
            elif "model_not_found" in error_msg or "does not exist" in error_msg:
                st.error("❌ **Model Access Issue**")
                st.markdown("""
                **The requested model is not available. This could mean:**
                
                1. 🔑 Your API key doesn't have access to chat models
                2. 📝 Your account needs to be upgraded
                3. 🌍 Geographic restrictions may apply
                
                **Solutions:**
                - Check your OpenAI account dashboard
                - Verify your API key permissions
                - Contact OpenAI support if needed
                """)
            else:
                st.error(f"❌ **OpenAI API Error:** {error_msg}")
                st.markdown("""
                **Common solutions:**
                
                1. ✅ Verify your API key is correct
                2. 🌐 Check your internet connection
                3. 🔄 Try refreshing the page
                4. 📞 Contact OpenAI support if the issue persists
                """)
            st.stop()
        
        # Try different models in order of preference
        self.available_models = [
            "gpt-4",
            "gpt-4-turbo-preview", 
            "gpt-3.5-turbo",
            "gpt-3.5-turbo-16k"
        ]
        self.model = self._find_available_model()
    
    def _find_available_model(self) -> str:
        """Find the first available model from the preference list."""
        for model in self.available_models:
            try:
                # Test the model with a simple request
                test_response = self.client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": "Test"}],
                    max_tokens=1
                )
                st.sidebar.success(f"✅ Using model: {model}")
                return model
            except Exception as e:
                if "does not exist" in str(e) or "model_not_found" in str(e):
                    continue
                else:
                    # Other error, still try next model
                    continue
        
        # If no model works, show error
        st.error("❌ No compatible OpenAI model found. Please check your API key and account access.")
        st.stop()
    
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
            logger.error(f"Error extracting text from PDF: {str(e)}")
            return None
    
    def create_evaluation_prompt(self, cv_text: str, job_description: str) -> str:
        """Create a structured prompt for OpenAI API."""
        prompt = f"""
        You are an expert HR recruiter. Please analyze the following CV against the given Job Description and provide a structured evaluation.

        JOB DESCRIPTION:
        {job_description}

        CV CONTENT:
        {cv_text}

        Please extract and analyze the following information from the CV and provide your response in JSON format:

        {{
            "candidate_name": "Extract the candidate's name if available",
            "skills": "List the key technical and soft skills mentioned (comma-separated)",
            "experience": "Summarize work experience including years and relevant roles",
            "education": "List educational background (degrees, institutions, years)",
            "projects": "List relevant projects mentioned (if any)",
            "certifications": "List certifications mentioned (if any)",
            "score": 85,
            "strengths": "List 3-4 key strengths that match the job requirements",
            "weaknesses": "List 2-3 areas for improvement or missing requirements",
            "comment": "Provide a 2-3 sentence evaluation of how well this CV matches the job requirements"
        }}

        Guidelines:
        - Score should be 0-100 based on how well the CV matches the job requirements
        - Consider skills alignment, experience relevance, education requirements, and overall fit
        - If information is not available, use "Not mentioned" or "N/A"
        - Be objective and constructive in your evaluation
        """
        return prompt
    
    def evaluate_cv_with_openai(self, cv_text: str, job_description: str) -> Dict:
        """Send CV and JD to OpenAI API for evaluation."""
        try:
            prompt = self.create_evaluation_prompt(cv_text, job_description)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert HR recruiter who evaluates CVs professionally and provides structured feedback."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.3
            )
            
            response_text = response.choices[0].message.content.strip()
            
            # Try to extract JSON from the response
            try:
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                
                if start_idx != -1 and end_idx != 0:
                    json_str = response_text[start_idx:end_idx]
                    evaluation = json.loads(json_str)
                else:
                    raise ValueError("No valid JSON found in response")
                    
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Failed to parse JSON response: {e}")
                evaluation = {
                    "candidate_name": "Could not extract",
                    "skills": "Could not extract",
                    "experience": "Could not extract", 
                    "education": "Could not extract",
                    "projects": "Could not extract",
                    "certifications": "Could not extract",
                    "score": 0,
                    "strengths": "Could not extract",
                    "weaknesses": "Could not extract",
                    "comment": f"API response parsing failed: {response_text[:200]}..."
                }
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {str(e)}")
            return {
                "candidate_name": "API Error",
                "skills": "API Error",
                "experience": "API Error",
                "education": "API Error", 
                "projects": "API Error",
                "certifications": "API Error",
                "score": 0,
                "strengths": "API Error",
                "weaknesses": "API Error",
                "comment": f"API call failed: {str(e)}"
            }


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="CV Evaluation System",
        page_icon="📄",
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
    
    # Header
    st.markdown('<h1 class="main-header">📄 CV Evaluation System</h1>', unsafe_allow_html=True)
    st.markdown("**Evaluate multiple CVs against a job description using AI-powered analysis**")
    
    # Sidebar for configuration
    st.sidebar.header("⚙️ Configuration")
    
    # Initialize evaluator
    try:
        evaluator = StreamlitCVEvaluator()
        st.sidebar.success("✅ OpenAI API connected successfully")
    except Exception as e:
        st.sidebar.error(f"❌ Error initializing evaluator: {str(e)}")
        st.stop()
    
    # Job Description Input
    st.markdown('<div class="section-header">📋 Job Description</div>', unsafe_allow_html=True)
    
    # Option to use sample job description
    use_sample = st.checkbox("Use sample job description", value=False)
    
    if use_sample:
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

Responsibilities:
- Develop and maintain web applications
- Collaborate with cross-functional teams
- Write clean, maintainable, and efficient code
- Participate in code reviews and testing
- Troubleshoot and debug applications
        """
        job_description = st.text_area(
            "Job Description",
            value=sample_jd,
            height=300,
            help="Edit the sample job description or replace it with your own"
        )
    else:
        job_description = st.text_area(
            "Enter the job description here:",
            height=300,
            placeholder="Paste your job description here...",
            help="Provide a detailed job description including required skills, qualifications, and responsibilities"
        )
    
    if not job_description.strip():
        st.warning("⚠️ Please enter a job description to proceed.")
        st.stop()
    
    # File Upload Section
    st.markdown('<div class="section-header">📤 Upload CV Files</div>', unsafe_allow_html=True)
    
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type="pdf",
        accept_multiple_files=True,
        help="Upload one or more PDF files containing CVs to evaluate"
    )
    
    if not uploaded_files:
        st.info("👆 Please upload at least one PDF file to start the evaluation.")
        st.stop()
    
    st.success(f"✅ {len(uploaded_files)} CV file(s) uploaded successfully!")
    
    # Evaluation Section
    st.markdown('<div class="section-header">🤖 AI Evaluation</div>', unsafe_allow_html=True)
    
    if st.button("🚀 Start Evaluation", type="primary", use_container_width=True):
        
        results = []
        
        # Create progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Process each CV
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"Processing: {uploaded_file.name}")
            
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
                # Evaluate CV with OpenAI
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
        
        status_text.text("✅ Evaluation completed!")
        
        # Create DataFrame
        df = pd.DataFrame(results)
        
        # Results Section
        st.markdown('<div class="section-header">📊 Evaluation Results</div>', unsafe_allow_html=True)
        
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
        st.subheader("🏆 Top 3 Candidates")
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
                Score: {score}/100
            </div>
            """, unsafe_allow_html=True)
        
        # Detailed Results
        st.subheader("📋 Detailed Results")
        
        # Interactive table
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
        
        # Export to Excel
        st.subheader("📥 Export Results")
        
        # Create Excel file in memory
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='CV Evaluations', index=False)
            
            # Auto-adjust column widths
            workbook = writer.book
            worksheet = writer.sheets['CV Evaluations']
            
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        excel_data = output.getvalue()
        
        st.download_button(
            label="📊 Download Excel Report",
            data=excel_data,
            file_name="cv_evaluation_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
        
        # Individual CV Analysis
        st.markdown('<div class="section-header">🔍 Individual CV Analysis</div>', unsafe_allow_html=True)
        
        selected_cv = st.selectbox(
            "Select a CV for detailed analysis:",
            options=df['File Name'].tolist(),
            index=0
        )
        
        if selected_cv:
            cv_data = df[df['File Name'] == selected_cv].iloc[0]
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.write("**Candidate Information:**")
                st.write(f"**Name:** {cv_data['Candidate Name']}")
                st.write(f"**Score:** {cv_data['Score']}/100")
                st.write(f"**Skills:** {cv_data['Skills']}")
                st.write(f"**Experience:** {cv_data['Experience']}")
                st.write(f"**Education:** {cv_data['Education']}")
            
            with col2:
                st.write("**Evaluation Details:**")
                st.write(f"**Projects:** {cv_data['Projects']}")
                st.write(f"**Certifications:** {cv_data['Certifications']}")
                st.write(f"**Strengths:** {cv_data['Strengths']}")
                st.write(f"**Areas for Improvement:** {cv_data['Weaknesses']}")
            
            st.write("**Overall Comment:**")
            st.info(cv_data['Comment'])


if __name__ == "__main__":
    main()
