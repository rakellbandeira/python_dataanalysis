import pandas as pd
import numpy as np
import config

# DASHBOARD METRICS

def get_dashboard_metrics(df):
    """
    Calculate key metrics for the dashboard KPI cards.
    
    Args:
        df: Processed DataFrame
        
    Returns:
        dict with metrics:
        - total_complaints: int
        - avg_comments_per_complaint: float
        - top_model: str (most complaints)
        - top_model_count: int
        - top_feature: str (most complaints)
        - top_feature_count: int
        - unique_models: int
        - date_range: tuple (start_date, end_date)
        - total_comments: int (sum of all comments)
    """
    metrics = {}
    
    # Basic counts
    metrics['total_complaints'] = len(df)
    metrics['total_comments'] = int(df['numberOfComments'].sum())
    metrics['avg_comments_per_complaint'] = round(df['numberOfComments'].mean(), 2)
    
    # Top model
    if 'model' in df.columns:
        model_counts = df['model'].value_counts()
        metrics['unique_models'] = len(model_counts)
        if len(model_counts) > 0:
            metrics['top_model'] = model_counts.index[0]
            metrics['top_model_count'] = int(model_counts.iloc[0])
        else:
            metrics['top_model'] = 'N/A'
            metrics['top_model_count'] = 0
    
    # Top feature
    if 'feature' in df.columns:
        feature_counts = df['feature'].value_counts()
        metrics['unique_features'] = len(feature_counts)
        if len(feature_counts) > 0:
            metrics['top_feature'] = feature_counts.index[0]
            metrics['top_feature_count'] = int(feature_counts.iloc[0])
        else:
            metrics['top_feature'] = 'N/A'
            metrics['top_feature_count'] = 0
    
    # Date range
    if 'date_parsed' in df.columns:
        metrics['date_range'] = (
            df['date_parsed'].min(),
            df['date_parsed'].max()
        )
    
    return metrics


# KEYWORD SEARCH

def search_by_keyword(df, keywords):
    """
    Search complaints by keywords (case-insensitive).
    """
    # Parse
    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(',') if k.strip()]
    
    # Normalize
    from src import data_processor
    keywords = [data_processor.normalize_text(k) for k in keywords]
    
    if not keywords:
        return pd.DataFrame(), {
            'total_matches': 0,
            'percentage': 0.0,
            'unique_models': 0,
            'avg_comments': 0.0,
            'top_model_in_results': 'N/A'
        }
    
    mask = pd.Series([False] * len(df), index=df.index)
    for keyword in keywords:
        mask |= df['searchable_text'].str.contains(keyword, case=False, na=False)
    
    results_df = df[mask].copy()
    
    # Calculate stats
    total = len(df)
    matches = len(results_df)
    percentage = (matches / total * 100) if total > 0 else 0.0
    
    stats = {
        'total_matches': matches,
        'percentage': round(percentage, 2),
        'unique_models': results_df['model'].nunique() if 'model' in results_df.columns else 0,
        'avg_comments': round(results_df['numberOfComments'].mean(), 2) if 'numberOfComments' in results_df.columns else 0,
    }
    
    # Top model in results
    if 'model' in results_df.columns and len(results_df) > 0:
        top_model = results_df['model'].value_counts()
        stats['top_model_in_results'] = top_model.index[0] if len(top_model) > 0 else 'N/A'
    else:
        stats['top_model_in_results'] = 'N/A'
    
    return results_df, stats


# ANALYSIS BY MODEL

def analyze_by_model(df, selected_models=None):
    """
    Analyze complaints grouped by product model.
    
    """
    if selected_models:
        df = df[df['model'].isin(selected_models)]
    
    # Count complaints per model
    model_counts = df['model'].value_counts().sort_values(ascending=False)
    
    # Average comments per model
    model_avg_comments = df.groupby('model')['numberOfComments'].mean().round(2)
    
    # Detailed stats table
    model_stats = pd.DataFrame({
        'Model': model_counts.index,
        'Complaint Count': model_counts.values,
        'Avg Comments': [model_avg_comments.get(model, 0) for model in model_counts.index],
        'Percentage': [f"{(count/len(df)*100):.1f}%" for count in model_counts.values]
    })
    
    result = {
        'model_counts': model_counts,
        'model_avg_comments': model_avg_comments,
        'model_stats': model_stats,
        'total_models': len(model_counts),
        'data': model_stats  # For easier display
    }
    
    return result


# ANALYSIS BY WEEK/TIMELINE

