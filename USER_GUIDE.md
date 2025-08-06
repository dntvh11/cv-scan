# CV Evaluation System - User Guide

## Web Application Features

### 📋 Job Description Input
- **Sample Job Description**: Check the box to use a pre-filled software developer job description
- **Custom Job Description**: Enter your own job description with required skills, qualifications, and responsibilities

### 📤 CV Upload
- **Multiple File Support**: Upload multiple PDF files at once
- **Drag & Drop**: Simply drag PDF files into the upload area
- **File Validation**: Only PDF files are accepted

### 🤖 AI-Powered Evaluation
Each CV is analyzed for:
- **Candidate Information**: Name extraction from CV
- **Skills Assessment**: Technical and soft skills matching
- **Experience Analysis**: Work history and relevance
- **Education Background**: Degrees, institutions, and years
- **Project Portfolio**: Relevant projects mentioned
- **Certifications**: Professional certifications
- **Scoring**: 0-100 compatibility score
- **Strengths & Weaknesses**: Detailed feedback

### 📊 Results Dashboard
- **Summary Statistics**: Average, highest, and lowest scores
- **Top Candidates**: Highlighted top 3 performers
- **Interactive Table**: Sortable and filterable results
- **Individual Analysis**: Detailed view for each candidate
- **Excel Export**: Download comprehensive results

## How to Use

### 1. Setup (First Time Only)
```bash
# Install dependencies
pip install -r requirements.txt

# Set up your OpenAI API key in .env file
OPENAI_API_KEY=your_actual_api_key_here
```

### 2. Start the Web Application
```bash
# Method 1: Using the run script
./run_webapp.sh

# Method 2: Direct command
streamlit run streamlit_app.py
```

### 3. Access the Interface
- Open your browser to `http://localhost:8501`
- The application will load automatically

### 4. Evaluate CVs
1. **Enter Job Description**: Use sample or paste your own
2. **Upload CVs**: Select one or multiple PDF files
3. **Start Evaluation**: Click the "Start Evaluation" button
4. **Review Results**: View scores, rankings, and detailed analysis
5. **Export Data**: Download Excel report for further analysis

## Tips for Best Results

### Job Description Quality
- **Be Specific**: Include exact technologies, years of experience
- **List Requirements**: Separate required vs. preferred qualifications
- **Include Soft Skills**: Communication, teamwork, problem-solving
- **Mention Education**: Degree requirements and preferred institutions

### CV Preparation
- **PDF Format**: Ensure CVs are in PDF format
- **Clear Text**: Avoid image-based CVs that can't be parsed
- **Standard Structure**: Use conventional CV sections (Skills, Experience, Education)
- **Readable Fonts**: Use standard fonts for better text extraction

### Evaluation Interpretation

#### Score Ranges
- **80-100**: Excellent match, strong candidate
- **60-79**: Good match, worth considering
- **40-59**: Moderate match, may need training
- **0-39**: Poor match, significant gaps

#### Key Sections
- **Skills**: Direct technology and tool matches
- **Experience**: Relevant industry and role experience
- **Education**: Academic background alignment
- **Projects**: Practical application demonstration
- **Certifications**: Professional development and expertise

## Troubleshooting

### Common Issues

**1. "API Error" in Results**
- Check your OpenAI API key in `.env` file
- Ensure you have sufficient API credits
- Verify internet connection

**2. "PDF Extraction Failed"**
- CV might be image-based (scanned document)
- Try converting to text-based PDF
- Check if file is corrupted

**3. Web App Won't Start**
- Ensure Python virtual environment is activated
- Install missing dependencies: `pip install -r requirements.txt`
- Check port 8501 is not in use by another application

**4. Slow Processing**
- Large CVs take longer to process
- OpenAI API has rate limits
- Consider processing fewer CVs at once

### Performance Optimization

**For Large Batches (10+ CVs)**
- Process in smaller batches
- Consider upgrading OpenAI API plan for higher rate limits
- Monitor API usage on OpenAI dashboard

**For Better Accuracy**
- Use detailed, specific job descriptions
- Ensure CVs are well-formatted and readable
- Review and refine evaluation criteria

## Security Notes

- **API Key Protection**: Never commit `.env` file to version control
- **Local Processing**: All CV processing happens locally except AI analysis
- **Data Privacy**: CVs are sent to OpenAI for analysis - review their privacy policy
- **Temporary Storage**: Uploaded files are processed in memory and not saved permanently

## Advanced Usage

### Customizing Evaluation Criteria
Modify the `create_evaluation_prompt()` function in `streamlit_app.py` to:
- Add industry-specific criteria
- Adjust scoring weights
- Include additional evaluation fields

### Batch Processing via CLI
For automation, use the command-line version:
```bash
python cv_evaluator.py
```

### Integration with Other Systems
The evaluation logic can be integrated into:
- HR management systems
- Recruitment platforms
- Automated screening pipelines

## Support

For issues or questions:
1. Check this user guide
2. Review error messages in the web interface
3. Check the terminal output for detailed logs
4. Ensure all dependencies are properly installed
