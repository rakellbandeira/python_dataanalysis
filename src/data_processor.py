import pandas as pd
import numpy as np
from datetime import datetime
import unicodedata
import config


def process_data(df):
    """
    Master function: Apply all data processing steps in order.
    
    Processing pipeline:
    1. Handle missing values
    2. Parse dates
    3. Normalize text fields
    4. Combine text fields for searching
    5. Extract features (issue types)
    
    Args:
        df: Raw DataFrame from CSV
        
    Returns:
        df: Fully processed DataFrame with new columns:
           - date_parsed: datetime version of postingDate
           - week: (year, week_number) tuple
           - month: (year, month) tuple
           - searchable_text: normalized combined text
           - feature: identified issue category
    """
    df = df.copy()  # Don't modify original
    
    # Step 1: Parse dates
    df = parse_dates(df)
    
    # Step 2: Normalize text for searching
    df = combine_text_fields(df)
    
    # Step 3: Extract features
    #df = extract_features(df)
    
    return df



def parse_dates(df):
    """
    Convert postingDate string to datetime and extract date components.
    
    Creates new columns:
    - date_parsed: datetime version
    - week: (year, week_number) for grouping
    - month: (year, month) for grouping
    - day_of_week: 0=Monday, 6=Sunday
    
    Args:
        df: DataFrame with postingDate column
        
    Returns:
        df: DataFrame with new date columns
    """
    df = df.copy()
    
    try:
        # Convert postingDate to datetime
        df['date_parsed'] = pd.to_datetime(df['postingDate'], format='%Y-%m-%d %H:%M:%S')
    except:
        try:
            # Try other formats if first fails
            df['date_parsed'] = pd.to_datetime(df['postingDate'])
        except:
            print("Warning: Could not parse postingDate column")
            df['date_parsed'] = pd.NaT
    
    # Extract week (year, week_number)
    df['week'] = df['date_parsed'].dt.strftime('%Y-W%U')
    
    # Extract month (year, month)
    df['month'] = df['date_parsed'].dt.strftime('%Y-%m')
    
    # Extract day of week (0=Monday, 6=Sunday)
    df['day_of_week'] = df['date_parsed'].dt.dayofweek
    
    # Extract just the date (without time)
    df['date_only'] = df['date_parsed'].dt.date
    
    return df




def normalize_text(text):
    """
    Normalize text for keyword searching.
    
    Process:
    - Convert to lowercase
    - Remove accents/diacritics (é -> e, ã -> a, etc.)
    - Remove special characters
    - Remove extra whitespace
    
    Args:
        text: String to normalize
        
    Returns:
        str: Normalized text
    """
    if pd.isna(text) or text == '':
        return ''
    
    # Convert to string if not already
    text = str(text)
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove accents (é -> e, ã -> a, etc.)
    text = ''.join(
        c for c in unicodedata.normalize('NFD', text)
        if unicodedata.category(c) != 'Mn'
    )
    
    # Remove special characters but keep spaces
    text = ''.join(c if c.isalnum() or c.isspace() else '' for c in text)
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    return text



def combine_text_fields(df):
    """
    Combine title, description, and comments into one searchable field.
    
    This allows searching across all text in a complaint without searching
    each column individually.
    
    Creates new column:
    - searchable_text: normalized concatenation of title + description + all comments
    
    Args:
        df: DataFrame
        
    Returns:
        df: DataFrame with searchable_text column
    """
    df = df.copy()
    
    # Start with title and description
    searchable_parts = []
    
    if 'title' in df.columns:
        searchable_parts.append(df['title'].fillna(''))
    
    if 'description' in df.columns:
        searchable_parts.append(df['description'].fillna(''))
    
    # Add all comments
    comment_cols = [col for col in df.columns if col.startswith('comment')]
    for col in comment_cols:
        searchable_parts.append(df[col].fillna(''))
    
    # Concatenate all parts with space separator
    df['searchable_text'] = searchable_parts[0]
    for part in searchable_parts[1:]:
        df['searchable_text'] = df['searchable_text'] + ' ' + part
    
    # Normalize the combined text
    df['searchable_text'] = df['searchable_text'].apply(normalize_text)
    
    return df


""" 
def extract_features(df):
    
    Extract issue/feature types from complaint titles.
    
    Searches title text for keywords from config.ISSUE_KEYWORDS.
    Assigns the first matching issue category.
    If no match found, assigns "Other".
    
    Creates new column:
    - feature: issue category (e.g., "Bateria", "WiFi", "Software", etc.)
    
    Args:
        df: DataFrame with 'title' column
        
    Returns:
        df: DataFrame with 'feature' column
    
    df = df.copy()
    
    def get_feature(title):
        #Find the feature category for a title
        if pd.isna(title):
            return 'Other'
        
        title_normalized = normalize_text(str(title))
        
        # Check each issue category
        for category, keywords in config.ISSUE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in title_normalized:
                    return category
        
        # If no match found
        return 'Other'
    
    # Apply feature extraction to all titles
    df['feature'] = df['title'].apply(get_feature)
    
    return df
"""



def get_data_quality_report(df):
    """
    Generate a report on data quality.
    
    Returns:
        dict with quality metrics
    """
    report = {
        'total_rows': len(df),
        'missing_values': df.isnull().sum().to_dict(),
        'duplicates': len(df) - len(df.drop_duplicates()),
        'date_range': (df['date_parsed'].min(), df['date_parsed'].max()) if 'date_parsed' in df.columns else None,
        'unique_models': df['model'].nunique() if 'model' in df.columns else 0,
        'unique_features': df['feature'].nunique() if 'feature' in df.columns else 0,
    }
    return report


def validate_processed_data(df):
    """
    Validate that data processing was successful.
    
    Returns:
        tuple: (is_valid: bool, messages: list)
    """
    messages = []
    
    # Check required columns exist
    required_new_cols = ['date_parsed', 'week', 'searchable_text', 'feature']
    missing = [col for col in required_new_cols if col not in df.columns]
    if missing:
        messages.append(f"Missing processed columns: {missing}")
    
    # Check for null values in critical columns
    if 'date_parsed' in df.columns and df['date_parsed'].isnull().sum() > 0:
        messages.append(f"Found {df['date_parsed'].isnull().sum()} null dates")
    
    if 'feature' in df.columns and df['feature'].isnull().sum() > 0:
        messages.append(f"Found {df['feature'].isnull().sum()} null features")
    
    is_valid = len(messages) == 0
    return is_valid, messages