def analyze_by_week(df):
    """
    Analyze complaints grouped by week.
    
    Args:
        df: Processed DataFrame with 'week' column
        
    Returns:
        dict with:
        - weekly_counts: Series (index=week, values=count)
        - trend_data: DataFrame with week, count, week_over_week_change
        - peak_week: tuple (week_string, count)
        - lowest_week: tuple (week_string, count)
        - week_list: list of week strings for date picker
    """
    # Count complaints per week
    weekly_counts = df['week'].value_counts().sort_index()
    
    # Create trend data
    trend_df = pd.DataFrame({
        'week': weekly_counts.index,
        'count': weekly_counts.values
    }).reset_index(drop=True)
    
    # Calculate week-over-week change
    trend_df['change'] = trend_df['count'].diff()
    trend_df['change'] = trend_df['change'].fillna(0)
    
    # Find peak and lowest
    if len(trend_df) > 0:
        peak_idx = trend_df['count'].idxmax()
        lowest_idx = trend_df['count'].idxmin()
        
        peak_week = (trend_df.loc[peak_idx, 'week'], trend_df.loc[peak_idx, 'count'])
        lowest_week = (trend_df.loc[lowest_idx, 'week'], trend_df.loc[lowest_idx, 'count'])
    else:
        peak_week = ('N/A', 0)
        lowest_week = ('N/A', 0)
    
    result = {
        'weekly_counts': weekly_counts,
        'trend_data': trend_df,
        'peak_week': peak_week,
        'lowest_week': lowest_week,
        'data': trend_df  # For easier display
    }
    
    return result


# ANALYSIS BY FEATURE/ISSUE

def analyze_by_feature(df):
    """
    Analyze complaints grouped by feature/issue type.
    
    Args:
        df: Processed DataFrame with 'feature' column
        
    Returns:
        dict with:
        - feature_counts: Series (index=feature, values=count)
        - feature_percentage: Series (index=feature, values=percentage)
        - feature_ranking: DataFrame sorted by count descending
        - total_features: int
    """
    # Count complaints per feature
    feature_counts = df['feature'].value_counts().sort_values(ascending=False)
    
    # Calculate percentages
    feature_percentage = (feature_counts / len(df) * 100).round(2)
    
    # Create ranking table
    feature_ranking = pd.DataFrame({
        'Issue Type': feature_counts.index,
        'Count': feature_counts.values,
        'Percentage': [f"{pct}%" for pct in feature_percentage.values],
        'Rank': range(1, len(feature_counts) + 1)
    })
    
    result = {
        'feature_counts': feature_counts,
        'feature_percentage': feature_percentage,
        'feature_ranking': feature_ranking,
        'total_features': len(feature_counts),
        'data': feature_ranking  # For easier display
    }
    
    return result


# NEW: MODEL DETAIL ANALYSIS

def get_model_details(df, model):
    """
    Get all complaints for a specific model with feature breakdown.
    
    Args:
        df: DataFrame
        model: Model name to filter
        
    Returns:
        DataFrame: All complaints for this model sorted by feature
    """
    model_data = df[df['model'] == model].copy()
    return model_data.sort_values('feature')


def get_model_feature_breakdown(df, model):
    """
    Get feature distribution for a specific model.
    
    Args:
        df: DataFrame
        model: Model name
        
    Returns:
        dict with:
        - feature_counts: Series (feature → count for this model)
        - feature_percentage: Series (feature → percentage)
        - total_complaints: int
        - avg_comments: float
        - total_comments: int
    """
    model_data = df[df['model'] == model]
    total = len(model_data)
    
    feature_counts = model_data['feature'].value_counts().sort_values(ascending=False)
    feature_percentage = (feature_counts / total * 100).round(2)
    
    return {
        'feature_counts': feature_counts,
        'feature_percentage': feature_percentage,
        'total_complaints': total,
        'avg_comments': round(model_data['numberOfComments'].mean(), 2),
        'total_comments': int(model_data['numberOfComments'].sum()),
    }


def get_model_feature_complaints(df, model, feature):
    """
    Get all complaints for a specific model and feature combination.
    
    Args:
        df: DataFrame
        model: Model name
        feature: Feature/issue name
        
    Returns:
        DataFrame: Complaints matching both criteria, sorted by comments
    """
    filtered = df[(df['model'] == model) & (df['feature'] == feature)]
    return filtered.sort_values('numberOfComments', ascending=False)


def get_all_models_sorted(df):
    """
    Get list of all models sorted by number of complaints.
    
    Args:
        df: DataFrame
        
    Returns:
        list: Model names sorted by complaint count (descending)
    """
    return df['model'].value_counts().index.tolist()


# UTILITY FUNCTIONS

def get_top_complaints(df, n=10, sort_by='comments'):
    """
    Get top N complaints sorted by specified criteria.
    
    Args:
        df: DataFrame
        n: Number of results (default 10)
        sort_by: 'comments' or 'recent'
        
    Returns:
        DataFrame: Top N complaints with selected columns
    """
    display_cols = ['title', 'model', 'date_parsed', 'numberOfComments', 'feature']
    display_cols = [col for col in display_cols if col in df.columns]
    
    if sort_by == 'comments':
        return df.nlargest(n, 'numberOfComments')[display_cols]
    else:  # recent
        return df.nlargest(n, 'date_parsed')[display_cols]


def get_feature_top_models(df, feature):
    """
    Get which models are most affected by a specific issue.
    
    Args:
        df: DataFrame
        feature: Feature/issue name
        
    Returns:
        Series: Model counts for this feature
    """
    feature_data = df[df['feature'] == feature]
    return feature_data['model'].value_counts()