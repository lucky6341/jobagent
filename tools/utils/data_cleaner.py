import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, List
import json
import io
import chardet

class DataCleaner:
    def __init__(self, file_path: str = None, df: pd.DataFrame = None):
        self.file_path = file_path
        self.df = df
        self.original_shape = None
        self.cleaning_steps = []
        
    def load_data(self) -> bool:
        """Load data from file with encoding detection and robust parsing"""
        try:
            if self.file_path.lower().endswith('.csv'):
                # Detect encoding for CSV files
                encoding = self._detect_encoding(self.file_path)
                
                # Try multiple parsing strategies for messy CSV files
                parsing_strategies = [
                    # Strategy 1: Standard parsing
                    {'encoding': encoding},
                    # Strategy 2: Skip bad lines and handle errors
                    {'encoding': encoding, 'on_bad_lines': 'skip', 'skipinitialspace': True},
                    # Strategy 3: More flexible parsing
                    {'encoding': encoding, 'on_bad_lines': 'skip', 'skipinitialspace': True, 'quoting': 1},
                    # Strategy 4: Handle irregular whitespace
                    {'encoding': encoding, 'sep': ',', 'skipinitialspace': True, 'skip_blank_lines': True}
                ]
                
                # Try fallback encodings if primary fails
                fallback_encodings = ['latin-1', 'iso-8859-1', 'cp1252', 'utf-8-sig']
                
                success = False
                for strategy in parsing_strategies:
                    try:
                        self.df = pd.read_csv(self.file_path, **strategy)
                        print(f"Successfully loaded with strategy: {strategy}")
                        success = True
                        break
                    except (UnicodeDecodeError, pd.errors.EmptyDataError):
                        continue
                    except Exception as e:
                        print(f"Strategy {strategy} failed: {e}")
                        continue
                
                # If all strategies failed, try fallback encodings
                if not success:
                    for fallback_encoding in fallback_encodings:
                        for strategy in parsing_strategies:
                            try:
                                strategy_with_encoding = strategy.copy()
                                strategy_with_encoding['encoding'] = fallback_encoding
                                self.df = pd.read_csv(self.file_path, **strategy_with_encoding)
                                print(f"Successfully loaded with {fallback_encoding} encoding and strategy: {strategy}")
                                success = True
                                break
                            except Exception:
                                continue
                        if success:
                            break
                
                if not success:
                    raise Exception("Could not parse CSV file with any strategy")
                        
            elif self.file_path.lower().endswith(('.xlsx', '.xls')):
                self.df = pd.read_excel(self.file_path)
            elif self.file_path.lower().endswith('.json'):
                self.df = pd.read_json(self.file_path)
            else:
                return False
            
            # Post-processing cleanup for messy data
            self._clean_loaded_data()
            
            self.original_shape = self.df.shape
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def _detect_encoding(self, file_path: str) -> str:
        """Detect file encoding using chardet"""
        try:
            with open(file_path, 'rb') as file:
                # Read first 10KB for encoding detection
                raw_data = file.read(10000)
                result = chardet.detect(raw_data)
                encoding = result.get('encoding', 'utf-8')
                confidence = result.get('confidence', 0)
                
                # Use utf-8 if confidence is too low
                if confidence < 0.7:
                    encoding = 'utf-8'
                    
                print(f"Detected encoding: {encoding} (confidence: {confidence})")
                return encoding
        except Exception as e:
            print(f"Encoding detection failed: {e}")
            return 'utf-8'
    
    def _clean_loaded_data(self):
        """Clean up messy data after loading but preserve missing data for analysis"""
        if self.df is None:
            return
        
        # Strip whitespace from column names first
        self.df.columns = self.df.columns.str.strip()
        
        # Strip whitespace from string columns but preserve empty/null indicators for analysis
        for col in self.df.columns:
            if self.df[col].dtype == 'object':
                # Convert to string and strip whitespace, but keep track of original nulls
                self.df[col] = self.df[col].astype(str).str.strip()
                # Mark common null representations as proper NaN for analysis
                null_values = ['NULL', 'null', 'None', 'none', 'N/A', 'n/a', 'NA', 'na', '', 'nan']
                self.df[col] = self.df[col].replace(null_values, pd.NA)
        
        # Remove completely empty rows (all NaN)
        self.df = self.df.dropna(how='all')
        
        print(f"Data cleaned: {self.df.shape[0]} rows, {self.df.shape[1]} columns")
    
    def analyze_data_quality(self) -> Dict[str, Any]:
        """Comprehensive data quality analysis"""
        if self.df is None:
            return {}
        
        analysis = {
            'basic_info': {
                'total_rows': int(len(self.df)),
                'total_columns': int(len(self.df.columns)),
                'memory_usage_mb': float(round(self.df.memory_usage(deep=True).sum() / 1024 / 1024, 2)),
                'duplicated_rows': int(self.df.duplicated().sum()),
                'duplicate_percentage': float(round(self.df.duplicated().sum() / len(self.df) * 100, 2))
            },
            'missing_data': {},
            'data_types': {},
            'column_analysis': {},
            'quality_score': 0
        }
        
        # Missing data analysis with more detail
        missing_counts = self.df.isnull().sum()
        missing_percentages = (missing_counts / len(self.df) * 100).round(2)
        
        total_missing_cells = missing_counts.sum()
        total_cells = len(self.df) * len(self.df.columns)
        overall_missing_pct = (total_missing_cells / total_cells * 100).round(2)
        
        analysis['missing_data'] = {
            'summary': {
                'total_missing_cells': int(total_missing_cells),
                'total_cells': int(total_cells),
                'overall_missing_percentage': float(overall_missing_pct),
                'columns_with_missing': int((missing_counts > 0).sum()),
                'completely_empty_columns': int((missing_counts == len(self.df)).sum())
            },
            'by_column': {}
        }
        
        for col in self.df.columns:
            analysis['missing_data']['by_column'][col] = {
                'count': int(missing_counts[col]),
                'percentage': float(missing_percentages[col]),
                'severity': 'high' if missing_percentages[col] > 50 else 'medium' if missing_percentages[col] > 20 else 'low'
            }
        
        # Data types
        analysis['data_types'] = {col: str(dtype) for col, dtype in self.df.dtypes.items()}
        
        # Column-wise analysis
        for col in self.df.columns:
            col_analysis = {
                'unique_values': int(self.df[col].nunique()),
                'unique_percentage': float(round(self.df[col].nunique() / len(self.df) * 100, 2)),
                'most_frequent': str(self.df[col].mode().iloc[0]) if not self.df[col].mode().empty else None,
                'data_type': str(self.df[col].dtype)
            }
            
            # Numeric column analysis
            if pd.api.types.is_numeric_dtype(self.df[col]):
                try:
                    mean_val = self.df[col].mean()
                    std_val = self.df[col].std()
                    min_val = self.df[col].min()
                    max_val = self.df[col].max()
                    
                    # Safe outlier count using column reference
                    outliers_count = 0
                    try:
                        outliers_count = self._count_outliers_iqr(self.df[col])
                    except Exception as e:
                        print(f"Error counting outliers for {col}: {e}")
                    
                    col_analysis.update({
                        'mean': float(mean_val) if pd.notna(mean_val) else None,
                        'std': float(std_val) if pd.notna(std_val) else None,
                        'min': float(min_val) if pd.notna(min_val) else None,
                        'max': float(max_val) if pd.notna(max_val) else None,
                        'outliers_count': outliers_count,
                        'zero_values': int((self.df[col] == 0).sum())
                    })
                except Exception as e:
                    print(f"Error analyzing numeric column {col}: {e}")
                    col_analysis.update({
                        'mean': None,
                        'std': None,
                        'min': None,
                        'max': None,
                        'outliers_count': 0,
                        'zero_values': 0
                    })
            
            # String column analysis with enhanced data quality checks
            elif pd.api.types.is_string_dtype(self.df[col]) or self.df[col].dtype == 'object':
                try:
                    # Basic string stats
                    non_null_series = self.df[col].dropna().astype(str)
                    avg_length = non_null_series.str.len().mean()
                    
                    # Advanced data quality checks
                    quality_issues = self._analyze_string_quality(col, non_null_series)
                    
                    col_analysis.update({
                        'avg_length': float(avg_length) if pd.notna(avg_length) else None,
                        'empty_strings': int((self.df[col] == '').sum()),
                        'potential_categories': bool(self.df[col].nunique() < len(self.df) * 0.5),
                        'quality_issues': quality_issues
                    })
                except Exception as e:
                    print(f"Error analyzing string column {col}: {e}")
                    col_analysis.update({
                        'avg_length': None,
                        'empty_strings': 0,
                        'potential_categories': False,
                        'quality_issues': {}
                    })
            
            analysis['column_analysis'][col] = col_analysis
        
        # Calculate overall quality score
        analysis['quality_score'] = self._calculate_quality_score(analysis)
        
        return analysis
    
    def _count_outliers_iqr(self, series: pd.Series) -> int:
        """Count outliers using IQR method"""
        try:
            if not pd.api.types.is_numeric_dtype(series) or series.isna().all():
                return 0
            
            # Convert to numeric, coercing errors to NaN
            numeric_series = pd.to_numeric(series, errors='coerce').dropna()
            
            if len(numeric_series) < 4:  # Need at least 4 points for quartiles
                return 0
            
            Q1 = numeric_series.quantile(0.25)
            Q3 = numeric_series.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = numeric_series[(numeric_series < lower_bound) | (numeric_series > upper_bound)]
            return len(outliers)
        except Exception as e:
            print(f"Error in outlier detection: {e}")
            return 0
    
    def _calculate_quality_score(self, analysis: Dict) -> float:
        """Calculate overall data quality score (0-100)"""
        score = 100.0
        
        # Penalize missing data heavily
        if 'by_column' in analysis['missing_data']:
            total_missing_pct = sum([col['percentage'] for col in analysis['missing_data']['by_column'].values()]) / len(analysis['missing_data']['by_column'])
        else:
            total_missing_pct = analysis['missing_data']['summary']['overall_missing_percentage'] if 'summary' in analysis['missing_data'] else 0
        score -= total_missing_pct * 1.5  # Increase penalty
        
        # Penalize duplicates
        score -= analysis['basic_info']['duplicate_percentage'] * 2.0  # Increase penalty
        
        # Penalize data inconsistencies and quality issues
        inconsistency_penalty = 0
        for col, col_data in analysis['column_analysis'].items():
            # Check for mixed data types (numeric values stored as strings)
            if col_data['data_type'] == 'object':
                inconsistency_penalty += 5
            
            # Penalize specific quality issues
            if 'quality_issues' in col_data:
                issues = col_data['quality_issues']
                for issue_type, issue_data in issues.items():
                    if isinstance(issue_data, dict) and issue_data.get('severity') == 'high':
                        inconsistency_penalty += 10
                    elif isinstance(issue_data, dict) and issue_data.get('severity') == 'medium':
                        inconsistency_penalty += 5
        
        score -= inconsistency_penalty
        
        # Penalize columns with too many outliers
        outlier_penalty = 0
        numeric_cols = 0
        for col_data in analysis['column_analysis'].values():
            if 'outliers_count' in col_data:
                numeric_cols += 1
                outlier_pct = col_data['outliers_count'] / analysis['basic_info']['total_rows'] * 100
                if outlier_pct > 5:  # More than 5% outliers
                    outlier_penalty += outlier_pct * 0.1
        
        if numeric_cols > 0:
            score -= outlier_penalty / numeric_cols
        
        return float(max(0, round(score, 1)))
    
    def _analyze_string_quality(self, col_name: str, series: pd.Series) -> Dict[str, Any]:
        """Analyze string column for specific data quality issues"""
        issues = {}
        
        # Email validation
        if 'email' in col_name.lower():
            invalid_emails = []
            for email in series:
                if not self._is_valid_email(str(email)):
                    invalid_emails.append(str(email))
            issues['invalid_emails'] = {
                'count': len(invalid_emails),
                'examples': invalid_emails[:3],
                'severity': 'high' if len(invalid_emails) > 0 else 'none'
            }
        
        # Currency/amount validation
        if any(keyword in col_name.lower() for keyword in ['amount', 'price', 'cost', 'value', '$']):
            mixed_formats = []
            non_numeric = []
            for value in series:
                value_str = str(value)
                if any(char in value_str for char in ['$', 'USD', '€', '£']):
                    # Extract numeric part
                    import re
                    numeric_part = re.sub(r'[^\d.]', '', value_str)
                    if not numeric_part or not self._is_numeric(numeric_part):
                        non_numeric.append(value_str)
                    else:
                        mixed_formats.append(value_str)
            
            issues['currency_format'] = {
                'mixed_formats_count': len(mixed_formats),
                'non_numeric_count': len(non_numeric),
                'examples': mixed_formats[:3] + non_numeric[:3],
                'severity': 'high' if (len(mixed_formats) + len(non_numeric)) > 0 else 'none'
            }
        
        # Age validation
        if 'age' in col_name.lower():
            non_numeric_ages = []
            for age in series:
                if not self._is_numeric(str(age)):
                    non_numeric_ages.append(str(age))
            issues['non_numeric_age'] = {
                'count': len(non_numeric_ages),
                'examples': non_numeric_ages[:3],
                'severity': 'high' if len(non_numeric_ages) > 0 else 'none'
            }
        
        # Date format validation
        if any(keyword in col_name.lower() for keyword in ['date', 'time', 'joined', 'created']):
            date_formats = []
            invalid_dates = []
            for date_val in series:
                date_str = str(date_val)
                format_detected = self._detect_date_format(date_str)
                if format_detected:
                    date_formats.append(format_detected)
                else:
                    invalid_dates.append(date_str)
            
            unique_formats = list(set(date_formats))
            issues['date_format'] = {
                'multiple_formats': len(unique_formats) > 1,
                'formats_found': unique_formats,
                'invalid_dates': invalid_dates[:3],
                'severity': 'medium' if len(unique_formats) > 1 else 'low'
            }
        
        # General text quality issues
        whitespace_issues = []
        casing_issues = []
        
        for value in series:
            value_str = str(value)
            # Check for irregular whitespace
            if value_str != value_str.strip() or '  ' in value_str:
                whitespace_issues.append(value_str)
            
            # Check for inconsistent casing (assuming proper names/places)
            if any(keyword in col_name.lower() for keyword in ['name', 'city', 'country', 'state']):
                if value_str.lower() == value_str or value_str.upper() == value_str:
                    if len(value_str) > 3:  # Ignore short abbreviations
                        casing_issues.append(value_str)
        
        if whitespace_issues:
            issues['whitespace_issues'] = {
                'count': len(whitespace_issues),
                'examples': whitespace_issues[:3],
                'severity': 'medium'
            }
        
        if casing_issues:
            issues['casing_issues'] = {
                'count': len(casing_issues),
                'examples': casing_issues[:3],
                'severity': 'low'
            }
        
        return issues
    
    def _is_valid_email(self, email: str) -> bool:
        """Basic email validation"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _is_numeric(self, value: str) -> bool:
        """Check if string represents a number"""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def _detect_date_format(self, date_str: str) -> str:
        """Detect date format pattern"""
        import re
        
        # Common date patterns
        patterns = {
            r'^\d{4}-\d{2}-\d{2}$': 'YYYY-MM-DD',
            r'^\d{2}-\d{2}-\d{4}$': 'DD-MM-YYYY',
            r'^\d{2}/\d{2}/\d{4}$': 'MM/DD/YYYY',
            r'^\d{4}/\d{2}/\d{2}$': 'YYYY/MM/DD',
            r'^\d{2}\.\d{2}\.\d{4}$': 'DD.MM.YYYY',
            r'^\d{4}\.\d{2}\.\d{2}$': 'YYYY.MM.DD'
        }
        
        for pattern, format_name in patterns.items():
            if re.match(pattern, date_str):
                return format_name
        
        return None
    
    def get_cleaning_recommendations(self, analysis: Dict) -> Dict[str, Any]:
        """Get AI-powered cleaning recommendations"""
        recommendations = {
            'priority_issues': [],
            'recommended_actions': {},
            'estimated_impact': {}
        }
        
        # Missing data recommendations
        for col, data in analysis['missing_data'].items():
            if data['percentage'] > 50:
                recommendations['priority_issues'].append(f"Column '{col}' has {data['percentage']:.1f}% missing values - consider dropping")
                recommendations['recommended_actions'][col] = 'drop_column'
            elif data['percentage'] > 20:
                recommendations['priority_issues'].append(f"Column '{col}' has {data['percentage']:.1f}% missing values - needs imputation")
                col_type = analysis['data_types'][col]
                if 'int' in col_type or 'float' in col_type:
                    recommendations['recommended_actions'][col] = 'fill_median'
                else:
                    recommendations['recommended_actions'][col] = 'fill_mode'
        
        # Duplicate recommendations
        if analysis['basic_info']['duplicate_percentage'] > 1:
            recommendations['priority_issues'].append(f"{analysis['basic_info']['duplicated_rows']} duplicate rows found")
            recommendations['recommended_actions']['duplicates'] = 'remove'
        
        # Outlier recommendations
        for col, col_data in analysis['column_analysis'].items():
            if 'outliers_count' in col_data and col_data['outliers_count'] > 0:
                outlier_pct = col_data['outliers_count'] / analysis['basic_info']['total_rows'] * 100
                if outlier_pct > 5:
                    recommendations['priority_issues'].append(f"Column '{col}' has {outlier_pct:.1f}% outliers")
                    recommendations['recommended_actions'][f"{col}_outliers"] = 'remove_iqr'
        
        return recommendations
    
    def clean_data(self, cleaning_options: Dict[str, Any]) -> Tuple[pd.DataFrame, str, List[str]]:
        """Apply cleaning operations and generate Python code"""
        if self.df is None:
            return None, "", []
        
        cleaned_df = self.df.copy()
        code_lines = [
            "import pandas as pd",
            "import numpy as np",
            "",
            "# Load your data",
            "df = pd.read_csv('your_file.csv')  # Adjust based on your file type",
            ""
        ]
        
        cleaning_summary = []
        
        # Handle missing values
        if cleaning_options.get('handle_missing', False):
            missing_strategy = cleaning_options.get('missing_strategy', 'drop_rows')
            
            if missing_strategy == 'drop_rows':
                before_rows = len(cleaned_df)
                cleaned_df = cleaned_df.dropna()
                after_rows = len(cleaned_df)
                rows_removed = before_rows - after_rows
                
                if rows_removed > 0:
                    code_lines.extend([
                        "# Remove rows with missing values",
                        "df = df.dropna()",
                        ""
                    ])
                    cleaning_summary.append(f"Removed {rows_removed} rows with missing values")
            
            elif missing_strategy == 'fill_smart':
                for col in cleaned_df.columns:
                    if cleaned_df[col].isnull().any():
                        if pd.api.types.is_numeric_dtype(cleaned_df[col]):
                            fill_value = cleaned_df[col].median()
                            cleaned_df.loc[:, col] = cleaned_df[col].fillna(fill_value)
                            code_lines.extend([
                                f"# Fill missing values in '{col}' with median",
                                f"df['{col}'].fillna(df['{col}'].median(), inplace=True)",
                                ""
                            ])
                        else:
                            fill_value = cleaned_df[col].mode().iloc[0] if not cleaned_df[col].mode().empty else 'Unknown'
                            cleaned_df.loc[:, col] = cleaned_df[col].fillna(fill_value)
                            code_lines.extend([
                                f"# Fill missing values in '{col}' with mode",
                                f"df['{col}'].fillna(df['{col}'].mode().iloc[0], inplace=True)",
                                ""
                            ])
                        
                        missing_count = self.df[col].isnull().sum()
                        cleaning_summary.append(f"Filled {missing_count} missing values in '{col}'")
        
        # Handle duplicates
        if cleaning_options.get('remove_duplicates', False):
            before_rows = len(cleaned_df)
            cleaned_df = cleaned_df.drop_duplicates()
            after_rows = len(cleaned_df)
            duplicates_removed = before_rows - after_rows
            
            if duplicates_removed > 0:
                code_lines.extend([
                    "# Remove duplicate rows",
                    "df = df.drop_duplicates()",
                    ""
                ])
                cleaning_summary.append(f"Removed {duplicates_removed} duplicate rows")
        
        # Handle outliers
        if cleaning_options.get('remove_outliers', False):
            numeric_cols = cleaned_df.select_dtypes(include=[np.number]).columns
            total_outliers_removed = 0
            
            for col in numeric_cols:
                before_rows = len(cleaned_df)
                Q1 = cleaned_df[col].quantile(0.25)
                Q3 = cleaned_df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                cleaned_df = cleaned_df[(cleaned_df[col] >= lower_bound) & (cleaned_df[col] <= upper_bound)]
                after_rows = len(cleaned_df)
                outliers_removed = before_rows - after_rows
                
                if outliers_removed > 0:
                    total_outliers_removed += outliers_removed
                    code_lines.extend([
                        f"# Remove outliers from '{col}' using IQR method",
                        f"Q1 = df['{col}'].quantile(0.25)",
                        f"Q3 = df['{col}'].quantile(0.75)",
                        f"IQR = Q3 - Q1",
                        f"lower_bound = Q1 - 1.5 * IQR",
                        f"upper_bound = Q3 + 1.5 * IQR",
                        f"df = df[(df['{col}'] >= lower_bound) & (df['{col}'] <= upper_bound)]",
                        ""
                    ])
            
            if total_outliers_removed > 0:
                cleaning_summary.append(f"Removed {total_outliers_removed} outlier rows")
        
        # Data type optimization
        if cleaning_options.get('optimize_dtypes', False):
            original_memory = cleaned_df.memory_usage(deep=True).sum()
            
            for col in cleaned_df.columns:
                if pd.api.types.is_integer_dtype(cleaned_df[col]):
                    if cleaned_df[col].min() >= 0:
                        if cleaned_df[col].max() <= 255:
                            cleaned_df[col] = cleaned_df[col].astype('uint8')
                            code_lines.append(f"df['{col}'] = df['{col}'].astype('uint8')")
                        elif cleaned_df[col].max() <= 65535:
                            cleaned_df[col] = cleaned_df[col].astype('uint16')
                            code_lines.append(f"df['{col}'] = df['{col}'].astype('uint16')")
                        elif cleaned_df[col].max() <= 4294967295:
                            cleaned_df[col] = cleaned_df[col].astype('uint32')
                            code_lines.append(f"df['{col}'] = df['{col}'].astype('uint32')")
                    else:
                        if cleaned_df[col].min() >= -128 and cleaned_df[col].max() <= 127:
                            cleaned_df[col] = cleaned_df[col].astype('int8')
                            code_lines.append(f"df['{col}'] = df['{col}'].astype('int8')")
                        elif cleaned_df[col].min() >= -32768 and cleaned_df[col].max() <= 32767:
                            cleaned_df[col] = cleaned_df[col].astype('int16')
                            code_lines.append(f"df['{col}'] = df['{col}'].astype('int16')")
            
            new_memory = cleaned_df.memory_usage(deep=True).sum()
            memory_saved = original_memory - new_memory
            if memory_saved > 0:
                cleaning_summary.append(f"Optimized data types, saved {memory_saved / 1024 / 1024:.2f} MB")
                code_lines.append("")
        
        # Add final export code
        code_lines.extend([
            "# Export cleaned data",
            "df.to_csv('cleaned_data.csv', index=False)",
            "",
            "print(f'Cleaning completed!')",
            f"print(f'Original shape: {self.original_shape}')",
            "print(f'Cleaned shape: {df.shape}')",
        ])
        
        return cleaned_df, '\n'.join(code_lines), cleaning_summary
    
    def apply_individual_fix(self, fix_action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a single data quality fix"""
        if self.df is None:
            return {'success': False, 'message': 'No data loaded'}
        
        try:
            result_df = self.df.copy()
            affected_rows = 0
            message = ""
            
            if fix_action.startswith('fill_missing') or fix_action.startswith('impute'):
                # Handle missing data imputation
                # Extract column name from action (e.g., "fill_missing_Stock" -> "Stock")
                parts = fix_action.split('_')
                if len(parts) >= 3:
                    col_name = '_'.join(parts[2:])  # Handle column names with underscores
                else:
                    col_name = parameters.get('column', 'unknown')
                
                if col_name in result_df.columns:
                    original_missing = result_df[col_name].isna().sum()
                    
                    # Smart imputation based on data type
                    if result_df[col_name].dtype in ['int64', 'float64']:
                        # Numeric: use median
                        fill_value = result_df[col_name].median()
                        result_df[col_name] = result_df[col_name].fillna(fill_value)
                        affected_rows = original_missing
                        message = f"Filled {affected_rows} missing values in '{col_name}' with median ({fill_value:.2f})"
                    else:
                        # Categorical: use mode or 'Unknown'
                        mode_value = result_df[col_name].mode()
                        fill_value = mode_value.iloc[0] if len(mode_value) > 0 else 'Unknown'
                        result_df[col_name] = result_df[col_name].fillna(fill_value)
                        affected_rows = original_missing
                        message = f"Filled {affected_rows} missing values in '{col_name}' with '{fill_value}'"
                else:
                    return {'success': False, 'message': f'Column {col_name} not found'}
                    
            elif fix_action.startswith('fix_email_format'):
                # Fix email formatting issues
                col_name = parameters.get('column', 'email')
                if col_name in result_df.columns:
                    # Fix double @ symbols
                    mask1 = result_df[col_name].str.contains('@@', na=False)
                    result_df.loc[mask1, col_name] = result_df.loc[mask1, col_name].str.replace('@@', '@')
                    
                    # Fix missing .com domains
                    mask2 = result_df[col_name].str.match(r'^[^@]+@[^.]+$', na=False)
                    result_df.loc[mask2, col_name] = result_df.loc[mask2, col_name] + '.com'
                    
                    affected_rows = (mask1 | mask2).sum()
                    message = f"Fixed {affected_rows} email addresses"
                    
            elif fix_action.startswith('standardize_currency') or 'currency' in fix_action.lower():
                # Standardize currency formats
                # Extract column name if present in action
                parts = fix_action.split('_')
                if len(parts) >= 3:
                    col_name = '_'.join(parts[2:])
                else:
                    col_name = parameters.get('column', 'Price')  # Common currency column names
                
                # Try to find currency column if exact match not found
                if col_name not in result_df.columns:
                    currency_cols = [col for col in result_df.columns if any(term in col.lower() for term in ['price', 'cost', 'amount', 'value', 'salary'])]
                    col_name = currency_cols[0] if currency_cols else col_name
                
                if col_name in result_df.columns:
                    original_count = result_df[col_name].notna().sum()
                    # Remove currency symbols and convert to numeric
                    result_df[col_name] = (result_df[col_name]
                                         .astype(str)
                                         .str.replace(r'[\$,USD€£]', '', regex=True)
                                         .str.strip())
                    result_df[col_name] = pd.to_numeric(result_df[col_name], errors='coerce')
                    
                    new_count = result_df[col_name].notna().sum()
                    affected_rows = original_count
                    message = f"Standardized {affected_rows} currency values in '{col_name}', {original_count - new_count} failed conversions"
                    
            elif fix_action.startswith('fix_age_format'):
                # Fix non-numeric age values
                col_name = parameters.get('column', 'age')
                if col_name in result_df.columns:
                    # Handle text ages like "Thirty-five" -> 35
                    age_mappings = {
                        'thirty-five': 35, 'thirty five': 35,
                        'twenty-one': 21, 'twenty one': 21,
                        # Add more mappings as needed
                    }
                    
                    for text_age, numeric_age in age_mappings.items():
                        mask = result_df[col_name].str.lower() == text_age
                        result_df.loc[mask, col_name] = numeric_age
                        affected_rows += mask.sum()
                    
                    # Convert to numeric
                    result_df[col_name] = pd.to_numeric(result_df[col_name], errors='coerce')
                    message = f"Fixed {affected_rows} non-numeric age values"
                    
            elif fix_action.startswith('standardize_date'):
                # Standardize date formats
                col_name = parameters.get('column', 'date')
                if col_name in result_df.columns:
                    original_count = result_df[col_name].notna().sum()
                    result_df[col_name] = pd.to_datetime(result_df[col_name], 
                                                        infer_datetime_format=True, 
                                                        errors='coerce')
                    # Format to standard YYYY-MM-DD
                    result_df[col_name] = result_df[col_name].dt.strftime('%Y-%m-%d')
                    
                    new_count = result_df[col_name].notna().sum()
                    affected_rows = original_count
                    message = f"Standardized {affected_rows} dates, {original_count - new_count} failed conversions"
                    
            elif fix_action.startswith('trim_whitespace'):
                # Remove extra whitespace
                col_name = parameters.get('column')
                if col_name and col_name in result_df.columns:
                    original_series = result_df[col_name].copy()
                    result_df[col_name] = (result_df[col_name]
                                         .astype(str)
                                         .str.strip()
                                         .str.replace(r'\s+', ' ', regex=True))
                    
                    # Count changed values
                    affected_rows = (original_series.astype(str) != result_df[col_name]).sum()
                    message = f"Trimmed whitespace in {affected_rows} values"
                    
            elif fix_action.startswith('fix_casing'):
                # Fix inconsistent casing
                col_name = parameters.get('column')
                if col_name and col_name in result_df.columns:
                    original_series = result_df[col_name].copy()
                    # Apply title case for names/places
                    result_df[col_name] = result_df[col_name].astype(str).str.title()
                    
                    affected_rows = (original_series.astype(str) != result_df[col_name]).sum()
                    message = f"Fixed casing in {affected_rows} values"
                    
            elif fix_action.startswith('remove_duplicates'):
                # Remove duplicate rows
                original_count = len(result_df)
                result_df = result_df.drop_duplicates()
                affected_rows = original_count - len(result_df)
                message = f"Removed {affected_rows} duplicate rows"
                
            elif fix_action.startswith('remove_outliers'):
                # Remove outliers using IQR method
                numeric_cols = result_df.select_dtypes(include=[np.number]).columns
                original_count = len(result_df)
                
                for col in numeric_cols:
                    Q1 = result_df[col].quantile(0.25)
                    Q3 = result_df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    result_df = result_df[(result_df[col] >= lower_bound) & (result_df[col] <= upper_bound)]
                
                affected_rows = original_count - len(result_df)
                message = f"Removed {affected_rows} outlier rows"
                
            elif 'standardize' in fix_action.lower() or 'normalize' in fix_action.lower():
                # Generic standardization - detect column and data type
                parts = fix_action.split('_')
                if len(parts) >= 2:
                    col_name = '_'.join(parts[1:])
                else:
                    col_name = parameters.get('column', 'unknown')
                
                if col_name in result_df.columns:
                    original_series = result_df[col_name].copy()
                    
                    # Apply appropriate standardization
                    if result_df[col_name].dtype == 'object':
                        # Text standardization
                        result_df[col_name] = (result_df[col_name]
                                             .astype(str)
                                             .str.strip()
                                             .str.title())
                    else:
                        # Numeric standardization (if needed)
                        pass
                    
                    affected_rows = (original_series.astype(str) != result_df[col_name].astype(str)).sum()
                    message = f"Standardized {affected_rows} values in '{col_name}'"
                else:
                    message = f"Column '{col_name}' not found for standardization"
                    affected_rows = 0
                    
            else:
                return {'success': False, 'message': f'Unknown fix action: {fix_action}'}
            
            # Update internal dataframe
            self.df = result_df
            
            # Generate preview of changes
            preview_df = result_df.head(5).fillna('')
            # Convert numpy types to Python native types for JSON serialization
            preview = []
            for _, row in preview_df.iterrows():
                record = {}
                for col, val in row.items():
                    if hasattr(val, 'item'):  # numpy types
                        record[col] = val.item()
                    elif pd.isna(val):
                        record[col] = ''
                    else:
                        record[col] = str(val) if not isinstance(val, (int, float, str, bool)) else val
                preview.append(record)
            
            return {
                'success': True,
                'message': message,
                'affected_rows': affected_rows,
                'preview': preview
            }
            
        except Exception as e:
            return {'success': False, 'message': f'Fix failed: {str(e)}'}