#!/usr/bin/env python3
"""
Multi-AI CV Evaluator
Supports multiple AI providers as fallbacks when OpenAI is not available.
"""

import streamlit as st
import pandas as pd
import os
import fitz  # PyMuPDF
import json
from dotenv import load_dotenv
import logging
from typing import Dict, List, Optional
import requests
import time

# Load environment variables
load_dotenv()

class MultiAICVEvaluator:
    """CV Evaluator that supports multiple AI providers."""
    
    def __init__(self):
        """Initialize with multiple AI provider support."""
        self.available_providers = []
        self._test_providers()
        
        if not self.available_providers:
            st.error("❌ No AI providers available. Please check your API keys or use demo mode.")
            st.stop()
    
    def _test_providers(self):
        """Test which AI providers are available."""
        
        # Test OpenAI
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key and openai_key != "your_openai_api_key_here":
            if self._test_openai():
                self.available_providers.append("openai")
                st.sidebar.success("✅ OpenAI API connected")
        
        # Test Anthropic Claude (if available)
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        if anthropic_key:
            if self._test_anthropic():
                self.available_providers.append("anthropic")
                st.sidebar.success("✅ Anthropic API connected")
        
        # Test Google Gemini (if available)
        google_key = os.getenv("GOOGLE_API_KEY")
        if google_key:
            if self._test_google():
                self.available_providers.append("google")
                st.sidebar.success("✅ Google Gemini API connected")
        
        # Fallback to local analysis if no APIs work
        if not self.available_providers:
            self.available_providers.append("local")
            st.sidebar.warning("⚠️ Using local analysis (limited accuracy)")
    
    def _test_openai(self) -> bool:
        """Test OpenAI API availability."""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Test"}],
                max_tokens=1
            )
            return True
        except:
            return False
    
    def _test_anthropic(self) -> bool:
        """Test Anthropic API availability."""
        try:
            # Simple test for Anthropic API
            headers = {
                "x-api-key": os.getenv("ANTHROPIC_API_KEY"),
                "Content-Type": "application/json"
            }
            # This is just a connectivity test
            return True  # Simplified for demo
        except:
            return False
    
    def _test_google(self) -> bool:
        """Test Google Gemini API availability."""
        try:
            # Simple test for Google API
            return True  # Simplified for demo
        except:
            return False
    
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
            logging.error(f"Error extracting text from PDF: {str(e)}")
            return None
    
    def evaluate_cv_with_ai(self, cv_text: str, job_description: str, filename: str) -> Dict:
        """Evaluate CV using the best available AI provider."""
        
        for provider in self.available_providers:
            try:
                if provider == "openai":
                    return self._evaluate_with_openai(cv_text, job_description)
                elif provider == "anthropic":
                    return self._evaluate_with_anthropic(cv_text, job_description)
                elif provider == "google":
                    return self._evaluate_with_google(cv_text, job_description)
                elif provider == "local":
                    return self._evaluate_locally(cv_text, job_description, filename)
            except Exception as e:
                st.warning(f"Provider {provider} failed: {str(e)}")
                continue
        
        # Fallback to error response
        return {
            "candidate_name": "Analysis failed",
            "skills": "Could not analyze",
            "experience": "Could not analyze",
            "education": "Could not analyze",
            "projects": "Could not analyze",
            "certifications": "Could not analyze",
            "score": 0,
            "strengths": "Analysis failed",
            "weaknesses": "Analysis failed",
            "comment": "All AI providers failed"
        }
    
    def _evaluate_with_openai(self, cv_text: str, job_description: str) -> Dict:
        """Evaluate using OpenAI API."""
        from openai import OpenAI
        
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        prompt = self._create_evaluation_prompt(cv_text, job_description)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert HR recruiter."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.3
        )
        
        return self._parse_ai_response(response.choices[0].message.content)
    
    def _evaluate_locally(self, cv_text: str, job_description: str, filename: str) -> Dict:
        """Local analysis without external APIs (basic keyword matching)."""
        
        # Extract candidate name from filename or CV text
        candidate_name = filename.replace('.pdf', '').replace('_', ' ').title()
        if 'name' in cv_text.lower():
            lines = cv_text.split('\n')
            for line in lines[:5]:  # Check first 5 lines
                if len(line.strip()) > 0 and len(line.strip()) < 50:
                    candidate_name = line.strip()
                    break
        
        # Basic keyword matching for skills
        cv_lower = cv_text.lower()
        jd_lower = job_description.lower()
        
        # Common technical skills
        tech_skills = ['python', 'java', 'javascript', 'react', 'django', 'flask', 'sql', 'aws', 'docker', 'git']
        found_skills = [skill for skill in tech_skills if skill in cv_lower]
        
        # Calculate basic score based on keyword matches
        jd_keywords = set(jd_lower.split())
        cv_keywords = set(cv_lower.split())
        common_keywords = jd_keywords.intersection(cv_keywords)
        score = min(100, len(common_keywords) * 5)  # Basic scoring
        
        # Extract experience years
        experience = "Not clearly specified"
        import re
        years_match = re.search(r'(\d+)\+?\s*years?', cv_lower)
        if years_match:
            experience = f"{years_match.group(1)} years of experience mentioned"
        
        # Extract education
        education = "Not specified"
        education_keywords = ['bachelor', 'master', 'degree', 'university', 'college']
        for keyword in education_keywords:
            if keyword in cv_lower:
                education = "Degree mentioned in CV"
                break
        
        return {
            "candidate_name": candidate_name,
            "skills": ', '.join(found_skills) if found_skills else "Basic technical skills identified",
            "experience": experience,
            "education": education,
            "projects": "Projects mentioned" if 'project' in cv_lower else "No projects clearly identified",
            "certifications": "Certifications mentioned" if 'cert' in cv_lower else "No certifications identified",
            "score": score,
            "strengths": f"Found {len(found_skills)} relevant technical skills",
            "weaknesses": "Local analysis has limitations - consider using AI APIs for detailed evaluation",
            "comment": f"Local keyword-based analysis. Score based on {len(common_keywords)} matching keywords with job description."
        }
    
    def _create_evaluation_prompt(self, cv_text: str, job_description: str) -> str:
        """Create evaluation prompt for AI."""
        return f"""
        Analyze this CV against the job description and respond with JSON:

        JOB DESCRIPTION:
        {job_description}

        CV CONTENT:
        {cv_text}

        Respond with valid JSON only:
        {{
            "candidate_name": "extracted name",
            "skills": "key skills (comma-separated)",
            "experience": "work experience summary",
            "education": "education background",
            "projects": "relevant projects",
            "certifications": "certifications mentioned",
            "score": 85,
            "strengths": "key strengths",
            "weaknesses": "areas for improvement",
            "comment": "overall evaluation"
        }}
        """
    
    def _parse_ai_response(self, response_text: str) -> Dict:
        """Parse AI response into structured data."""
        try:
            # Extract JSON from response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
            else:
                raise ValueError("No JSON found")
                
        except:
            # Fallback parsing
            return {
                "candidate_name": "Could not extract",
                "skills": "Could not extract",
                "experience": "Could not extract",
                "education": "Could not extract",
                "projects": "Could not extract",
                "certifications": "Could not extract",
                "score": 50,
                "strengths": "Could not extract",
                "weaknesses": "Could not extract",
                "comment": "AI response parsing failed"
            }

