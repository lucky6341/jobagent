from django import forms
from django.core.validators import FileExtensionValidator
from .models import AIToolFeedback


class DataUploadForm(forms.Form):
    """Form for uploading data files"""
    
    file = forms.FileField(
        validators=[FileExtensionValidator(allowed_extensions=['csv', 'xlsx', 'xls', 'json'])],
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.csv,.xlsx,.xls,.json',
            'data-max-size': '10485760'  # 10MB in bytes
        }),
        help_text='Supported formats: CSV, Excel, JSON. Maximum size: 10MB.'
    )
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            if file.size > 10 * 1024 * 1024:  # 10MB
                raise forms.ValidationError('File too large. Maximum size is 10MB.')
        return file


class FeatureSuggestionForm(forms.Form):
    """Form for feature engineering suggestions"""
    
    DOMAIN_CHOICES = [
        ('general', 'General'),
        ('finance', 'Finance'),
        ('marketing', 'Marketing'),
        ('healthcare', 'Healthcare'),
        ('retail', 'Retail'),
        ('technology', 'Technology'),
    ]
    
    columns = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., age, salary, department, experience'
        }),
        help_text='Enter column names separated by commas'
    )
    
    target_variable = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., salary, churn, sales_amount'
        }),
        help_text='Optional: The variable you want to predict'
    )
    
    domain = forms.ChoiceField(
        choices=DOMAIN_CHOICES,
        initial='general',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    data_types = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '{"age": "int64", "salary": "float64", "department": "object"}'
        }),
        help_text='Optional: JSON format data types'
    )


class MLDebugForm(forms.Form):
    """Form for ML model debugging"""
    
    PROBLEM_TYPE_CHOICES = [
        ('classification', 'Classification'),
        ('regression', 'Regression'),
    ]
    
    MODEL_TYPE_CHOICES = [
        ('tree', 'Tree-based (Random Forest, XGBoost)'),
        ('linear', 'Linear (Logistic Regression, Linear Regression)'),
        ('neural', 'Neural Network'),
        ('ensemble', 'Ensemble Methods'),
    ]
    
    problem_type = forms.ChoiceField(
        choices=PROBLEM_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    model_type = forms.ChoiceField(
        choices=MODEL_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    # Classification metrics
    accuracy = forms.FloatField(
        required=False,
        min_value=0, max_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': '0.85'
        })
    )
    
    precision = forms.FloatField(
        required=False,
        min_value=0, max_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': '0.80'
        })
    )
    
    recall = forms.FloatField(
        required=False,
        min_value=0, max_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': '0.75'
        })
    )
    
    # Regression metrics
    r2_score = forms.FloatField(
        required=False,
        min_value=0, max_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': '0.75'
        })
    )
    
    rmse = forms.FloatField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': '2.5'
        })
    )


class SQLTranslationForm(forms.Form):
    """Form for SQL translation"""
    
    DIALECT_CHOICES = [
        ('mysql', 'MySQL'),
        ('postgresql', 'PostgreSQL'),
        ('sqlite', 'SQLite'),
        ('oracle', 'Oracle'),
        ('sqlserver', 'SQL Server'),
        ('bigquery', 'Google BigQuery'),
        ('snowflake', 'Snowflake'),
    ]
    
    source_dialect = forms.ChoiceField(
        choices=DIALECT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    target_dialect = forms.ChoiceField(
        choices=DIALECT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    query = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control font-monospace',
            'rows': 10,
            'placeholder': 'Enter your SQL query here...'
        })
    )


class AIToolFeedbackForm(forms.ModelForm):
    """Form for collecting user feedback"""
    
    class Meta:
        model = AIToolFeedback
        fields = ['rating', 'comment', 'suggested_improvements']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Tell us about your experience...'
            }),
            'suggested_improvements': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'How can we improve this tool?'
            })
        }