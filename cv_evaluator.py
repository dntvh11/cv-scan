#!/usr/bin/env python3
"""
CV Evaluation System
====================

This script evaluates multiple CVs (in PDF format) against a Job Description
using OpenAI's GPT-4 API and exports the results to an Excel file.

Author: AI Assistant
Date: August 5, 2025
"""

import os
import json
import pandas as pd
import fitz  # PyMuPDF
from openai import OpenAI
from tqdm import tqdm
from dotenv import load_dotenv
from typing import Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class CVEvaluator:
    """Main class for evaluating CVs against Job Descriptions using OpenAI API."""
    
    def __init__(self):
        """Initialize the CV Evaluator with OpenAI client."""
        # Load environment variables
        load_dotenv()
        
        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here":
            raise ValueError("Please set your OPENAI_API_KEY in the .env file")
        
        self.client = OpenAI(api_key=api_key)
        self.cv_directory = "./cv_files/"
        self.results = []
        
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
                print(f"✅ Using model: {model}")
                return model
            except Exception as e:
                if "does not exist" in str(e) or "model_not_found" in str(e):
                    continue
                else:
                    # Other error, still try next model
                    continue
        
        # If no model works, raise error
        raise ValueError("❌ No compatible OpenAI model found. Please check your API key and account access.")
        
    def extract_text_from_pdf(self, pdf_path: str) -> Optional[str]:
        """
        Extract text content from a PDF file using PyMuPDF.
        
        Args:
            pdf_path (str): Path to the PDF file
            
        Returns:
            Optional[str]: Extracted text or None if extraction fails
        """
        try:
            doc = fitz.open(pdf_path)
            text = ""
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text += page.get_text()
            
            doc.close()
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {str(e)}")
            return None
    
    def create_evaluation_prompt(self, cv_text: str, job_description: str) -> str:
        """
        Create a structured prompt for OpenAI API to evaluate CV against JD.
        
        Args:
            cv_text (str): Text content of the CV
            job_description (str): Job description text
            
        Returns:
            str: Formatted prompt for the API
        """
        prompt = f"""
        You are an expert HR recruiter. Please analyze the following CV against the given Job Description and provide a structured evaluation.

        JOB DESCRIPTION:
        {job_description}

        CV CONTENT:
        {cv_text}

        Please extract and analyze the following information from the CV and provide your response in JSON format:

        {{
            "skills": "List the key technical and soft skills mentioned (comma-separated)",
            "experience": "Summarize work experience including years and relevant roles",
            "education": "List educational background (degrees, institutions, years)",
            "projects": "List relevant projects mentioned (if any)",
            "certifications": "List certifications mentioned (if any)",
            "score": 85,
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
        """
        Send CV and JD to OpenAI API for evaluation.
        
        Args:
            cv_text (str): Text content of the CV
            job_description (str): Job description text
            
        Returns:
            Dict: Structured evaluation results
        """
        try:
            prompt = self.create_evaluation_prompt(cv_text, job_description)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert HR recruiter who evaluates CVs professionally and provides structured feedback."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            # Extract and parse the JSON response
            response_text = response.choices[0].message.content.strip()
            
            # Try to extract JSON from the response
            try:
                # Look for JSON content between curly braces
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                
                if start_idx != -1 and end_idx != 0:
                    json_str = response_text[start_idx:end_idx]
                    evaluation = json.loads(json_str)
                else:
                    raise ValueError("No valid JSON found in response")
                    
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Failed to parse JSON response: {e}")
                # Fallback: create a basic structure
                evaluation = {
                    "skills": "Could not extract",
                    "experience": "Could not extract", 
                    "education": "Could not extract",
                    "projects": "Could not extract",
                    "certifications": "Could not extract",
                    "score": 0,
                    "comment": f"API response parsing failed: {response_text[:200]}..."
                }
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {str(e)}")
            return {
                "skills": "API Error",
                "experience": "API Error",
                "education": "API Error", 
                "projects": "API Error",
                "certifications": "API Error",
                "score": 0,
                "comment": f"API call failed: {str(e)}"
            }
    
    def get_pdf_files(self) -> List[str]:
        """
        Get list of PDF files from the cv_files directory.
        
        Returns:
            List[str]: List of PDF file paths
        """
        if not os.path.exists(self.cv_directory):
            logger.error(f"Directory {self.cv_directory} does not exist")
            return []
        
        pdf_files = []
        for filename in os.listdir(self.cv_directory):
            if filename.lower().endswith('.pdf'):
                pdf_files.append(os.path.join(self.cv_directory, filename))
        
        logger.info(f"Found {len(pdf_files)} PDF files in {self.cv_directory}")
        return pdf_files
    
    def process_cvs(self, job_description: str) -> pd.DataFrame:
        """
        Process all CVs against the job description.
        
        Args:
            job_description (str): Job description text
            
        Returns:
            pd.DataFrame: Results dataframe
        """
        pdf_files = self.get_pdf_files()
        
        if not pdf_files:
            logger.warning("No PDF files found to process")
            return pd.DataFrame()
        
        logger.info(f"Processing {len(pdf_files)} CV files...")
        
        # Process each CV with progress bar
        for pdf_path in tqdm(pdf_files, desc="Processing CVs"):
            filename = os.path.basename(pdf_path)
            logger.info(f"Processing: {filename}")
            
            # Extract text from PDF
            cv_text = self.extract_text_from_pdf(pdf_path)
            
            if cv_text is None:
                # Record error for failed extraction
                result = {
                    "File Name": filename,
                    "Skills": "PDF extraction failed",
                    "Experience": "PDF extraction failed",
                    "Education": "PDF extraction failed",
                    "Projects": "PDF extraction failed", 
                    "Certifications": "PDF extraction failed",
                    "Score": 0,
                    "Comment": "Failed to extract text from PDF file"
                }
            else:
                # Evaluate CV with OpenAI
                evaluation = self.evaluate_cv_with_openai(cv_text, job_description)
                
                result = {
                    "File Name": filename,
                    "Skills": evaluation.get("skills", "N/A"),
                    "Experience": evaluation.get("experience", "N/A"),
                    "Education": evaluation.get("education", "N/A"),
                    "Projects": evaluation.get("projects", "N/A"),
                    "Certifications": evaluation.get("certifications", "N/A"),
                    "Score": evaluation.get("score", 0),
                    "Comment": evaluation.get("comment", "No comment provided")
                }
            
            self.results.append(result)
        
        # Create DataFrame
        df = pd.DataFrame(self.results)
        return df
    
    def export_to_excel(self, df: pd.DataFrame, output_file: str = "cv_evaluation_results.xlsx") -> None:
        """
        Export results DataFrame to Excel file.
        
        Args:
            df (pd.DataFrame): Results dataframe
            output_file (str): Output Excel file name
        """
        try:
            # Create Excel writer with openpyxl engine
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='CV Evaluations', index=False)
                
                # Get workbook and worksheet
                workbook = writer.book
                worksheet = writer.sheets['CV Evaluations']
                
                # Auto-adjust column widths
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            logger.info(f"Results exported successfully to {output_file}")
            
        except Exception as e:
            logger.error(f"Error exporting to Excel: {str(e)}")
            raise


def main():
    """Main function to run the CV evaluation process."""
    print("=" * 60)
    print("CV EVALUATION SYSTEM")
    print("=" * 60)
    
    try:
        # Initialize evaluator
        evaluator = CVEvaluator()
        
        # Get job description from user
        print("\nPlease enter the Job Description:")
        print("(Press Enter twice when finished)\n")
        
        job_description_lines = []
        while True:
            line = input()
            if line == "" and job_description_lines:
                break
            job_description_lines.append(line)
        
        job_description = "\n".join(job_description_lines).strip()
        
        if not job_description:
            print("No job description provided. Using default example...")
            job_description = """
            Software Developer Position
            
            We are looking for a skilled Software Developer with experience in:
            - Python programming
            - Web development (Django/Flask)
            - Database management (SQL)
            - Version control (Git)
            - Problem-solving skills
            - Bachelor's degree in Computer Science or related field
            """
        
        print(f"\nJob Description received ({len(job_description)} characters)")
        print("\nStarting CV evaluation process...\n")
        
        # Process all CVs
        results_df = evaluator.process_cvs(job_description)
        
        if results_df.empty:
            print("No CVs were processed. Please check that PDF files exist in ./cv_files/ directory.")
            return
        
        # Display summary
        print(f"\n{'='*60}")
        print("EVALUATION SUMMARY")
        print(f"{'='*60}")
        print(f"Total CVs processed: {len(results_df)}")
        print(f"Average score: {results_df['Score'].mean():.1f}")
        print(f"Highest score: {results_df['Score'].max()}")
        print(f"Lowest score: {results_df['Score'].min()}")
        
        # Show top candidates
        print(f"\nTop 3 candidates:")
        top_candidates = results_df.nlargest(3, 'Score')[['File Name', 'Score']]
        for idx, row in top_candidates.iterrows():
            print(f"  {row['File Name']}: {row['Score']}")
        
        # Export to Excel
        print(f"\nExporting results to Excel...")
        evaluator.export_to_excel(results_df)
        
        print(f"\n{'='*60}")
        print("PROCESS COMPLETED SUCCESSFULLY!")
        print("Results saved to: cv_evaluation_results.xlsx")
        print(f"{'='*60}")
        
    except KeyboardInterrupt:
        print("\nProcess interrupted by user.")
    except Exception as e:
        logger.error(f"An error occurred: {str(e)}")
        print(f"\nError: {str(e)}")
        print("Please check the logs for more details.")


if __name__ == "__main__":
    main()
