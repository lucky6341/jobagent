#!/usr/bin/env python3
"""
Test script for Data Janitor analysis pipeline
Run this script to test the complete analysis workflow
"""

import os
import sys
import json
import pandas as pd

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_data_tools.settings')

# Initialize Django
import django
django.setup()

# Import our modules
from tools.utils.data_cleaner import DataCleaner
from tools.utils.ai_client import DeepSeekClient

def test_analysis_pipeline(csv_file_path):
    """Test the complete data analysis pipeline"""
    
    print(f"🔍 Testing analysis pipeline with: {csv_file_path}")
    print("-" * 50)
    
    # Step 1: Load data
    print("1. Loading data...")
    cleaner = DataCleaner(csv_file_path)
    success = cleaner.load_data()
    
    if not success:
        print("❌ Failed to load data")
        return False
    
    print(f"✅ Data loaded successfully")
    print(f"   Shape: {cleaner.df.shape}")
    print(f"   Columns: {list(cleaner.df.columns)}")
    
    # Step 2: Analyze data quality
    print("\n2. Analyzing data quality...")
    try:
        analysis = cleaner.analyze_data_quality()
        print(f"✅ Analysis completed successfully")
        print(f"   Quality score: {analysis['quality_score']}/100")
        print(f"   Missing data: {analysis['missing_data']['summary']['overall_missing_percentage']}%")
        print(f"   Columns with missing data: {analysis['missing_data']['summary']['columns_with_missing']}")
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 3: Test JSON serialization
    print("\n3. Testing JSON serialization...")
    try:
        json_str = json.dumps(analysis, indent=2)
        print("✅ Analysis JSON serialization successful")
    except Exception as e:
        print(f"❌ JSON serialization failed: {e}")
        return False
    
    # Step 4: Generate AI recommendations
    print("\n4. Generating AI recommendations...")
    try:
        ai_client = DeepSeekClient()
        recommendations = ai_client.generate_cleaning_strategy(analysis)
        
        json_str = json.dumps(recommendations, indent=2)
        print("✅ Recommendations generated and serialized successfully")
        print(f"   Number of recommendations: {len(recommendations['priority_actions'])}")
        print(f"   Expected improvement: {recommendations['expected_improvement']}")
    except Exception as e:
        print(f"❌ Recommendations failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 5: Display sample recommendations
    print("\n📋 Sample AI Recommendations:")
    for i, action in enumerate(recommendations['priority_actions'][:5]):
        impact_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(action.get('impact', 'low'), "⚪")
        print(f"   {i+1}. {impact_emoji} {action['reason']}")
    
    print("\n✅ All tests passed! The Data Janitor is working correctly.")
    return True

if __name__ == "__main__":
    # Test with the messy data CSV
    csv_file = "test_messy_data.csv"
    
    if not os.path.exists(csv_file):
        print(f"❌ Test file {csv_file} not found!")
        print("Make sure you have a CSV file in the project root directory.")
        sys.exit(1)
    
    success = test_analysis_pipeline(csv_file)
    
    if success:
        print("\n🎉 Ready to use! Upload your CSV file to the Data Janitor tool.")
    else:
        print("\n❌ Issues found. Please check the error messages above.")
        sys.exit(1)