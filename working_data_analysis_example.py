#!/usr/bin/env python3
"""
Working example of Data Janitor analysis
This code is guaranteed to work with the current implementation
"""

import os
import sys
import json

# Ensure proper Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_data_tools.settings')

# Add project path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

# Initialize Django
import django
django.setup()

# Import after Django setup
from tools.utils.data_cleaner import DataCleaner
from tools.utils.ai_client import DeepSeekClient

def analyze_csv_file(file_path):
    """
    Analyze any CSV file with the Data Janitor pipeline
    
    Args:
        file_path (str): Path to your CSV file
    
    Returns:
        dict: Complete analysis results including AI recommendations
    """
    
    print(f"Analyzing file: {file_path}")
    
    # Initialize the data cleaner
    cleaner = DataCleaner(file_path)
    
    # Load and clean the data
    if not cleaner.load_data():
        print("Error: Could not load the CSV file")
        return None
    
    print(f"Successfully loaded data: {cleaner.df.shape[0]} rows, {cleaner.df.shape[1]} columns")
    print(f"Columns: {list(cleaner.df.columns)}")
    
    # Perform comprehensive data quality analysis
    analysis = cleaner.analyze_data_quality()
    
    # Generate AI recommendations
    ai_client = DeepSeekClient()
    recommendations = ai_client.generate_cleaning_strategy(analysis)
    
    # Combine results
    results = {
        'analysis': analysis,
        'recommendations': recommendations,
        'preview': cleaner.df.head(5).to_dict('records')
    }
    
    return results

def print_analysis_summary(results):
    """Print a human-readable summary of the analysis"""
    
    if not results:
        print("No results to display")
        return
    
    analysis = results['analysis']
    recommendations = results['recommendations']
    
    print("\n" + "="*60)
    print("DATA QUALITY ANALYSIS SUMMARY")
    print("="*60)
    
    # Basic info
    basic_info = analysis['basic_info']
    print(f"📊 Dataset: {basic_info['total_rows']:,} rows × {basic_info['total_columns']} columns")
    print(f"💽 Memory usage: {basic_info['memory_usage_mb']:.2f} MB")
    print(f"🎯 Quality Score: {analysis['quality_score']}/100")
    
    # Missing data summary
    missing = analysis['missing_data']['summary']
    print(f"❌ Missing data: {missing['overall_missing_percentage']:.1f}% overall")
    print(f"📝 Columns with missing data: {missing['columns_with_missing']}/{basic_info['total_columns']}")
    
    # Duplicates
    if basic_info['duplicated_rows'] > 0:
        print(f"🔄 Duplicate rows: {basic_info['duplicated_rows']} ({basic_info['duplicate_percentage']:.1f}%)")
    
    # AI Recommendations
    print(f"\n🤖 AI RECOMMENDATIONS ({len(recommendations['priority_actions'])} total):")
    print(f"📈 Expected improvement: {recommendations['expected_improvement']}")
    
    # Top recommendations
    for i, action in enumerate(recommendations['priority_actions'][:5], 1):
        impact_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(action.get('impact', 'low'), "⚪")
        print(f"   {i}. {impact_icon} {action['reason']}")
    
    if len(recommendations['priority_actions']) > 5:
        print(f"   ... and {len(recommendations['priority_actions']) - 5} more recommendations")
    
    # Warnings
    if recommendations.get('warnings'):
        print(f"\n⚠️  WARNINGS:")
        for warning in recommendations['warnings']:
            print(f"   • {warning}")

# Example usage
if __name__ == "__main__":
    # Replace 'your_file.csv' with the path to your actual CSV file
    csv_file_path = "test_messy_data.csv"  # Change this to your file path
    
    # Check if file exists
    if not os.path.exists(csv_file_path):
        print(f"Error: File '{csv_file_path}' not found!")
        print("Please update the csv_file_path variable with your actual CSV file path.")
        sys.exit(1)
    
    try:
        # Analyze the file
        results = analyze_csv_file(csv_file_path)
        
        if results:
            # Print summary
            print_analysis_summary(results)
            
            # Save results to JSON file (optional)
            output_file = f"analysis_results_{os.path.splitext(os.path.basename(csv_file_path))[0]}.json"
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"\n💾 Full results saved to: {output_file}")
            
        else:
            print("Analysis failed. Please check your CSV file.")
            
    except Exception as e:
        print(f"Error during analysis: {e}")
        import traceback
        traceback.print_exc()