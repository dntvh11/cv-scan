# CV Evaluation System

A Python script that evaluates multiple CVs (in PDF format) against a Job Description using OpenAI's GPT-4 API and exports the results to an Excel file.

## Features

- 📄 Extract text from PDF CVs using PyMuPDF
- 🤖 Evaluate CVs against Job Descriptions using GPT-4
- 📊 Generate structured evaluation reports
- 📈 Export results to Excel with auto-formatted columns
- 🔄 Progress tracking with tqdm
- 🛡️ Error handling for failed PDF parsing or API calls
- 📝 Comprehensive logging

## Requirements

- Python 3.8+
- OpenAI API key
- PDF files in `./cv_files/` directory

## Installation

1. **Clone or download this project**

2. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your OpenAI API key:**
   - Open the `.env` file
   - Replace `your_openai_api_key_here` with your actual OpenAI API key
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

4. **Add CV files:**
   - Place all CV PDF files in the `./cv_files/` directory
   - The script will process all PDF files in this directory

## Usage

### Smart Launcher (Recommended)

The smart launcher automatically detects your OpenAI API status and chooses the appropriate mode:

```bash
./run_smart.sh
```

This will:
- ✅ **Full AI Mode**: If OpenAI API is working with sufficient credits
- 🎭 **Demo Mode**: If API has quota issues or is not available
- 📝 **Guidance**: Provides clear instructions for API setup

### Manual Launch Options

#### Option 1: Demo Mode (No API Required)
Perfect for testing the interface and workflow:
```bash
streamlit run demo_app.py
```

#### Option 2: Full AI Mode (Requires OpenAI API)
```bash
streamlit run streamlit_app.py
```

#### Option 3: Command Line Interface
```bash
python cv_evaluator.py
```

### Web Interface Access
- Open your browser to `http://localhost:8501`
- Upload PDF files and enter job description
- View results in an interactive web interface

## OpenAI API Setup

⚠️ **Important**: Your current OpenAI account has insufficient credits for API calls.

### To Enable Full AI Evaluation:

1. **Visit OpenAI Billing**: https://platform.openai.com/account/billing
2. **Add Payment Method**: Add a credit card to your account
3. **Add Credits**: Add $5-20 credits (typical usage: $0.01-0.10 per CV)
4. **Verify Access**: Restart the application

### Current Status:
- ❌ OpenAI API: Quota exceeded (insufficient credits)
- ✅ Demo Mode: Available for testing interface
- 📊 Full Features: Available in demo mode with simulated results
   - Press Enter twice when finished

3. **Wait for processing:**
   - The script will process each CV file with a progress bar
   - Each CV is evaluated against the job description using GPT-4

4. **View results:**
   - Results are displayed in the terminal
   - An Excel file `cv_evaluation_results.xlsx` is generated

## Output

The script generates an Excel file with the following columns:

| Column | Description |
|--------|-------------|
| File Name | Name of the CV PDF file |
| Skills | Extracted technical and soft skills |
| Experience | Summary of work experience |
| Education | Educational background |
| Projects | Relevant projects mentioned |
| Certifications | Professional certifications |
| Score | Matching score (0-100) |
| Comment | 2-3 sentence evaluation |

## Example Output

```
CV EVALUATION SYSTEM
============================================================

Please enter the Job Description:
(Press Enter twice when finished)

Software Developer Position
[... job description ...]

Job Description received (234 characters)

Starting CV evaluation process...

Processing CVs: 100%|████████████| 5/5 [01:23<00:00, 16.72s/it]

============================================================
EVALUATION SUMMARY
============================================================
Total CVs processed: 5
Average score: 78.4
Highest score: 92
Lowest score: 61

Top 3 candidates:
  john_doe_cv.pdf: 92
  jane_smith_cv.pdf: 87
  mike_johnson_cv.pdf: 83

Exporting results to Excel...

============================================================
PROCESS COMPLETED SUCCESSFULLY!
Results saved to: cv_evaluation_results.xlsx
============================================================
```

## Project Structure

```
cv-scan/
├── cv_evaluator.py          # Main script
├── requirements.txt         # Python dependencies
├── .env                    # Environment variables (API key)
├── README.md              # This file
├── sample_jd.txt          # Sample job description
├── cv_files/              # Directory for CV PDF files
│   ├── candidate1.pdf
│   ├── candidate2.pdf
│   └── ...
└── cv_evaluation_results.xlsx  # Generated output file
```

## Error Handling

The script handles various error scenarios:

- **PDF extraction failures**: Recorded in the results with error message
- **OpenAI API errors**: Handled gracefully with fallback responses
- **Missing API key**: Clear error message with setup instructions
- **Empty CV directory**: Warning message if no PDF files found
- **JSON parsing errors**: Fallback to basic structure with error details

## Customization

### Modify Evaluation Criteria

You can customize the evaluation prompt in the `create_evaluation_prompt` method to:
- Add more specific criteria
- Change the scoring methodology
- Include additional fields
- Modify the output format

### Change OpenAI Model

To use a different model, modify the `model` parameter in the `evaluate_cv_with_openai` method:
```python
response = self.client.chat.completions.create(
    model="gpt-3.5-turbo",  # or "gpt-4-turbo"
    # ... other parameters
)
```

### Adjust Output Format

Modify the `export_to_excel` method to:
- Change column formatting
- Add charts or visualizations
- Create multiple sheets
- Apply conditional formatting

## Troubleshooting

### Common Issues

1. **Import errors**: Make sure all dependencies are installed with `pip install -r requirements.txt`

2. **API key errors**: 
   - Verify your OpenAI API key is correct
   - Ensure you have sufficient API credits
   - Check that the key has the necessary permissions

3. **PDF parsing errors**:
   - Ensure PDF files are not password-protected
   - Check that files are valid PDF format
   - Some scanned PDFs may not extract text properly

4. **Excel export errors**:
   - Make sure the output directory is writable
   - Close any existing Excel files with the same name

### Getting Help

If you encounter issues:
1. Check the console output for error messages
2. Review the generated log files
3. Verify all requirements are installed correctly
4. Ensure your OpenAI API key is valid and has credits

## License

This project is provided as-is for educational and evaluation purposes.

## Contributing

Feel free to submit issues and enhancement requests!
