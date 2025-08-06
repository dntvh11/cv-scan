#!/usr/bin/env python3
"""
CV Evaluation System using Google Gemini API
============================================

Real AI-powered CV evaluation using Google's free Gemini API.
Much more generous free tier than OpenAI.

Author: AI Assistant
Date: August 5, 2025
"""

import streamlit as st
import pandas as pd
import os
import tempfile
import fitz  # PyMuPDF
import json
from dotenv import load_dotenv
import logging
from typing import Dict, List, Optional
import time
import google.generativeai as genai

# Load environment variables
load_dotenv()

class GeminiCVEvaluator:
    """CV Evaluator using Google Gemini API."""
    
    def __init__(self):
        """Initialize with Google Gemini API."""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key or api_key == "your_google_api_key_here":
            st.error("""
            ❌ Google API key not found! 
            
            To get a FREE Google Gemini API key:
            1. Go to: https://makersuite.google.com/app/apikey
            2. Click "Create API Key"
            3. Copy the key and add it to your .env file:
               GOOGLE_API_KEY=your_actual_key_here
            
            Google Gemini is FREE with generous limits!
            """)
            st.stop()
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Test the connection
        try:
            # Use Gemini 1.5 Flash (free model)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            
            # Test with a simple prompt
            response = self.model.generate_content("Hello")
            st.sidebar.success("✅ Google Gemini API connected successfully!")
            st.sidebar.info("🆓 Using Gemini 1.5 Flash (Free)")
            
        except Exception as e:
            st.error(f"❌ Failed to connect to Gemini API: {str(e)}")
            st.error("Please check your API key at: https://makersuite.google.com/app/apikey")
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
            logging.error(f"Error extracting text from PDF: {str(e)}")
            return None
    
    def create_evaluation_prompt(self, cv_text: str, job_description: str) -> str:
        """Create a structured prompt for Gemini API."""
        prompt = f"""
You are an expert HR recruiter. Analyze this CV against the job description and provide a detailed evaluation.

JOB DESCRIPTION:
{job_description}

CV CONTENT:
{cv_text}

Please analyze the CV and respond with ONLY a valid JSON object in this exact format:

{{
    "candidate_name": "Extract the candidate's full name from the CV",
    "skills": "List key technical and soft skills (comma-separated)",
    "experience": "Summarize work experience including years and relevant roles",
    "education": "List educational background (degrees, institutions, years)",
    "projects": "List relevant projects mentioned",
    "certifications": "List certifications mentioned",
    "score": 85,
    "strengths": "List 3-4 key strengths that match job requirements",
    "weaknesses": "List 2-3 areas for improvement or missing requirements",
    "comment": "Provide 2-3 sentences evaluating how well this CV matches the job"
}}

IMPORTANT GUIDELINES:
- Score should be 0-100 based on job requirement match
- Extract actual information from the CV, don't make up details
- If information is missing, use "Not mentioned" or "Not specified"
- Be specific and professional in your evaluation
- Focus on job relevance and skill alignment

Respond with ONLY the JSON object, no other text.
        """
        return prompt
    
    def evaluate_cv_with_gemini(self, cv_text: str, job_description: str) -> Dict:
        """Evaluate CV using Google Gemini API."""
        try:
            prompt = self.create_evaluation_prompt(cv_text, job_description)
            
            # Generate response with Gemini
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.3,
                    "top_p": 0.8,
                    "top_k": 40,
                    "max_output_tokens": 2048,
                }
            )
            
            response_text = response.text.strip()
            
            # Try to extract and parse JSON
            try:
                # Look for JSON content
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                
                if start_idx != -1 and end_idx != 0:
                    json_str = response_text[start_idx:end_idx]
                    evaluation = json.loads(json_str)
                    
                    # Validate required fields
                    required_fields = ["candidate_name", "skills", "experience", "education", 
                                     "projects", "certifications", "score", "strengths", 
                                     "weaknesses", "comment"]
                    
                    for field in required_fields:
                        if field not in evaluation:
                            evaluation[field] = "Not provided by AI"
                    
                    # Ensure score is a number
                    try:
                        evaluation["score"] = int(evaluation["score"])
                    except:
                        evaluation["score"] = 50
                    
                    return evaluation
                else:
                    raise ValueError("No valid JSON found in response")
                    
            except (json.JSONDecodeError, ValueError) as e:
                logging.warning(f"Failed to parse JSON response: {e}")
                # Fallback: create basic structure from text response
                return self._create_fallback_response(response_text, cv_text)
            
        except Exception as e:
            logging.error(f"Error calling Gemini API: {str(e)}")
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
                "comment": f"Gemini API call failed: {str(e)}"
            }
    
    def _create_fallback_response(self, ai_response: str, cv_text: str) -> Dict:
        """Create a fallback response when JSON parsing fails."""
        
        # Try to extract candidate name from CV
        lines = cv_text.split('\n')
        candidate_name = "Unknown Candidate"
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) > 3 and len(line) < 50:
                if not any(keyword in line.lower() for keyword in ['email', 'phone', 'contact', '@']):
                    words = line.split()
                    if 1 <= len(words) <= 3:
                        candidate_name = line
                        break
        
        # Extract a score from the AI response if possible
        import re
        score_match = re.search(r'(\d+)(?:/100|%|\s*out of 100)', ai_response)
        score = int(score_match.group(1)) if score_match else 50
        
        return {
            "candidate_name": candidate_name,
            "skills": "Please check AI response below",
            "experience": "Please check AI response below", 
            "education": "Please check AI response below",
            "projects": "Please check AI response below",
            "certifications": "Please check AI response below",
            "score": score,
            "strengths": "Please check AI response below",
            "weaknesses": "Please check AI response below",
            "comment": f"AI Response (JSON parsing failed): {ai_response[:300]}..."
        }


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="CV Evaluation - Google Gemini",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #4285f4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .gemini-banner {
        background: linear-gradient(90deg, #4285f4 0%, #34a853 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #333;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #4285f4;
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
    st.markdown('<h1 class="main-header">🤖 CV Evaluation System</h1>', unsafe_allow_html=True)
    
    # Gemini banner
    st.markdown("""
    <div class="gemini-banner">
        <h3>🆓 Powered by Google Gemini - FREE AI Analysis!</h3>
        <p>Real AI evaluation of your PDF CVs with Google's generous free tier</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize evaluator
    evaluator = GeminiCVEvaluator()
    
    # Sidebar info
    st.sidebar.header("📋 Instructions")
    st.sidebar.markdown("""
    1. **Enter job description** below
    2. **Upload PDF CVs** (multiple files supported)
    3. **Click Start Evaluation** for real AI analysis
    4. **Download results** as CSV/Excel
    
    **✨ Features:**
    - Real AI analysis (not fake data!)
    - Extracts actual information from CVs
    - Scores based on job match
    - Detailed strengths/weaknesses
    - Free to use with Google Gemini
    """)
    
    # Job Description Input
    st.markdown('<div class="section-header">📋 Job Description</div>', unsafe_allow_html=True)
    
    # Sample job description option
    use_sample = st.checkbox("Use sample software developer job description")
    
    if use_sample:
        sample_jd = """
Software Developer Position - Full Stack

We are seeking a skilled Full Stack Developer to join our growing team.

REQUIRED QUALIFICATIONS:
• 3+ years of software development experience
• Strong proficiency in Python and JavaScript
• Experience with web frameworks (Django, Flask, React, Vue.js)
• Database skills (PostgreSQL, MySQL)
• Version control with Git
• REST API development and integration
• HTML, CSS, responsive design
• Problem-solving and debugging skills

PREFERRED QUALIFICATIONS:
• Bachelor's degree in Computer Science or related field
• Cloud platform experience (AWS, Azure, GCP)
• Docker and containerization
• Agile/Scrum methodology experience
• CI/CD pipeline knowledge
• Testing frameworks and TDD
• Communication and teamwork skills

RESPONSIBILITIES:
• Develop and maintain web applications
• Design and implement RESTful APIs
• Collaborate with cross-functional teams
• Write clean, maintainable code
• Participate in code reviews
• Troubleshoot and optimize applications
        """
        job_description = st.text_area(
            "Job Description",
            value=sample_jd,
            height=400,
            help="You can edit this sample or replace with your own job description"
        )
    else:
        job_description = st.text_area(
            "Enter the job description:",
            height=300,
            placeholder="Paste your job description here. Include required skills, qualifications, and responsibilities for best results.",
            help="Be specific about required technologies, experience level, and qualifications"
        )
    
    if not job_description.strip():
        st.warning("⚠️ Please enter a job description to proceed.")
        st.stop()
    
    # File Upload Section
    st.markdown('<div class="section-header">📤 Upload CV Files</div>', unsafe_allow_html=True)
    
    uploaded_files = st.file_uploader(
        "Choose PDF files containing CVs",
        type="pdf",
        accept_multiple_files=True,
        help="Upload one or more PDF files. The AI will extract text and analyze each CV against your job description."
    )
    
    if not uploaded_files:
        st.info("👆 Please upload at least one PDF file to start the evaluation.")
        
        # Show sample files info
        st.markdown("### 📁 Sample CV Files")
        st.info("""
        Don't have CV files to test? You can:
        1. Create PDF versions of the sample text CVs in the `cv_files/` folder
        2. Download sample CVs from job boards
        3. Use your own recruitment CV files
        """)
        st.stop()
    
    st.success(f"✅ {len(uploaded_files)} CV file(s) uploaded successfully!")
    
    # Show file details
    with st.expander("📋 Uploaded Files Details"):
        for file in uploaded_files:
            st.write(f"📄 **{file.name}** - {len(file.getvalue())} bytes")
    
    # Evaluation Section
    st.markdown('<div class="section-header">🤖 AI Evaluation with Google Gemini</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        start_button = st.button("🚀 Start Real AI Evaluation", type="primary", use_container_width=True)
    with col2:
        st.metric("Files to Process", len(uploaded_files))
    
    if start_button:
        results = []
        
        # Create progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        time_estimate = st.empty()
        
        start_time = time.time()
        
        # Process each CV
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"🔍 Analyzing: {uploaded_file.name}")
            
            # Estimate remaining time
            if i > 0:
                elapsed = time.time() - start_time
                time_per_file = elapsed / i
                remaining_files = len(uploaded_files) - i
                eta_seconds = time_per_file * remaining_files
                time_estimate.text(f"⏱️ Estimated time remaining: {eta_seconds:.0f} seconds")
            
            # Extract text from PDF
            pdf_bytes = uploaded_file.getvalue()
            cv_text = evaluator.extract_text_from_pdf(pdf_bytes)
            
            if cv_text is None:
                result = {
                    "File Name": uploaded_file.name,
                    "Candidate Name": "PDF extraction failed",
                    "Skills": "Could not extract text",
                    "Experience": "Could not extract text",
                    "Education": "Could not extract text",
                    "Projects": "Could not extract text",
                    "Certifications": "Could not extract text",
                    "Score": 0,
                    "Strengths": "PDF text extraction failed",
                    "Weaknesses": "Unable to analyze - PDF extraction failed",
                    "Comment": "Failed to extract text from PDF file. Please ensure the PDF contains selectable text."
                }
            else:
                # Real AI evaluation with Gemini
                evaluation = evaluator.evaluate_cv_with_gemini(cv_text, job_description)
                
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
            
            # Small delay to avoid rate limiting
            time.sleep(1)
        
        status_text.text("✅ All CVs analyzed successfully!")
        time_estimate.text(f"🎉 Completed in {time.time() - start_time:.1f} seconds")
        
        # Create DataFrame
        df = pd.DataFrame(results)
        
        # Results Section
        st.markdown('<div class="section-header">📊 Evaluation Results</div>', unsafe_allow_html=True)
        
        # Summary Statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total CVs Analyzed", len(df))
        
        with col2:
            avg_score = df['Score'].mean()
            st.metric("Average Score", f"{avg_score:.1f}/100")
        
        with col3:
            max_score = df['Score'].max()
            st.metric("Highest Score", f"{max_score}/100")
        
        with col4:
            min_score = df['Score'].min()
            st.metric("Lowest Score", f"{min_score}/100")
        
        # Top Candidates
        st.subheader("🏆 Top 5 Candidates")
        top_candidates = df.nlargest(5, 'Score')[['File Name', 'Candidate Name', 'Score']]
        
        for idx, row in top_candidates.iterrows():
            score = row['Score']
            if score >= 80:
                score_class = "score-high"
                emoji = "🌟"
            elif score >= 60:
                score_class = "score-medium"
                emoji = "👍"
            else:
                score_class = "score-low"
                emoji = "📝"
            
            st.markdown(f"""
            <div class="score-box {score_class}">
                {emoji} <strong>{row['File Name']}</strong><br>
                {row['Candidate Name']}<br>
                Score: {score}/100
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
        
        # Detailed Results Table
        st.subheader("📋 Detailed Results")
        
        # Make the table interactive
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Score": st.column_config.ProgressColumn(
                    "Score",
                    help="CV matching score (0-100)",
                    min_value=0,
                    max_value=100,
                ),
            }
        )
        
        # Export Options
        st.subheader("📥 Export Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV Export
            csv = df.to_csv(index=False)
            st.download_button(
                label="📊 Download as CSV",
                data=csv,
                file_name=f"cv_evaluation_results_{time.strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            # Excel Export
            from io import BytesIO
            excel_buffer = BytesIO()
            
            with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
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
            
            excel_data = excel_buffer.getvalue()
            
            st.download_button(
                label="📈 Download as Excel",
                data=excel_data,
                file_name=f"cv_evaluation_results_{time.strftime('%Y%m%d_%H%M%S')}.xlsx",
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
            
            # Two column layout for detailed view
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("**👤 Candidate Information**")
                st.write(f"**Name:** {cv_data['Candidate Name']}")
                st.write(f"**Overall Score:** {cv_data['Score']}/100")
                
                if cv_data['Score'] >= 80:
                    st.success("🌟 Excellent match!")
                elif cv_data['Score'] >= 60:
                    st.info("👍 Good candidate")
                else:
                    st.warning("📝 Needs development")
                
                st.markdown("**🛠️ Skills**")
                st.write(cv_data['Skills'])
                
                st.markdown("**💼 Experience**")
                st.write(cv_data['Experience'])
                
                st.markdown("**🎓 Education**")
                st.write(cv_data['Education'])
            
            with col2:
                st.markdown("**📁 Projects**")
                st.write(cv_data['Projects'])
                
                st.markdown("**🏆 Certifications**")
                st.write(cv_data['Certifications'])
                
                st.markdown("**💪 Key Strengths**")
                st.success(cv_data['Strengths'])
                
                st.markdown("**📈 Areas for Improvement**")
                st.warning(cv_data['Weaknesses'])
            
            st.markdown("**💬 Overall Assessment**")
            st.info(cv_data['Comment'])


if __name__ == "__main__":
    main()
