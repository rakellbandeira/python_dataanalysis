import pandas as pd
import streamlit as st
import config


# MAIN FUNCTIONS

def load_csv(uploaded_file):
    """
    Load CSV file from Streamlit file uploader.
    
    Arguments:
        uploaded_file
        
    Returns:
        pd.DataFrame: Loaded data
    """
    try:
        df = pd.read_csv(uploaded_file)
        
        # Validate if it has required columns
        is_valid, errors = validate_csv(df)
        if not is_valid:
            raise ValueError(f"CSV validation failed: {', '.join(errors)}")
        
        # Handle missing values
        df = handle_missing_values(df)
        
        return df
        
    except pd.errors.EmptyDataError:
        raise ValueError("CSV file is empty")
    except pd.errors.ParserError:
        raise ValueError("CSV file is malformed or has format issues")
    except Exception as e:
        raise Exception(f"Error reading CSV: {str(e)}")


def validate_csv(df):
    """
    Validate that CSV has all required columns.
    
    Arguments:
        df
        
    Returns:
        tuple: (is_valid: bool, errors: list of error messages)
    """
    errors = []
    
    # Check if DataFrame is empty
    if df.empty:
        errors.append("CSV file is empty (no rows)")
        return False, errors
    
    # Check for required columns
    missing_cols = [col for col in config.REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        errors.append(f"Missing required columns: {', '.join(missing_cols)}")
    
    # Check if there's data in required columns
    for col in config.REQUIRED_COLUMNS:
        if col in df.columns:
            if df[col].isnull().all():
                errors.append(f"Column '{col}' has no data (all values are empty)")
    
    is_valid = len(errors) == 0
    return is_valid, errors


def handle_missing_values(df):
    """
    Handle missing values in the DataFrame.
    
    - Fill NaN in text columns with empty strings
    - Fill NaN in numeric columns with 0
    - Remove rows with missing critical fields
    
    Arguments:
        df
        
    Returns:
        df
    """
    # Text columns - fill with empty string
    text_columns = ['title', 'description', 'model', 'fakeUsername']
    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].fillna('')
    
    # Comment columns - fill with empty string
    comment_cols = [col for col in df.columns if col.startswith('comment')]
    for col in comment_cols:
        df[col] = df[col].fillna('')
    
    # Numeric columns - fill with 0
    numeric_columns = ['numberOfComments']
    for col in numeric_columns:
        if col in df.columns:
            df[col] = df[col].fillna(0)
    
    # Remove duplicates (if any)
    df = df.drop_duplicates(subset=['title', 'model', 'postingDate'], keep='first')
    
    # Reset index
    df = df.reset_index(drop=True)
    
    return df


def get_file_summary(df):
    """
    Get summary statistics about the loaded file.
    
    Arguments:
        df
        
    Returns:
        dict with keys:
        - 'rows_loaded': Total number of complaint rows
        - 'columns': Total number of columns
        - 'unique_models': Number of different product models
        - 'date_range': Tuple of (min_date, max_date) as strings
        - 'total_complaints': Same as rows_loaded
        - 'avg_comments': Average number of comments per complaint
    """
    summary = {
        'rows_loaded': len(df),
        'columns': len(df.columns),
        'unique_models': df['model'].nunique() if 'model' in df.columns else 0,
        'total_complaints': len(df),
        'avg_comments': df['numberOfComments'].mean() if 'numberOfComments' in df.columns else 0,

    }
    
    # Get date range if postingDate exists
    if 'postingDate' in df.columns:
        try:
            dates = pd.to_datetime(df['postingDate'], errors='coerce')
            summary['date_range'] = (
                str(dates.min()),
                str(dates.max())
            )
        except:
            summary['date_range'] = ('Unknown', 'Unknown')
    else:
        summary['date_range'] = ('Unknown', 'Unknown')
    
    return summary




def get_column_info(df):
    """
    Get information about all columns in the DataFrame.
    
    Returns:
        dict with column names as keys and data types as values
    """
    return {col: str(dtype) for col, dtype in df.dtypes.items()}


def preview_data(df, n_rows=5):
    """
    Get first n rows of data as a clean DataFrame for display.
    
    Arguments:
        df
        n_rows: Number of rows to show (default 5)
        
    Returns:
        pd.DataFrame: First n rows with selected columns for display
    """
    display_cols = ['title', 'model', 'postingDate', 'numberOfComments']
    display_cols = [col for col in display_cols if col in df.columns]
    
    return df[display_cols].head(n_rows)