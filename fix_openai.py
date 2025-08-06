#!/usr/bin/env python3
"""
OpenAI API Troubleshooting Script
This script helps diagnose and fix OpenAI API issues.
"""

import os
from openai import OpenAI
from dotenv import load_dotenv
import requests

def check_openai_account():
    """Check OpenAI account status and available models."""
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("❌ OPENAI_API_KEY not found in .env file")
        print("Please add your API key to the .env file:")
        print("OPENAI_API_KEY=sk-your-actual-key-here")
        return False
    
    print(f"✅ API Key found: {api_key[:10]}...{api_key[-4:]}")
    
    try:
        client = OpenAI(api_key=api_key)
        
        # Test API connection with the most basic model
        print("\n🔍 Testing API connection...")
        
        # Try different models in order of likelihood to work
        models_to_try = [
            "gpt-3.5-turbo",
            "gpt-4",
            "gpt-4-turbo-preview",
            "gpt-3.5-turbo-16k"
        ]
        
        working_model = None
        
        for model in models_to_try:
            try:
                print(f"Testing {model}...", end=" ")
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": "Hi"}],
                    max_tokens=5
                )
                print("✅ WORKS!")
                working_model = model
                break
            except Exception as e:
                print(f"❌ {str(e)}")
                
        if working_model:
            print(f"\n🎉 SUCCESS! Your API key works with model: {working_model}")
            
            # Test a simple CV evaluation
            print("\n🧪 Testing CV evaluation...")
            try:
                response = client.chat.completions.create(
                    model=working_model,
                    messages=[
                        {"role": "system", "content": "You are an HR expert who evaluates CVs."},
                        {"role": "user", "content": """
                        Please evaluate this CV and respond with a JSON:
                        CV: "John Doe - Software Developer with 3 years Python experience"
                        Job: "Looking for Python developer"
                        
                        Respond with: {"score": 85, "comment": "Good match"}
                        """}
                    ],
                    max_tokens=100
                )
                
                result = response.choices[0].message.content
                print(f"✅ CV Evaluation test successful!")
                print(f"Response: {result}")
                
                return working_model
                
            except Exception as e:
                print(f"❌ CV evaluation failed: {str(e)}")
                return None
        else:
            print("\n❌ No models work with your API key.")
            print("\n🔧 Troubleshooting steps:")
            print("1. Check your billing: https://platform.openai.com/account/billing")
            print("2. Add payment method if needed")
            print("3. Check usage limits: https://platform.openai.com/account/usage")
            print("4. Try a new API key: https://platform.openai.com/api-keys")
            return None
            
    except Exception as e:
        print(f"❌ API connection failed: {str(e)}")
        
        if "quota" in str(e).lower():
            print("\n💳 QUOTA EXCEEDED - Your account needs billing setup:")
            print("1. Go to: https://platform.openai.com/account/billing")
            print("2. Add a payment method")
            print("3. Purchase credits or set up auto-recharge")
            
        elif "unauthorized" in str(e).lower():
            print("\n🔑 INVALID API KEY:")
            print("1. Check your API key at: https://platform.openai.com/api-keys")
            print("2. Generate a new key if needed")
            print("3. Update your .env file")
            
        return None

def update_app_with_working_model(model_name):
    """Update the Streamlit app to use the working model."""
    print(f"\n🔧 Updating applications to use {model_name}...")
    
    # Update streamlit_app.py
    try:
        with open('streamlit_app.py', 'r') as f:
            content = f.read()
        
        # Replace the model in the _find_available_model method
        updated_content = content.replace(
            'self.available_models = [\n            "gpt-4",\n            "gpt-4-turbo-preview", \n            "gpt-3.5-turbo",\n            "gpt-3.5-turbo-16k"\n        ]',
            f'self.available_models = ["{model_name}"]'
        )
        
        with open('streamlit_app.py', 'w') as f:
            f.write(updated_content)
            
        print("✅ Updated streamlit_app.py")
        
    except Exception as e:
        print(f"❌ Failed to update streamlit_app.py: {e}")
    
    # Update cv_evaluator.py
    try:
        with open('cv_evaluator.py', 'r') as f:
            content = f.read()
        
        updated_content = content.replace(
            'self.available_models = [\n            "gpt-4",\n            "gpt-4-turbo-preview", \n            "gpt-3.5-turbo",\n            "gpt-3.5-turbo-16k"\n        ]',
            f'self.available_models = ["{model_name}"]'
        )
        
        with open('cv_evaluator.py', 'w') as f:
            f.write(updated_content)
            
        print("✅ Updated cv_evaluator.py")
        
    except Exception as e:
        print(f"❌ Failed to update cv_evaluator.py: {e}")

def main():
    """Main troubleshooting function."""
    print("🔍 OpenAI API Troubleshooting Tool")
    print("=" * 50)
    
    working_model = check_openai_account()
    
    if working_model:
        print(f"\n🎉 Great! Your API key works with {working_model}")
        
        update_choice = input("\nDo you want to update the apps to use this model? (y/n): ")
        if update_choice.lower() == 'y':
            update_app_with_working_model(working_model)
            print("\n✅ Applications updated!")
            print("You can now run: ./run_webapp.sh")
            print("This will use REAL AI analysis with your PDF CVs!")
        else:
            print(f"\nTo manually update, ensure your apps use model: {working_model}")
    else:
        print("\n❌ Unable to connect to OpenAI API")
        print("You'll need to fix the billing/API key issues first.")
        print("\nIn the meantime, you can use the demo mode:")
        print("python demo_app.py")

if __name__ == "__main__":
    main()
