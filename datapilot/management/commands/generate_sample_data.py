from django.core.management.base import BaseCommand
import pandas as pd
import numpy as np
import os


class Command(BaseCommand):
    help = 'Generate sample datasets for testing DataPilot tools'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            type=str,
            default='sample_datasets',
            help='Directory to save sample datasets'
        )
    
    def handle(self, *args, **options):
        output_dir = options['output_dir']
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate messy customer data
        self.generate_messy_customer_data(output_dir)
        
        # Generate product inventory data
        self.generate_product_inventory(output_dir)
        
        # Generate employee data
        self.generate_employee_data(output_dir)
        
        self.stdout.write(
            self.style.SUCCESS(f"Sample datasets generated in {output_dir}/")
        )
    
    def generate_messy_customer_data(self, output_dir):
        """Generate messy customer data for testing"""
        np.random.seed(42)
        
        data = {
            'customer_id': range(1, 101),
            'name': [f'Customer {i}' if i % 10 != 0 else None for i in range(1, 101)],
            'email': [f'user{i}@email.com' if i % 15 != 0 else f'invalid{i}@@email' for i in range(1, 101)],
            'age': [np.random.randint(18, 80) if i % 12 != 0 else None for i in range(1, 101)],
            'purchase_amount': [f'${np.random.randint(10, 1000)}.{np.random.randint(10, 99)}' if i % 8 != 0 else None for i in range(1, 101)],
            'join_date': [f'2023-{np.random.randint(1, 12):02d}-{np.random.randint(1, 28):02d}' if i % 7 != 0 else None for i in range(1, 101)]
        }
        
        df = pd.DataFrame(data)
        
        # Add some duplicates
        df = pd.concat([df, df.iloc[:5]], ignore_index=True)
        
        # Add some messy formatting
        df.loc[10:15, 'name'] = df.loc[10:15, 'name'].str.upper()
        df.loc[20:25, 'email'] = df.loc[20:25, 'email'].str.replace('@', '@@')
        
        df.to_csv(os.path.join(output_dir, 'messy_customer_data.csv'), index=False)
        self.stdout.write("Generated: messy_customer_data.csv")
    
    def generate_product_inventory(self, output_dir):
        """Generate product inventory data"""
        np.random.seed(123)
        
        categories = ['Electronics', 'Clothing', 'Books', 'Home', 'Sports']
        
        data = {
            'product_id': range(1, 201),
            'name': [f'Product {i}' for i in range(1, 201)],
            'category': np.random.choice(categories, 200),
            'price': np.random.uniform(10, 500, 200).round(2),
            'stock': np.random.randint(0, 100, 200),
            'rating': np.random.uniform(1, 5, 200).round(1)
        }
        
        df = pd.DataFrame(data)
        
        # Add some missing values
        df.loc[np.random.choice(200, 20, replace=False), 'rating'] = None
        df.loc[np.random.choice(200, 15, replace=False), 'stock'] = None
        
        df.to_csv(os.path.join(output_dir, 'product_inventory.csv'), index=False)
        self.stdout.write("Generated: product_inventory.csv")
    
    def generate_employee_data(self, output_dir):
        """Generate employee data for HR analytics"""
        np.random.seed(456)
        
        departments = ['Engineering', 'Marketing', 'Sales', 'HR', 'Finance']
        
        data = {
            'employee_id': range(1, 151),
            'name': [f'Employee {i}' for i in range(1, 151)],
            'department': np.random.choice(departments, 150),
            'salary': np.random.randint(40000, 120000, 150),
            'years_experience': np.random.randint(0, 20, 150),
            'performance_score': np.random.uniform(1, 5, 150).round(1)
        }
        
        df = pd.DataFrame(data)
        
        # Add some outliers and missing values
        df.loc[np.random.choice(150, 10, replace=False), 'salary'] = np.random.randint(200000, 300000, 10)
        df.loc[np.random.choice(150, 12, replace=False), 'performance_score'] = None
        
        df.to_csv(os.path.join(output_dir, 'employee_data.csv'), index=False)
        self.stdout.write("Generated: employee_data.csv")