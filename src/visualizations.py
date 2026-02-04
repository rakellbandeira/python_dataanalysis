import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import config


def create_bar_chart(data_series, title="", x_label="", y_label="", orientation='v'):
    """
    Interactive Plotly bar chart.
    Returns:
        plotly.graph_objects.Figure
    """
    # Sort by values descending
    data_series = data_series.sort_values(ascending=False)
    
    # Limit to top 15 items
    if len(data_series) > config.MAX_CHART_ITEMS:
        data_series = data_series.head(config.MAX_CHART_ITEMS)
    
    if orientation == 'h':
        # Horizontal bar chart
        fig = go.Figure(data=[
            go.Bar(
                y=data_series.index,
                x=data_series.values,
                orientation='h',
                marker=dict(color=config.COLORS['primary'])
            )
        ])
        fig.update_layout(
            title=title,
            xaxis_title=y_label,
            yaxis_title=x_label,
        )
    else:
        # Vertical bar chart
        fig = go.Figure(data=[
            go.Bar(
                x=data_series.index,
                y=data_series.values,
                marker=dict(color=config.COLORS['primary']),
                text=data_series.values,
                textposition='auto'
            )
        ])
        fig.update_layout(
            title=title,
            xaxis_title=x_label,
            yaxis_title=y_label,
        )
    
   
    fig.update_layout(
        template='plotly_white',
        hovermode='x unified',
        height=500,
        font=dict(size=12),
        showlegend=False
    )
    
    fig.update_xaxes(tickangle=-45)
    
    return fig


def create_line_chart(data_df, x_col, y_col, title="", x_label="", y_label=""):
    """
    Create an interactive Plotly line chart for time series.    
    Returns:
        plotly.graph_objects.Figure
    """
    fig = go.Figure(data=[
        go.Scatter(
            x=data_df[x_col],
            y=data_df[y_col],
            mode='lines+markers',
            fill='tozeroy',
            line=dict(color=config.COLORS['primary'], width=3),
            marker=dict(size=8),
            hovertemplate='<b>%{x}</b><br>Complaints: %{y}<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        template='plotly_white',
        hovermode='x unified',
        height=500,
        font=dict(size=12),
        showlegend=False
    )
    
    return fig


def create_pie_chart(data_series, title=""):
    """
    Create an interactive Plotly pie chart.
    Returns:
        plotly.graph_objects.Figure
    """
    # Limit to top 10 items, combine rest as "Other"
    if len(data_series) > config.MAX_CHART_ITEMS:
        top_series = data_series.head(config.MAX_CHART_ITEMS)
        other_sum = data_series[config.MAX_CHART_ITEMS:].sum()
        if other_sum > 0:
            top_series['Others'] = other_sum
        data_series = top_series
    
    fig = go.Figure(data=[
        go.Pie(
            labels=data_series.index,
            values=data_series.values,
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>',
            marker=dict(colors=[config.COLORS['primary'], config.COLORS['secondary'], 
                               config.COLORS['success'], config.COLORS['danger'],
                               config.COLORS['info']] * 5)  # Repeat colors if needed
        )
    ])
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=500,
        font=dict(size=12),
        showlegend=True
    )
    
    return fig


def create_doughnut_chart(data_series, title=""):
    """
    Create a doughnut chart (pie chart with hole in middle).
    Returns:
        plotly.graph_objects.Figure
    """
    fig = create_pie_chart(data_series, title)
    
    # Update to doughnut style
    fig.update_traces(hole=0.4)
    
    return fig


def format_metric_card(label, value, suffix="", color="primary"):
    """
    Format a metric for display in a Streamlit metric card.
    Returns:
        str: Formatted metric string
    """
    return f"{label}: {value}{suffix}"


def format_dataframe_display(df, max_rows=config.DEFAULT_TABLE_ROWS):
    """
    Format a DataFrame for nice display in Streamlit.
    Returns:
        DataFrame: Formatted for display
    """
    # Limit rows
    display_df = df.head(max_rows).copy()
    
    # Format numbers
    for col in display_df.columns:
        if display_df[col].dtype in ['float64', 'float32']:
            display_df[col] = display_df[col].round(2)
    
    return display_df


def create_grouped_bar_chart(data_df, x_col, y_col, group_col, title=""):
    """
    Create a grouped bar chart comparing multiple categories.
    Returns:
        plotly.graph_objects.Figure
    """
    fig = px.bar(
        data_df,
        x=x_col,
        y=y_col,
        color=group_col,
        title=title,
        barmode='group',
        height=500,
        template='plotly_white'
    )
    
    fig.update_layout(
        hovermode='x unified',
        font=dict(size=12)
    )
    
    return fig



def create_heatmap(data_matrix, x_labels, y_labels, title=""):
    """
    Create a heatmap visualization.
    Returns:
        plotly.graph_objects.Figure
    """
    fig = go.Figure(data=go.Heatmap(
        z=data_matrix,
        x=x_labels,
        y=y_labels,
        colorscale='Blues',
        hovertemplate='<b>%{y}</b> - %{x}<br>Count: %{z}<extra></extra>'
    ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=500,
        font=dict(size=12)
    )
    
    return fig



def get_chart_config():
    """
    Get standard Plotly chart configuration.
    
    Returns:
        dict: Plotly config for all charts
    """
    return {
        'responsive': True,
        'displayModeBar': True,
        'displaylogo': False,
        'modeBarButtonsToRemove': ['lasso2d', 'select2d']
    }