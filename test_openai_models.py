#!/usr/bin/env python3
"""
Test script to check which OpenAI models are available with your API key.
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

def test_openai_models():
    """Test which OpenAI models are available."""
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("❌ Please set your OPENAI_API_KEY in the .env file")
        return
    
    client = OpenAI(api_key=api_key)
    
    # Models to test in order of preference
    models_to_test = [
        "gpt-4",
        "gpt-4-turbo-preview",
        "gpt-3.5-turbo",
        "gpt-3.5-turbo-16k"
    ]
    
    print("Testing OpenAI model availability...")
    print("=" * 50)
    
    available_models = []
    
    for model in models_to_test:
        try:
            print(f"Testing {model}...", end=" ")
            
            # Test with a simple request
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=1
            )
            
            print("✅ Available")
            available_models.append(model)
            
        except Exception as e:
            if "does not exist" in str(e) or "model_not_found" in str(e):
                print("❌ Not available")
            else:
                print(f"❌ Error: {str(e)}")
    
    print("=" * 50)
    
    if available_models:
        print(f"✅ Available models: {', '.join(available_models)}")
        print(f"🎯 Will use: {available_models[0]} (first available)")
        
        # Test a simple CV evaluation with the best available model
        print(f"\n🧪 Testing CV evaluation with {available_models[0]}...")
        try:
            response = client.chat.completions.create(
                model=available_models[0],
                messages=[
                    {"role": "system", "content": "You are an HR expert."},
                    {"role": "user", "content": "Rate this CV on a scale of 1-10: John Doe, Software Developer with 3 years Python experience."}
                ],
                max_tokens=50
            )
            print("✅ CV evaluation test successful!")
            print(f"Response: {response.choices[0].message.content.strip()}")
        except Exception as e:
            print(f"❌ CV evaluation test failed: {str(e)}")
            
    else:
        print("❌ No compatible models found!")
        print("Please check:")
        print("1. Your OpenAI API key is correct")
        print("2. Your account has sufficient credits")
        print("3. Your account has access to chat models")

if __name__ == "__main__":
    test_openai_models()