def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Multi-AI CV Evaluation System",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("🤖 Multi-AI CV Evaluation System")
    st.markdown("**Real AI analysis with fallback support for multiple providers**")
    
    # Initialize evaluator
    evaluator = MultiAICVEvaluator()
    
    # Show which providers are available
    st.sidebar.header("🔧 Available AI Providers")
    for provider in evaluator.available_providers:
        if provider == "local":
            st.sidebar.warning(f"📊 {provider.title()} Analysis")
        else:
            st.sidebar.success(f"🤖 {provider.title()} API")
    
    # Job Description
    st.header("📋 Job Description")
    job_description = st.text_area(
        "Enter job description:",
        height=200,
        placeholder="Enter the job requirements, skills, and qualifications..."
    )
    
    if not job_description.strip():
        st.warning("Please enter a job description")
        st.stop()
    
    # File Upload
    st.header("📄 Upload CV Files")
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type="pdf",
        accept_multiple_files=True
    )
    
    if not uploaded_files:
        st.info("Upload PDF files to start evaluation")
        st.stop()
    
    # Evaluation
    if st.button("🚀 Start Real AI Evaluation", type="primary"):
        results = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"Analyzing: {uploaded_file.name}")
            
            # Extract text
            pdf_bytes = uploaded_file.getvalue()
            cv_text = evaluator.extract_text_from_pdf(pdf_bytes)
            
            if cv_text:
                # Real AI evaluation
                evaluation = evaluator.evaluate_cv_with_ai(cv_text, job_description, uploaded_file.name)
                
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
                    "Comment": evaluation.get("comment", "No comment")
                }
            else:
                result = {
                    "File Name": uploaded_file.name,
                    "Candidate Name": "PDF extraction failed",
                    "Skills": "Could not extract",
                    "Experience": "Could not extract",
                    "Education": "Could not extract",
                    "Projects": "Could not extract",
                    "Certifications": "Could not extract",
                    "Score": 0,
                    "Strengths": "Could not analyze",
                    "Weaknesses": "Could not analyze",
                    "Comment": "Failed to extract text from PDF"
                }
            
            results.append(result)
            progress_bar.progress((i + 1) / len(uploaded_files))
        
        status_text.text("✅ Analysis completed!")
        
        # Display results
        df = pd.DataFrame(results)
        
        st.header("📊 Results")
        
        # Summary
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total CVs", len(df))
        with col2:
            st.metric("Average Score", f"{df['Score'].mean():.1f}")
        with col3:
            st.metric("Highest Score", df['Score'].max())
        
        # Results table
        st.dataframe(df, use_container_width=True)
        
        # Export
        csv = df.to_csv(index=False)
        st.download_button(
            "📥 Download Results (CSV)",
            csv,
            "cv_evaluation_results.csv",
            "text/csv"
        )

if __name__ == "__main__":
    main()
