#!/usr/bin/env python3
"""
Google Gemini API Key Setup Helper
This script helps you get and test your Google Gemini API key.
"""

import os
import webbrowser
from dotenv import load_dotenv

def setup_google_api_key():
    """Help user set up Google Gemini API key."""
    print("🤖 Google Gemini API Key Setup")
    print("=" * 50)
    
    load_dotenv()
    current_key = os.getenv("GOOGLE_API_KEY")
    
    if current_key and current_key != "your_google_api_key_here":
        print(f"✅ Found existing API key: {current_key[:10]}...{current_key[-4:]}")
        
        # Test the key
        try:
            import google.generativeai as genai
            genai.configure(api_key=current_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content("Hello")
            print("✅ API key works! You're ready to analyze CVs.")
            return True
        except Exception as e:
            print(f"❌ API key test failed: {str(e)}")
            print("Please get a new API key.")
    
    print("\n🆓 Google Gemini is FREE with generous limits!")
    print("Much better than OpenAI for CV analysis.")
    
    print("\n📋 Steps to get your FREE Google Gemini API key:")
    print("1. Go to: https://makersuite.google.com/app/apikey")
    print("2. Sign in with your Google account")
    print("3. Click 'Create API Key'")
    print("4. Copy the generated key")
    print("5. Add it to your .env file")
    
    # Option to open browser
    open_browser = input("\nOpen the API key page in your browser? (y/n): ")
    if open_browser.lower() == 'y':
        try:
            webbrowser.open("https://makersuite.google.com/app/apikey")
            print("🌐 Opened browser. Please follow the steps above.")
        except:
            print("Could not open browser. Please manually go to: https://makersuite.google.com/app/apikey")
    
    print("\n📝 Once you have your API key:")
    print("1. Open the .env file in this folder")
    print("2. Replace 'your_google_api_key_here' with your actual key")
    print("3. Save the file")
    print("4. Run the Gemini CV evaluator!")
    
    return False

def test_google_api():
    """Test the Google API key."""
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key or api_key == "your_google_api_key_here":
        print("❌ No Google API key found in .env file")
        return False
    
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        print("🧪 Testing Google Gemini API...")
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        response = model.generate_content("Hello! Can you help me analyze CVs?")
        print("✅ Google Gemini API test successful!")
        print(f"Response: {response.text[:100]}...")
        
        # Test CV analysis
        print("\n🧪 Testing CV analysis capability...")
        cv_test = """
        John Doe
        Software Developer
        
        Skills: Python, JavaScript, React
        Experience: 3 years at Tech Corp
        Education: BS Computer Science
        """
        
        prompt = f"""
        Analyze this CV and respond with JSON:
        {cv_test}
        
        {{
            "candidate_name": "John Doe",
            "score": 75,
            "comment": "Good technical skills"
        }}
        """
        
        response = model.generate_content(prompt)
        print("✅ CV analysis test successful!")
        print(f"Response preview: {response.text[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Google API test failed: {str(e)}")
        
        if "API_KEY_INVALID" in str(e):
            print("🔑 Invalid API key. Please check your key at: https://makersuite.google.com/app/apikey")
        elif "quota" in str(e).lower():
            print("📊 Quota exceeded. Google Gemini has very generous free limits, this is unusual.")
        else:
            print("🔧 Please check your internet connection and API key.")
        
        return False

if __name__ == "__main__":
    if not setup_google_api_key():
        print("\n⏳ Please set up your API key first, then run this script again to test it.")
    else:
        print("\n🎉 You're all set! Run the Gemini CV evaluator now.")
