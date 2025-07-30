import requests
import json
from django.conf import settings
from typing import Dict, Any

class DeepSeekClient:
    def __init__(self):
        # For now, we'll use a fallback strategy since we don't have API keys
        self.api_key = getattr(settings, 'DEEPSEEK_API_KEY', None)
        self.base_url = getattr(settings, 'DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
        if self.api_key:
            self.headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
    
    def generate_cleaning_strategy(self, analysis_summary: Dict) -> Dict[str, Any]:
        """Generate intelligent cleaning strategy"""
        
        # For now, use fallback strategy since we don't have API keys configured
        # In production, this would call the actual AI API
        if not self.api_key:
            return self._get_fallback_strategy(analysis_summary)
        
        prompt = f"""
        You are an expert data scientist. Analyze this data quality report and provide cleaning recommendations.
        
        Data Analysis Summary:
        - Total rows: {analysis_summary['basic_info']['total_rows']}
        - Total columns: {analysis_summary['basic_info']['total_columns']} 
        - Duplicate rows: {analysis_summary['basic_info']['duplicated_rows']} ({analysis_summary['basic_info']['duplicate_percentage']}%)
        - Quality score: {analysis_summary['quality_score']}/100
        
        Missing Data Issues:
        {json.dumps(analysis_summary['missing_data'], indent=2)}
        
        Column Analysis:
        {json.dumps(analysis_summary['column_analysis'], indent=2)}
        
        Provide recommendations in this exact JSON format:
        {{
            "priority_actions": [
                {{"action": "remove_duplicates", "reason": "explanation", "impact": "high/medium/low"}},
                {{"action": "handle_missing_column_name", "strategy": "drop/fill_mean/fill_mode", "reason": "explanation", "impact": "high/medium/low"}}
            ],
            "cleaning_strategy": {{
                "handle_missing": true/false,
                "missing_strategy": "drop_rows/fill_smart",
                "remove_duplicates": true/false,
                "remove_outliers": true/false,
                "optimize_dtypes": true/false
            }},
            "expected_improvement": "percentage improvement in quality score",
            "warnings": ["any potential data loss warnings"]
        }}
        """
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": "You are a data cleaning expert. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.1,
                    "max_tokens": 1000
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_content = result['choices'][0]['message']['content']
                
                # Parse JSON from AI response
                try:
                    return json.loads(ai_content)
                except json.JSONDecodeError:
                    # Fallback if AI doesn't return proper JSON
                    return self._get_fallback_strategy(analysis_summary)
            else:
                return self._get_fallback_strategy(analysis_summary)
                
        except Exception as e:
            print(f"AI API Error: {e}")
            return self._get_fallback_strategy(analysis_summary)
    
    def _get_fallback_strategy(self, analysis: Dict) -> Dict[str, Any]:
        """Fallback cleaning strategy based on data analysis"""
        strategy = {
            "priority_actions": [],
            "cleaning_strategy": {
                "handle_missing": False,
                "missing_strategy": "drop_rows",
                "remove_duplicates": False,
                "remove_outliers": False,
                "optimize_dtypes": True
            },
            "expected_improvement": "5-15%",
            "warnings": []
        }
        
        # Basic rule-based recommendations
        if analysis['basic_info']['duplicate_percentage'] > 1:
            strategy['cleaning_strategy']['remove_duplicates'] = True
            strategy['priority_actions'].append({
                "action": "remove_duplicates",
                "reason": f"Found {analysis['basic_info']['duplicated_rows']} duplicate rows ({analysis['basic_info']['duplicate_percentage']:.1f}%)",
                "impact": "medium"
            })
        
        # Check for high missing data
        high_missing_cols = [col for col, data in analysis['missing_data'].items() if data['percentage'] > 20]
        if high_missing_cols:
            strategy['cleaning_strategy']['handle_missing'] = True
            strategy['cleaning_strategy']['missing_strategy'] = 'fill_smart'
            strategy['priority_actions'].append({
                "action": "handle_missing_data",
                "reason": f"Columns with high missing data: {', '.join(high_missing_cols)}",
                "impact": "high"
            })
        
        # Check for moderate missing data
        moderate_missing_cols = [col for col, data in analysis['missing_data'].items() if 5 < data['percentage'] <= 20]
        if moderate_missing_cols and not high_missing_cols:
            strategy['cleaning_strategy']['handle_missing'] = True
            strategy['cleaning_strategy']['missing_strategy'] = 'fill_smart'
            strategy['priority_actions'].append({
                "action": "handle_missing_data",
                "reason": f"Columns with moderate missing data: {', '.join(moderate_missing_cols)}",
                "impact": "medium"
            })
        
        # Check for outliers
        outlier_cols = []
        for col, col_data in analysis['column_analysis'].items():
            if 'outliers_count' in col_data and col_data['outliers_count'] > 0:
                outlier_pct = col_data['outliers_count'] / analysis['basic_info']['total_rows'] * 100
                if outlier_pct > 5:
                    outlier_cols.append(col)
        
        if outlier_cols:
            strategy['cleaning_strategy']['remove_outliers'] = True
            strategy['priority_actions'].append({
                "action": "remove_outliers",
                "reason": f"High outlier percentage in columns: {', '.join(outlier_cols)}",
                "impact": "medium"
            })
            strategy['warnings'].append("Removing outliers may result in data loss")
        
        # Calculate expected improvement
        improvement_factors = 0
        if strategy['cleaning_strategy']['remove_duplicates']:
            improvement_factors += analysis['basic_info']['duplicate_percentage'] * 0.3
        if strategy['cleaning_strategy']['handle_missing']:
            avg_missing = sum([data['percentage'] for data in analysis['missing_data'].values()]) / len(analysis['missing_data'])
            improvement_factors += avg_missing * 0.5
        if strategy['cleaning_strategy']['remove_outliers']:
            improvement_factors += 5  # Estimated improvement from outlier removal
        
        strategy['expected_improvement'] = f"{min(improvement_factors, 30):.1f}%"
        
        return strategy