import streamlit as st
import pandas as pd
from src import data_loader, data_processor, analysis, visualizations
import config

st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# SESSION STATE INITIALIZATION

if 'df_raw' not in st.session_state:
    st.session_state.df_raw = None

if 'df_processed' not in st.session_state:
    st.session_state.df_processed = None

if 'file_loaded' not in st.session_state:
    st.session_state.file_loaded = False

if 'file_summary' not in st.session_state:
    st.session_state.file_summary = None



# SIDEBAR - FILE UPLOAD & NAVIGATION

with st.sidebar:
    st.title("Control Panel")
    
    # File upload section
    
    uploaded_file = st.file_uploader(
        "Upload your CSV file",
        type=['csv'],
        
    )
    
    if uploaded_file is not None:
        try:
            df_raw = data_loader.load_csv(uploaded_file)
            
            st.session_state.df_raw = df_raw
            
            # Process data
            df_processed = data_processor.process_data(df_raw)
            st.session_state.df_processed = df_processed
            
            # Get summary
            st.session_state.file_summary = data_loader.get_file_summary(df_raw)
            st.session_state.file_loaded = True
            
            st.success("File loaded and processed successfully!")
            
        except ValueError as ve:
            st.error(f"Validation Error: {str(ve)}")
        except Exception as e:
            st.error(f"Error loading file: {str(e)}")
    
    # Navigation
    st.markdown("---")
    st.subheader("Navigation")
    
    page = st.radio(
        "Select Page:",
        [
            "Dashboard",
            "By Model",
        ],
        index=0
    )
    

# MAIN PAGE - DASHBOARD

if page == "Dashboard":
    
    # Title
    st.title(f"{config.APP_ICON} {config.APP_TITLE}")
    
    
    if st.session_state.file_loaded and st.session_state.df_processed is not None:
        
        df = st.session_state.df_processed
        summary = st.session_state.file_summary
        
        # KPI Metrics Row 1
        st.subheader("Key Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            metrics = analysis.get_dashboard_metrics(df)
            st.metric(
                "Total Complaints",
                f"{metrics['total_complaints']:,}",
                delta=None
            )
        
        with col2:
            st.metric(
                "Avg Comments",
                f"{metrics['avg_comments_per_complaint']}",
                delta=None
            )
        
        with col3:
            st.metric(
                "Unique Models",
                f"{metrics['unique_models']}",
                delta=None
            )
        
        with col4:
            st.metric(
                "Issue Types",
                f"{metrics['unique_features']}",
                delta=None
            )
        
        # Data Summary Section
        st.markdown("---")
        st.subheader("Data Summary")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Top Product Model:**")
            st.write(f"{metrics['top_model']} ({metrics['top_model_count']} complaints)")
        
        with col2:
            st.write("**Most Common Issue:**")
            st.write(f"{metrics['top_feature']} ({metrics['top_feature_count']} complaints)")
                  
    else:
        st.info("No CSV file yet.")



# PAGE - BY MODEL
elif page == "By Model":
    st.title("Complaints by Product Model")
    st.markdown("Analyze complaints grouped by product model.")
    
    if st.session_state.file_loaded and st.session_state.df_processed is not None:
        df = st.session_state.df_processed
        
        # Get analysis
        analysis_result = analysis.analyze_by_model(df)
        model_counts = analysis_result['model_counts']
        
        # Display chart
        st.subheader("Complaints per Model")
        fig = visualizations.create_bar_chart(
            model_counts,
            title="Number of Complaints by Model",
            x_label="Model",
            y_label="Number of Complaints"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        
        st.markdown("---")
        st.subheader("Model Detail Analysis")
        st.markdown("Select a model to see its details")
        
        # Model selection - sorted by complaint count
        all_models = analysis.get_all_models_sorted(df)
        selected_model = st.selectbox(
            "Select a Model:",
            options=all_models,
            index=0,
            help="Choose a model to analyze by feature"
        )
        
        if selected_model:
            # Get model details
            model_feature_breakdown = analysis.get_model_feature_breakdown(df, selected_model)
            model_complaints = analysis.get_model_details(df, selected_model)
            
            # Display model summary
            st.markdown("---")
            st.subheader(f"Analysis for {selected_model}")
            
            # Summary metrics for this model
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Total Complaints",
                    f"{model_feature_breakdown['total_complaints']:,}"
                )
            
            with col2:
                st.metric(
                    "Total Comments",
                    f"{model_feature_breakdown['total_comments']:,}"
                )
            
            with col3:
                st.metric(
                    "Avg Comments",
                    f"{model_feature_breakdown['avg_comments']:.2f}"
                )
            
            with col4:
                st.metric(
                    "Issue Types",
                    f"{len(model_feature_breakdown['feature_counts'])}"
                )
            
            # Feature breakdown by model
            st.markdown("---")
            st.subheader("Issue Types Breakdown")
            
            feature_counts = model_feature_breakdown['feature_counts']
            
            # bar chart for features of this model
            fig_features = visualizations.create_bar_chart(
                feature_counts,
                title=f"Issues for {selected_model}",
                x_label="Issue Type",
                y_label="Number of Complaints"
            )
            st.plotly_chart(fig_features, use_container_width=True)
            
            # Detailed feature table
            st.markdown("---")
            st.subheader("Feature Breakdown Table")
            
            feature_breakdown_df = pd.DataFrame({
                'Issue Type': feature_counts.index,
                'Count': feature_counts.values,
                'Percentage': [f"{(count/model_feature_breakdown['total_complaints']*100):.1f}%" for count in feature_counts.values]
            })
            
            st.dataframe(feature_breakdown_df, use_container_width=True, hide_index=True)
            
            
    else:
        st.info("Please upload a CSV file in the sidebar to analyze.")



# FOOTER

st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <small>Rakell Bandeira | Data Analysis project </small>
</div>
""", unsafe_allow_html=True)