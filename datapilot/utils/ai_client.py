import requests
import json
from django.conf import settings
from typing import Dict, Any


class DataPilotAIClient:
    """AI client for DataPilot tools following Techyvia patterns"""
    
    def __init__(self):
        self.api_key = getattr(settings, 'DEEPSEEK_API_KEY', None)
        self.base_url = getattr(settings, 'DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
        self.timeout = getattr(settings, 'AI_API_TIMEOUT', 30)
        
        if self.api_key:
            self.headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
    
    def is_available(self) -> bool:
        """Check if AI service is available"""
        return bool(self.api_key)
    
    def generate_cleaning_strategy(self, analysis_summary: Dict) -> Dict[str, Any]:
        """Generate intelligent cleaning strategy using AI"""
        
        if not self.is_available():
            return self._get_fallback_cleaning_strategy(analysis_summary)
        
        # Enhanced prompt for better AI responses
        prompt = self._build_cleaning_prompt(analysis_summary)
        
        try:
            response = self._make_ai_request(prompt, "data cleaning expert")
            
            if response and 'choices' in response:
                ai_content = response['choices'][0]['message']['content']
                try:
                    return json.loads(ai_content)
                except json.JSONDecodeError:
                    return self._get_fallback_cleaning_strategy(analysis_summary)
            else:
                return self._get_fallback_cleaning_strategy(analysis_summary)
                
        except Exception as e:
            print(f"AI API Error: {e}")
            return self._get_fallback_cleaning_strategy(analysis_summary)
    
    def _build_cleaning_prompt(self, analysis: Dict) -> str:
        """Build enhanced prompt for data cleaning"""
        return f"""
        You are an expert data scientist working for Techyvia. Analyze this data quality report and provide cleaning recommendations.
        
        Data Analysis Summary:
        - Total rows: {analysis['basic_info']['total_rows']}
        - Total columns: {analysis['basic_info']['total_columns']} 
        - Duplicate rows: {analysis['basic_info']['duplicated_rows']} ({analysis['basic_info']['duplicate_percentage']}%)
        - Quality score: {analysis['quality_score']}/100
        
        Missing Data Issues:
        {json.dumps(analysis['missing_data'], indent=2)}
        
        Column Analysis:
        {json.dumps(analysis['column_analysis'], indent=2)}
        
        Provide recommendations in this exact JSON format:
        {{
            "priority_actions": [
                {{"action": "action_name", "reason": "detailed_explanation", "impact": "high/medium/low", "confidence": "high/medium/low"}}
            ],
            "cleaning_strategy": {{
                "handle_missing": true/false,
                "missing_strategy": "drop_rows/fill_smart/fill_custom",
                "remove_duplicates": true/false,
                "remove_outliers": true/false,
                "optimize_dtypes": true/false,
                "standardize_formats": true/false
            }},
            "expected_improvement": "percentage improvement in quality score",
            "warnings": ["potential data loss warnings"],
            "code_snippets": [
                {{"operation": "operation_name", "code": "pandas_code", "explanation": "what_it_does"}}
            ]
        }}
        """
    
    def _make_ai_request(self, prompt: str, system_role: str) -> Dict:
        """Make request to AI API with error handling"""
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": f"You are a {system_role}. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.1,
                    "max_tokens": 2000
                },
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"AI API returned status {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            print("AI API request timed out")
            return None
        except Exception as e:
            print(f"AI API request failed: {e}")
            return None
    
    def _get_fallback_cleaning_strategy(self, analysis: Dict) -> Dict[str, Any]:
        """Enhanced fallback strategy with better recommendations"""
        
        priority_actions = []
        
        # Analyze missing data
        missing_data = analysis.get('missing_data', {})
        if 'by_column' in missing_data:
            for col, data in missing_data['by_column'].items():
                if data['percentage'] > 50:
                    priority_actions.append({
                        "action": f"drop_column_{col.replace(' ', '_')}",
                        "reason": f"Column '{col}' has {data['percentage']:.1f}% missing values - consider dropping",
                        "impact": "high",
                        "confidence": "high"
                    })
                elif data['percentage'] > 20:
                    priority_actions.append({
                        "action": f"fill_missing_{col.replace(' ', '_')}",
                        "reason": f"Column '{col}' has {data['percentage']:.1f}% missing values - needs imputation",
                        "impact": "medium",
                        "confidence": "high"
                    })
        
        # Analyze duplicates
        if analysis['basic_info']['duplicate_percentage'] > 1:
            priority_actions.append({
                "action": "remove_duplicates",
                "reason": f"Found {analysis['basic_info']['duplicated_rows']} duplicate rows ({analysis['basic_info']['duplicate_percentage']:.1f}%)",
                "impact": "medium",
                "confidence": "high"
            })
        
        # Analyze data quality issues
        for col, col_data in analysis.get('column_analysis', {}).items():
            quality_issues = col_data.get('quality_issues', {})
            
            for issue_type, issue_data in quality_issues.items():
                if isinstance(issue_data, dict) and issue_data.get('severity') == 'high':
                    if issue_type == 'invalid_emails':
                        priority_actions.append({
                            "action": f"fix_email_format_{col.replace(' ', '_')}",
                            "reason": f"Column '{col}' has {issue_data['count']} invalid email addresses",
                            "impact": "high",
                            "confidence": "high"
                        })
                    elif issue_type == 'currency_format':
                        priority_actions.append({
                            "action": f"standardize_currency_{col.replace(' ', '_')}",
                            "reason": f"Column '{col}' has mixed currency formats",
                            "impact": "high",
                            "confidence": "high"
                        })
        
        return {
            "priority_actions": priority_actions,
            "cleaning_strategy": {
                "handle_missing": len([a for a in priority_actions if 'missing' in a['action']]) > 0,
                "missing_strategy": "fill_smart",
                "remove_duplicates": analysis['basic_info']['duplicate_percentage'] > 0,
                "remove_outliers": False,
                "optimize_dtypes": True,
                "standardize_formats": True
            },
            "expected_improvement": f"{min(30, max(10, 100 - analysis['quality_score']))}%",
            "warnings": ["Review data types and formats", "Verify missing data handling strategy"],
            "code_snippets": [
                {
                    "operation": "basic_cleaning",
                    "code": "df = df.dropna().drop_duplicates()",
                    "explanation": "Remove missing values and duplicates"
                }
            ]
        }
    
    # Additional AI methods for other tools
    def generate_feature_suggestions(self, dataset_info: Dict, domain: str, target_variable: str) -> Dict[str, Any]:
        """Generate feature engineering suggestions"""
        # Implementation similar to existing but with Techyvia patterns
        pass
    
    def debug_ml_performance(self, metrics: Dict, model_type: str, problem_type: str) -> Dict[str, Any]:
        """Debug ML model performance"""
        # Implementation for ML debugging
        pass
    
    def translate_sql(self, query: str, source_dialect: str, target_dialect: str) -> Dict[str, Any]:
        """Translate SQL between dialects"""
        # Implementation for SQL translation
        pass
    
    def design_business_metrics(self, business_goal: str, domain: str, available_data: Dict) -> Dict[str, Any]:
        """Design business metrics and KPIs"""
        # Implementation for metrics design
        pass