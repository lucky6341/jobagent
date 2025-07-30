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
        """Provide intelligent fallback strategy when AI API is not available"""
        
        priority_actions = []
        
        # Check if missing_data has new structure
        missing_data = analysis.get('missing_data', {})
        if 'by_column' in missing_data:
            # New structure with detailed analysis
            for col, data in missing_data['by_column'].items():
                if data['percentage'] > 50:  
                    priority_actions.append({
                        "action": f"drop_column_{col.replace(' ', '_')}",
                        "strategy": "drop",
                        "reason": f"Column '{col}' has {data['percentage']:.1f}% missing values - consider dropping",
                        "impact": "high"
                    })
                elif data['percentage'] > 20:
                    priority_actions.append({
                        "action": f"fill_missing_{col.replace(' ', '_')}",
                        "strategy": "fill",
                        "reason": f"Column '{col}' has {data['percentage']:.1f}% missing values - needs imputation",
                        "impact": "medium"
                    })
                elif data['percentage'] > 0:
                    priority_actions.append({
                        "action": f"fill_missing_{col.replace(' ', '_')}",
                        "strategy": "fill",
                        "reason": f"Column '{col}' has {data['percentage']:.1f}% missing values",
                        "impact": "low"
                    })
        else:
            # Fallback for old structure
            for col, data in missing_data.items():
                if isinstance(data, dict) and 'percentage' in data:
                    if data['percentage'] > 20:
                        priority_actions.append({
                            "action": f"handle_missing_{col}",
                            "strategy": "fill",
                            "reason": f"Column '{col}' has {data['percentage']:.1f}% missing values",
                            "impact": "medium"
                        })
        
        # Duplicate analysis
        if analysis['basic_info']['duplicate_percentage'] > 1:
            priority_actions.append({
                "action": "remove_duplicates",
                "reason": f"Found {analysis['basic_info']['duplicated_rows']} duplicate rows ({analysis['basic_info']['duplicate_percentage']:.1f}%)",
                "impact": "medium"
            })
        
        # Data type and quality issues
        object_columns = 0
        for col, col_data in analysis.get('column_analysis', {}).items():
            if col_data.get('data_type') == 'object':
                object_columns += 1
                
                # Check for specific quality issues
                quality_issues = col_data.get('quality_issues', {})
                
                # Email validation issues
                if 'invalid_emails' in quality_issues and quality_issues['invalid_emails']['count'] > 0:
                    priority_actions.append({
                        "action": f"fix_email_format_{col.replace(' ', '_')}",
                        "reason": f"Column '{col}' has {quality_issues['invalid_emails']['count']} invalid email addresses (e.g., {', '.join(quality_issues['invalid_emails']['examples'][:2])})",
                        "impact": "high"
                    })
                
                # Currency format issues
                if 'currency_format' in quality_issues and (quality_issues['currency_format']['mixed_formats_count'] > 0 or quality_issues['currency_format']['non_numeric_count'] > 0):
                    priority_actions.append({
                        "action": f"standardize_currency_{col.replace(' ', '_')}",
                        "reason": f"Column '{col}' has mixed currency formats and should be converted to numeric values",
                        "impact": "high"
                    })
                
                # Non-numeric age issues
                if 'non_numeric_age' in quality_issues and quality_issues['non_numeric_age']['count'] > 0:
                    priority_actions.append({
                        "action": f"fix_age_format_{col.replace(' ', '_')}",
                        "reason": f"Column '{col}' has {quality_issues['non_numeric_age']['count']} non-numeric age values (e.g., {', '.join(quality_issues['non_numeric_age']['examples'][:2])})",
                        "impact": "high"
                    })
                
                # Date format issues
                if 'date_format' in quality_issues and quality_issues['date_format']['multiple_formats']:
                    formats = quality_issues['date_format']['formats_found']
                    priority_actions.append({
                        "action": f"standardize_date_{col.replace(' ', '_')}",
                        "reason": f"Column '{col}' has multiple date formats: {', '.join(formats)}",
                        "impact": "medium"
                    })
                
                # Whitespace issues
                if 'whitespace_issues' in quality_issues and quality_issues['whitespace_issues']['count'] > 0:
                    priority_actions.append({
                        "action": f"trim_whitespace_{col.replace(' ', '_')}",
                        "reason": f"Column '{col}' has {quality_issues['whitespace_issues']['count']} values with extra whitespace",
                        "impact": "low"
                    })
                
                # Casing issues
                if 'casing_issues' in quality_issues and quality_issues['casing_issues']['count'] > 0:
                    priority_actions.append({
                        "action": f"fix_casing_{col.replace(' ', '_')}",
                        "reason": f"Column '{col}' has {quality_issues['casing_issues']['count']} values with inconsistent capitalization",
                        "impact": "low"
                    })
                
                # Check if this might be a numeric column stored as text
                if 'AGE' in col.upper() or 'AMOUNT' in col.upper() or 'PRICE' in col.upper():
                    if not any(action['action'].startswith('fix_age_format') or action['action'].startswith('standardize_currency') for action in priority_actions):
                        priority_actions.append({
                            "action": f"convert_datatype_{col.replace(' ', '_')}",
                            "reason": f"Column '{col}' appears to contain numeric data but stored as text",
                            "impact": "medium"
                        })
        
        # Data quality issues
        quality_score = analysis.get('quality_score', 100)
        if quality_score < 50:
            priority_actions.append({
                "action": "comprehensive_cleanup",
                "reason": f"Data quality score is {quality_score}/100 - comprehensive cleaning needed",
                "impact": "high"
            })
        
        return {
            "priority_actions": priority_actions,
            "cleaning_strategy": {
                "handle_missing": len([a for a in priority_actions if 'missing' in a['action']]) > 0,
                "missing_strategy": "fill_smart",
                "remove_duplicates": analysis['basic_info']['duplicate_percentage'] > 0,
                "remove_outliers": False,
                "optimize_dtypes": object_columns > 0
            },
            "expected_improvement": f"{min(30, max(10, 100 - quality_score))}%",
            "warnings": ["Review data types and formats", "Verify missing data handling strategy"]
        }
    
    def generate_feature_suggestions(self, dataset_info: Dict, domain: str, target_variable: str) -> Dict[str, Any]:
        """Generate feature engineering suggestions using AI"""
        
        if not self.api_key:
            return self._get_fallback_feature_suggestions(dataset_info, domain, target_variable)
        
        prompt = f"""
        You are an expert feature engineering specialist. Analyze this dataset and provide feature engineering recommendations.
        
        Dataset Information:
        - Columns: {dataset_info.get('columns', [])}
        - Data types: {dataset_info.get('data_types', {})}
        - Domain: {domain}
        - Target variable: {target_variable}
        - Sample data: {dataset_info.get('sample_data', {})}
        
        Provide recommendations in this exact JSON format:
        {{
            "feature_categories": {{
                "mathematical": [
                    {{"name": "feature_name", "formula": "description", "code": "pandas_code", "importance": "high/medium/low"}}
                ],
                "temporal": [
                    {{"name": "feature_name", "formula": "description", "code": "pandas_code", "importance": "high/medium/low"}}
                ],
                "categorical": [
                    {{"name": "feature_name", "formula": "description", "code": "pandas_code", "importance": "high/medium/low"}}
                ],
                "domain_specific": [
                    {{"name": "feature_name", "formula": "description", "code": "pandas_code", "importance": "high/medium/low"}}
                ]
            }},
            "feature_selection_tips": ["tip1", "tip2", "tip3"],
            "domain_insights": ["insight1", "insight2"],
            "performance_impact": "Expected improvement in model performance"
        }}
        """
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": "You are a feature engineering expert. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.2,
                    "max_tokens": 2000
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_content = result['choices'][0]['message']['content']
                
                try:
                    return json.loads(ai_content)
                except json.JSONDecodeError:
                    return self._get_fallback_feature_suggestions(dataset_info, domain, target_variable)
            else:
                return self._get_fallback_feature_suggestions(dataset_info, domain, target_variable)
                
        except Exception as e:
            print(f"AI API Error: {e}")
            return self._get_fallback_feature_suggestions(dataset_info, domain, target_variable)
    
    def _get_fallback_feature_suggestions(self, dataset_info: Dict, domain: str, target_variable: str) -> Dict[str, Any]:
        """Fallback feature suggestions based on dataset analysis"""
        columns = dataset_info.get('columns', [])
        data_types = dataset_info.get('data_types', {})
        
        mathematical_features = []
        temporal_features = []
        categorical_features = []
        domain_features = []
        
        # Generate mathematical features for numeric columns
        numeric_cols = [col for col in columns if 'int' in str(data_types.get(col, '')) or 'float' in str(data_types.get(col, ''))]
        
        if len(numeric_cols) >= 2:
            mathematical_features.extend([
                {
                    "name": f"{numeric_cols[0]}_to_{numeric_cols[1]}_ratio",
                    "formula": f"Ratio of {numeric_cols[0]} to {numeric_cols[1]}",
                    "code": f"df['{numeric_cols[0]}_to_{numeric_cols[1]}_ratio'] = df['{numeric_cols[0]}'] / (df['{numeric_cols[1]}'] + 1e-8)",
                    "importance": "medium"
                },
                {
                    "name": f"{numeric_cols[0]}_{numeric_cols[1]}_product",
                    "formula": f"Product of {numeric_cols[0]} and {numeric_cols[1]}",
                    "code": f"df['{numeric_cols[0]}_{numeric_cols[1]}_product'] = df['{numeric_cols[0]}'] * df['{numeric_cols[1]}']",
                    "importance": "medium"
                }
            ])
        
        for col in numeric_cols[:3]:  # Limit to first 3 numeric columns
            mathematical_features.extend([
                {
                    "name": f"{col}_squared",
                    "formula": f"Square of {col}",
                    "code": f"df['{col}_squared'] = df['{col}'] ** 2",
                    "importance": "low"
                },
                {
                    "name": f"{col}_log",
                    "formula": f"Natural logarithm of {col}",
                    "code": f"df['{col}_log'] = np.log(df['{col}'] + 1)",
                    "importance": "medium"
                }
            ])
        
        # Generate temporal features for date columns
        date_cols = [col for col in columns if 'date' in col.lower() or 'time' in col.lower()]
        for col in date_cols:
            temporal_features.extend([
                {
                    "name": f"{col}_year",
                    "formula": f"Extract year from {col}",
                    "code": f"df['{col}_year'] = pd.to_datetime(df['{col}']).dt.year",
                    "importance": "high"
                },
                {
                    "name": f"{col}_month",
                    "formula": f"Extract month from {col}",
                    "code": f"df['{col}_month'] = pd.to_datetime(df['{col}']).dt.month",
                    "importance": "high"
                },
                {
                    "name": f"{col}_dayofweek",
                    "formula": f"Extract day of week from {col}",
                    "code": f"df['{col}_dayofweek'] = pd.to_datetime(df['{col}']).dt.dayofweek",
                    "importance": "medium"
                }
            ])
        
        # Generate categorical features
        categorical_cols = [col for col in columns if 'object' in str(data_types.get(col, ''))]
        for col in categorical_cols[:2]:  # Limit to first 2 categorical columns
            categorical_features.extend([
                {
                    "name": f"{col}_encoded",
                    "formula": f"Label encoding of {col}",
                    "code": f"from sklearn.preprocessing import LabelEncoder\nle = LabelEncoder()\ndf['{col}_encoded'] = le.fit_transform(df['{col}'])",
                    "importance": "high"
                },
                {
                    "name": f"{col}_frequency",
                    "formula": f"Frequency encoding of {col}",
                    "code": f"freq_map = df['{col}'].value_counts().to_dict()\ndf['{col}_frequency'] = df['{col}'].map(freq_map)",
                    "importance": "medium"
                }
            ])
        
        # Domain-specific features based on domain
        if domain == 'finance':
            domain_features = [
                {
                    "name": "financial_ratio",
                    "formula": "Custom financial ratios based on available metrics",
                    "code": "# Example: df['debt_to_income'] = df['debt'] / df['income']",
                    "importance": "high"
                }
            ]
        elif domain == 'marketing':
            domain_features = [
                {
                    "name": "engagement_score",
                    "formula": "Customer engagement composite score",
                    "code": "# Example: df['engagement'] = df['clicks'] + df['views'] * 0.5",
                    "importance": "high"
                }
            ]
        elif domain == 'healthcare':
            domain_features = [
                {
                    "name": "risk_score",
                    "formula": "Health risk composite score",
                    "code": "# Example: df['risk_score'] = df['age'] * 0.1 + df['bmi'] * 0.05",
                    "importance": "high"
                }
            ]
        
        return {
            "feature_categories": {
                "mathematical": mathematical_features,
                "temporal": temporal_features,
                "categorical": categorical_features,
                "domain_specific": domain_features
            },
            "feature_selection_tips": [
                "Use correlation analysis to remove highly correlated features",
                "Apply feature importance from tree-based models",
                "Consider dimensionality reduction techniques like PCA",
                "Validate features with cross-validation"
            ],
            "domain_insights": [
                f"For {domain} domain, focus on domain-specific metrics",
                "Consider interaction terms between key variables",
                "Apply domain knowledge for feature engineering"
            ],
            "performance_impact": "Expected 5-15% improvement in model performance"
        }
    
    def debug_ml_performance(self, metrics: Dict, model_type: str, problem_type: str) -> Dict[str, Any]:
        """Debug ML model performance issues using AI"""
        
        if not self.api_key:
            return self._get_fallback_ml_debug(metrics, model_type, problem_type)
        
        prompt = f"""
        You are an expert ML performance debugger. Analyze these model metrics and provide debugging recommendations.
        
        Model Information:
        - Model type: {model_type}
        - Problem type: {problem_type}
        - Metrics: {metrics}
        
        Provide recommendations in this exact JSON format:
        {{
            "diagnosis": {{
                "primary_issues": ["issue1", "issue2"],
                "severity": "high/medium/low",
                "confidence": "high/medium/low"
            }},
            "recommendations": [
                {{"category": "data", "action": "specific_action", "rationale": "why", "priority": "high/medium/low"}},
                {{"category": "model", "action": "specific_action", "rationale": "why", "priority": "high/medium/low"}}
            ],
            "code_suggestions": [
                {{"title": "suggestion_title", "code": "python_code", "description": "what_it_does"}}
            ],
            "next_steps": ["step1", "step2", "step3"]
        }}
        """
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": "You are an ML performance debugging expert. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.2,
                    "max_tokens": 2000
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_content = result['choices'][0]['message']['content']
                
                try:
                    return json.loads(ai_content)
                except json.JSONDecodeError:
                    return self._get_fallback_ml_debug(metrics, model_type, problem_type)
            else:
                return self._get_fallback_ml_debug(metrics, model_type, problem_type)
                
        except Exception as e:
            print(f"AI API Error: {e}")
            return self._get_fallback_ml_debug(metrics, model_type, problem_type)
    
    def _get_fallback_ml_debug(self, metrics: Dict, model_type: str, problem_type: str) -> Dict[str, Any]:
        """Fallback ML debugging recommendations"""
        
        issues = []
        recommendations = []
        code_suggestions = []
        
        # Analyze metrics for common issues
        if problem_type == 'classification':
            accuracy = metrics.get('accuracy', 0)
            precision = metrics.get('precision', 0)
            recall = metrics.get('recall', 0)
            
            if accuracy < 0.7:
                issues.append("Low accuracy indicates poor model performance")
                recommendations.append({
                    "category": "model",
                    "action": "Try different algorithms or increase model complexity",
                    "rationale": "Current model may be underfitting",
                    "priority": "high"
                })
            
            if precision < 0.7:
                issues.append("Low precision indicates many false positives")
                recommendations.append({
                    "category": "data",
                    "action": "Review class balance and feature quality",
                    "rationale": "False positives suggest noisy features or class imbalance",
                    "priority": "medium"
                })
            
            if recall < 0.7:
                issues.append("Low recall indicates many false negatives")
                recommendations.append({
                    "category": "model",
                    "action": "Adjust classification threshold or try ensemble methods",
                    "rationale": "Model is too conservative in positive predictions",
                    "priority": "medium"
                })
                
        elif problem_type == 'regression':
            r2_score = metrics.get('r2_score', 0)
            rmse = metrics.get('rmse', float('inf'))
            mae = metrics.get('mae', float('inf'))
            
            if r2_score < 0.5:
                issues.append("Low R² score indicates poor model fit")
                recommendations.append({
                    "category": "model",
                    "action": "Add more features or try non-linear models",
                    "rationale": "Model explains less than 50% of variance",
                    "priority": "high"
                })
            
            if mae > rmse * 0.8:
                issues.append("High MAE relative to RMSE suggests outliers")
                recommendations.append({
                    "category": "data",
                    "action": "Remove outliers or use robust regression",
                    "rationale": "Outliers are affecting model performance",
                    "priority": "medium"
                })
        
        # Add code suggestions based on model type
        if model_type == 'tree':
            code_suggestions.extend([
                {
                    "title": "Hyperparameter Tuning",
                    "code": "from sklearn.model_selection import GridSearchCV\nparam_grid = {'max_depth': [3, 5, 10], 'min_samples_split': [2, 5, 10]}\ngrid_search = GridSearchCV(model, param_grid, cv=5)\ngrid_search.fit(X_train, y_train)",
                    "description": "Optimize tree-based model parameters"
                },
                {
                    "title": "Feature Importance Analysis",
                    "code": "import matplotlib.pyplot as plt\nfeature_importance = model.feature_importances_\nsorted_idx = feature_importance.argsort()\nplt.barh(X.columns[sorted_idx], feature_importance[sorted_idx])\nplt.show()",
                    "description": "Analyze which features contribute most to predictions"
                }
            ])
        elif model_type == 'linear':
            code_suggestions.extend([
                {
                    "title": "Regularization",
                    "code": "from sklearn.linear_model import Ridge, Lasso\nridge = Ridge(alpha=1.0)\nlasso = Lasso(alpha=1.0)\n# Compare performance with cross-validation",
                    "description": "Add regularization to prevent overfitting"
                },
                {
                    "title": "Feature Scaling",
                    "code": "from sklearn.preprocessing import StandardScaler\nscaler = StandardScaler()\nX_scaled = scaler.fit_transform(X_train)\n# Use scaled features for linear models",
                    "description": "Scale features for better linear model performance"
                }
            ])
        
        return {
            "diagnosis": {
                "primary_issues": issues[:3],  # Top 3 issues
                "severity": "high" if len(issues) > 2 else "medium",
                "confidence": "medium"
            },
            "recommendations": recommendations,
            "code_suggestions": code_suggestions,
            "next_steps": [
                "Analyze feature distributions and correlations",
                "Try different algorithms and compare performance",
                "Validate results with cross-validation",
                "Consider ensemble methods for better performance"
            ]
        }
    
    def translate_sql(self, query: str, source_dialect: str, target_dialect: str) -> Dict[str, Any]:
        """Translate SQL between different database dialects using AI"""
        
        if not self.api_key:
            return self._get_fallback_sql_translation(query, source_dialect, target_dialect)
        
        prompt = f"""
        You are an expert SQL translator. Translate this SQL query from {source_dialect} to {target_dialect}.
        
        Source Query ({source_dialect}):
        {query}
        
        Target Dialect: {target_dialect}
        
        Provide the translation in this exact JSON format:
        {{
            "translated_query": "translated_sql_here",
            "changes_made": ["change1", "change2"],
            "compatibility_notes": ["note1", "note2"],
            "potential_issues": ["issue1", "issue2"]
        }}
        """
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": "You are a SQL translation expert. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.1,
                    "max_tokens": 1500
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_content = result['choices'][0]['message']['content']
                
                try:
                    return json.loads(ai_content)
                except json.JSONDecodeError:
                    return self._get_fallback_sql_translation(query, source_dialect, target_dialect)
            else:
                return self._get_fallback_sql_translation(query, source_dialect, target_dialect)
                
        except Exception as e:
            print(f"AI API Error: {e}")
            return self._get_fallback_sql_translation(query, source_dialect, target_dialect)
    
    def _get_fallback_sql_translation(self, query: str, source_dialect: str, target_dialect: str) -> Dict[str, Any]:
        """Fallback SQL translation with basic dialect differences"""
        
        translated_query = query
        changes_made = []
        
        # Basic translation rules
        if source_dialect == 'mysql' and target_dialect == 'postgresql':
            # MySQL to PostgreSQL
            if 'LIMIT' in query and 'OFFSET' not in query:
                translated_query = translated_query.replace('LIMIT', 'LIMIT')
                changes_made.append("MySQL LIMIT syntax compatible with PostgreSQL")
            
            if '`' in query:
                translated_query = translated_query.replace('`', '"')
                changes_made.append("Changed MySQL backticks to PostgreSQL double quotes")
                
        elif source_dialect == 'postgresql' and target_dialect == 'mysql':
            # PostgreSQL to MySQL
            if '"' in query:
                translated_query = translated_query.replace('"', '`')
                changes_made.append("Changed PostgreSQL double quotes to MySQL backticks")
                
        elif source_dialect == 'sqlite' and target_dialect in ['mysql', 'postgresql']:
            # SQLite to others
            changes_made.append("SQLite syntax is generally compatible")
            
        return {
            "translated_query": translated_query,
            "changes_made": changes_made if changes_made else ["No major changes needed - basic compatibility"],
            "compatibility_notes": [
                f"Translation from {source_dialect} to {target_dialect}",
                "Please test the query in your target environment",
                "Some functions may have different names between dialects"
            ],
            "potential_issues": [
                "Data type differences between databases",
                "Function name variations",
                "Specific syntax features may not be supported"
            ]
        }
    
    def design_business_metrics(self, business_goal: str, domain: str, available_data: Dict) -> Dict[str, Any]:
        """Design business metrics and KPIs using AI"""
        
        if not self.api_key:
            return self._get_fallback_metrics_design(business_goal, domain, available_data)
        
        prompt = f"""
        You are an expert business analyst and metrics designer. Create KPIs and SQL queries for this business goal.
        
        Business Information:
        - Goal: {business_goal}
        - Domain: {domain}
        - Available data: {available_data}
        
        Provide recommendations in this exact JSON format:
        {{
            "primary_metrics": [
                {{"name": "metric_name", "formula": "calculation", "sql": "SELECT query", "importance": "high/medium/low"}}
            ],
            "secondary_metrics": [
                {{"name": "metric_name", "formula": "calculation", "sql": "SELECT query", "importance": "high/medium/low"}}
            ],
            "dashboard_suggestions": [
                {{"chart_type": "line/bar/pie", "metric": "metric_name", "description": "what_it_shows"}}
            ],
            "business_insights": ["insight1", "insight2"]
        }}
        """
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": "You are a business metrics design expert. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.2,
                    "max_tokens": 2000
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_content = result['choices'][0]['message']['content']
                
                try:
                    return json.loads(ai_content)
                except json.JSONDecodeError:
                    return self._get_fallback_metrics_design(business_goal, domain, available_data)
            else:
                return self._get_fallback_metrics_design(business_goal, domain, available_data)
                
        except Exception as e:
            print(f"AI API Error: {e}")
            return self._get_fallback_metrics_design(business_goal, domain, available_data)
    
    def _get_fallback_metrics_design(self, business_goal: str, domain: str, available_data: Dict) -> Dict[str, Any]:
        """Fallback business metrics design"""
        
        tables = available_data.get('tables', [])
        columns = available_data.get('columns', {})
        
        primary_metrics = []
        secondary_metrics = []
        dashboard_suggestions = []
        
        # Common business metrics by domain
        if domain == 'ecommerce':
            primary_metrics = [
                {
                    "name": "Revenue",
                    "formula": "Sum of all order values",
                    "sql": "SELECT SUM(order_value) as total_revenue FROM orders WHERE date >= CURRENT_DATE - INTERVAL 30 DAY",
                    "importance": "high"
                },
                {
                    "name": "Conversion Rate",
                    "formula": "(Orders / Visitors) * 100",
                    "sql": "SELECT (COUNT(DISTINCT order_id) * 100.0 / COUNT(DISTINCT visitor_id)) as conversion_rate FROM sessions",
                    "importance": "high"
                }
            ]
            secondary_metrics = [
                {
                    "name": "Average Order Value",
                    "formula": "Total Revenue / Number of Orders",
                    "sql": "SELECT AVG(order_value) as aov FROM orders",
                    "importance": "medium"
                }
            ]
            dashboard_suggestions = [
                {"chart_type": "line", "metric": "Revenue", "description": "Revenue trend over time"},
                {"chart_type": "bar", "metric": "Conversion Rate", "description": "Conversion by traffic source"}
            ]
            
        elif domain == 'saas':
            primary_metrics = [
                {
                    "name": "Monthly Recurring Revenue",
                    "formula": "Sum of monthly subscription values",
                    "sql": "SELECT SUM(monthly_value) as mrr FROM subscriptions WHERE status = 'active'",
                    "importance": "high"
                },
                {
                    "name": "Churn Rate",
                    "formula": "(Cancelled users / Total users) * 100",
                    "sql": "SELECT (COUNT(*) * 100.0 / (SELECT COUNT(*) FROM users)) as churn_rate FROM users WHERE cancelled_date >= CURRENT_DATE - INTERVAL 30 DAY",
                    "importance": "high"
                }
            ]
            
        elif domain == 'marketing':
            primary_metrics = [
                {
                    "name": "Customer Acquisition Cost",
                    "formula": "Marketing spend / New customers",
                    "sql": "SELECT (SUM(marketing_spend) / COUNT(DISTINCT customer_id)) as cac FROM campaigns",
                    "importance": "high"
                },
                {
                    "name": "Return on Ad Spend",
                    "formula": "(Revenue / Ad spend) * 100",
                    "sql": "SELECT (SUM(revenue) * 100.0 / SUM(ad_spend)) as roas FROM campaigns",
                    "importance": "high"
                }
            ]
            
        # Default metrics if no specific domain match
        if not primary_metrics:
            primary_metrics = [
                {
                    "name": "Growth Rate",
                    "formula": "Period over period growth percentage",
                    "sql": "SELECT ((current_value - previous_value) * 100.0 / previous_value) as growth_rate FROM metrics",
                    "importance": "high"
                }
            ]
            
        return {
            "primary_metrics": primary_metrics,
            "secondary_metrics": secondary_metrics,
            "dashboard_suggestions": dashboard_suggestions if dashboard_suggestions else [
                {"chart_type": "line", "metric": "Primary KPI", "description": "Trend analysis over time"}
            ],
            "business_insights": [
                f"Focus on metrics that directly relate to your {business_goal}",
                f"In {domain} domain, track both leading and lagging indicators",
                "Set up automated alerts for metric thresholds",
                "Review and adjust metrics based on business changes"
            ]
        }