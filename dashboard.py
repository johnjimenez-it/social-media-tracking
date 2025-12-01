import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from data_processor import get_clean_dataframe
import os

# Page configuration
st.set_page_config(
    page_title="Florida Universities Social Media Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 3px solid #3498db;
        padding-bottom: 0.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #3498db;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache the processed data"""
    file_path = "Florida Universities SM Tracking - Sheet1 (2).csv"
    if os.path.exists(file_path):
        return get_clean_dataframe(file_path)
    else:
        # Try alternative file
        file_path = "Florida Universities SM Tracking - Sheet1 (1).csv"
        return get_clean_dataframe(file_path)

def format_number(num):
    """Format numbers for display"""
    if pd.isna(num) or num == 0:
        return "0"
    if num >= 1_000_000:
        return f"{num/1_000_000:.2f}M"
    elif num >= 1_000:
        return f"{num/1_000:.2f}K"
    else:
        return f"{int(num):,}"

def create_growth_chart(df, platform, metric='followers'):
    """Create growth trend chart"""
    platform_data = df[df['platform'] == platform].copy()
    
    if platform_data.empty:
        return None
    
    # Group by week and university
    chart_data = platform_data.groupby(['week_num', 'university'])[metric].sum().reset_index()
    
    fig = px.line(
        chart_data,
        x='week_num',
        y=metric,
        color='university',
        title=f'{platform.upper()} - {metric.capitalize()} Growth Over Time',
        labels={'week_num': 'Week', metric: metric.capitalize()},
        markers=True
    )
    
    fig.update_layout(
        height=500,
        hovermode='x unified',
        template='plotly_white',
        xaxis=dict(title="Week", showgrid=True),
        yaxis=dict(title=metric.capitalize(), showgrid=True),
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02)
    )
    
    return fig

def create_comparison_chart(df, platform, metric='likes', aggregation='sum'):
    """Create comparison chart for universities"""
    platform_data = df[df['platform'] == platform].copy()
    
    if platform_data.empty:
        return None
    
    if aggregation == 'sum':
        comparison = platform_data.groupby('university')[metric].sum().sort_values(ascending=False)
    elif aggregation == 'mean':
        comparison = platform_data.groupby('university')[metric].mean().sort_values(ascending=False)
    else:
        comparison = platform_data.groupby('university')[metric].sum().sort_values(ascending=False)
    
    fig = px.bar(
        x=comparison.values,
        y=comparison.index,
        orientation='h',
        title=f'{platform.upper()} - {metric.capitalize()} Comparison (Total)',
        labels={'x': metric.capitalize(), 'y': 'University'},
        color=comparison.values,
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(
        height=500,
        template='plotly_white',
        yaxis=dict(categoryorder='total ascending'),
        showlegend=False
    )
    
    return fig

def create_engagement_chart(df, platform):
    """Create engagement rate comparison"""
    platform_data = df[df['platform'] == platform].copy()
    
    if platform_data.empty or 'engagement_rate' not in platform_data.columns:
        return None
    
    engagement = platform_data.groupby('university')['engagement_rate'].mean().sort_values(ascending=False)
    
    fig = px.bar(
        x=engagement.values,
        y=engagement.index,
        orientation='h',
        title=f'{platform.upper()} - Average Engagement Rate (%)',
        labels={'x': 'Engagement Rate (%)', 'y': 'University'},
        color=engagement.values,
        color_continuous_scale='Viridis'
    )
    
    fig.update_layout(
        height=500,
        template='plotly_white',
        yaxis=dict(categoryorder='total ascending'),
        showlegend=False
    )
    
    return fig

def create_heatmap(df, platform, metric='likes'):
    """Create heatmap showing metric by university and week"""
    platform_data = df[df['platform'] == platform].copy()
    
    if platform_data.empty or metric not in platform_data.columns:
        return None
    
    pivot_data = platform_data.pivot_table(
        index='university',
        columns='week_num',
        values=metric,
        aggfunc='sum'
    )
    
    fig = px.imshow(
        pivot_data.values,
        labels=dict(x="Week", y="University", color=metric.capitalize()),
        x=[f"Week {int(w)}" for w in pivot_data.columns],
        y=pivot_data.index,
        aspect="auto",
        color_continuous_scale='YlOrRd',
        title=f'{platform.upper()} - {metric.capitalize()} Heatmap'
    )
    
    fig.update_layout(height=500)
    
    return fig

def calculate_growth_rate(df, platform, metric='followers'):
    """Calculate week-over-week growth rate"""
    platform_data = df[df['platform'] == platform].copy()
    
    if platform_data.empty or metric not in platform_data.columns:
        return pd.DataFrame()
    
    platform_data = platform_data.sort_values(['university', 'week_num'])
    
    growth_data = []
    for uni in platform_data['university'].unique():
        uni_data = platform_data[platform_data['university'] == uni].sort_values('week_num')
        
        for i in range(1, len(uni_data)):
            prev_val = uni_data.iloc[i-1][metric]
            curr_val = uni_data.iloc[i][metric]
            week = uni_data.iloc[i]['week_num']
            
            if pd.notna(prev_val) and pd.notna(curr_val) and prev_val > 0:
                growth_rate = ((curr_val - prev_val) / prev_val) * 100
                growth_data.append({
                    'university': uni,
                    'week': week,
                    'growth_rate': growth_rate
                })
    
    return pd.DataFrame(growth_data)

def get_top_3(df, platform, metric='likes'):
    """Get top 3 universities for a metric"""
    platform_data = df[df['platform'] == platform].copy()
    
    if platform_data.empty:
        return pd.DataFrame()
    
    totals = platform_data.groupby('university')[metric].sum().sort_values(ascending=False)
    top_3 = totals.head(3)
    
    return pd.DataFrame({
        'Rank': [1, 2, 3],
        'University': top_3.index,
        metric.capitalize(): top_3.values
    })

def main():
    # Header
    st.markdown('<h1 class="main-header">📊 Florida Universities Social Media Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #7f8c8d;">Comprehensive Analysis of 12 State Universities Across Instagram, Facebook, and LinkedIn</p>', unsafe_allow_html=True)
    
    # Load data
    try:
        df = load_data()
        
        if df.empty:
            st.error("No data could be loaded. Please check the CSV file format.")
            return
        
        # Sidebar filters
        st.sidebar.header("🔍 Filters & Controls")
        
        # Platform selection
        available_platforms = df['platform'].unique().tolist()
        selected_platforms = st.sidebar.multiselect(
            "Select Platforms",
            options=available_platforms,
            default=available_platforms[:2] if len(available_platforms) >= 2 else available_platforms
        )
        
        # University selection
        available_universities = sorted(df['university'].unique().tolist())
        selected_universities = st.sidebar.multiselect(
            "Select Universities",
            options=available_universities,
            default=available_universities
        )
        
        # Week selection
        available_weeks = sorted(df['week_num'].dropna().unique().tolist())
        selected_weeks = st.sidebar.multiselect(
            "Select Weeks",
            options=available_weeks,
            default=available_weeks[:7] if len(available_weeks) >= 7 else available_weeks
        )
        
        # Filter data
        filtered_df = df[
            (df['platform'].isin(selected_platforms)) &
            (df['university'].isin(selected_universities)) &
            (df['week_num'].isin(selected_weeks))
        ].copy()
        
        if filtered_df.empty:
            st.warning("No data matches the selected filters. Please adjust your selections.")
            return
        
        # Key Metrics Overview
        st.markdown('<div class="sub-header">📈 Key Performance Indicators</div>', unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        total_followers = filtered_df.groupby(['platform', 'university'])['followers'].last().sum() if 'followers' in filtered_df.columns else 0
        total_likes = filtered_df['likes'].sum() if 'likes' in filtered_df.columns else 0
        total_posts = filtered_df['posts'].sum() if 'posts' in filtered_df.columns else 0
        total_comments = filtered_df['comments'].sum() if 'comments' in filtered_df.columns else 0
        
        with col1:
            st.metric("Total Followers", format_number(total_followers))
        with col2:
            st.metric("Total Likes", format_number(total_likes))
        with col3:
            st.metric("Total Posts", format_number(total_posts))
        with col4:
            st.metric("Total Comments", format_number(total_comments))
        
        # Top 3 Rankings
        st.markdown('<div class="sub-header">🏆 Top 3 Rankings</div>', unsafe_allow_html=True)
        
        if len(selected_platforms) > 0:
            cols = st.columns(len(selected_platforms))
            
            for idx, platform in enumerate(selected_platforms):
                with cols[idx]:
                    st.markdown(f"### {platform.upper()}")
                    
                    # Top 3 by Likes
                    top3_likes = get_top_3(filtered_df, platform, 'likes')
                    if not top3_likes.empty:
                        st.markdown("**Top 3 by Total Likes:**")
                        st.dataframe(top3_likes.set_index('Rank'), use_container_width=True)
                    
                    # Top 3 by Engagement
                    if 'engagement_rate' in filtered_df.columns:
                        platform_data = filtered_df[filtered_df['platform'] == platform]
                        engagement_totals = platform_data.groupby('university')['engagement_rate'].mean().sort_values(ascending=False).head(3)
                        if not engagement_totals.empty:
                            st.markdown("**Top 3 by Engagement Rate:**")
                            engagement_df = pd.DataFrame({
                                'Rank': [1, 2, 3],
                                'University': engagement_totals.index,
                                'Engagement Rate (%)': [f"{val:.2f}%" for val in engagement_totals.values]
                            })
                            st.dataframe(engagement_df.set_index('Rank'), use_container_width=True)
        
        # Growth Trends
        st.markdown('<div class="sub-header">📊 Growth Trends & Analysis</div>', unsafe_allow_html=True)
        
        for platform in selected_platforms:
            st.markdown(f"### {platform.upper()} Analysis")
            
            # Tabs for different views
            tab1, tab2, tab3, tab4 = st.tabs(["Growth Trends", "Comparisons", "Heatmap", "Engagement"])
            
            with tab1:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Followers growth
                    if 'followers' in filtered_df.columns:
                        fig_followers = create_growth_chart(filtered_df, platform, 'followers')
                        if fig_followers:
                            st.plotly_chart(fig_followers, use_container_width=True)
                    
                    # Posts growth
                    if 'posts' in filtered_df.columns:
                        fig_posts = create_growth_chart(filtered_df, platform, 'posts')
                        if fig_posts:
                            st.plotly_chart(fig_posts, use_container_width=True)
                
                with col2:
                    # Likes growth
                    if 'likes' in filtered_df.columns:
                        fig_likes_growth = create_growth_chart(filtered_df, platform, 'likes')
                        if fig_likes_growth:
                            st.plotly_chart(fig_likes_growth, use_container_width=True)
                    
                    # Comments growth
                    if 'comments' in filtered_df.columns:
                        fig_comments = create_growth_chart(filtered_df, platform, 'comments')
                        if fig_comments:
                            st.plotly_chart(fig_comments, use_container_width=True)
            
            with tab2:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Likes comparison
                    fig_likes = create_comparison_chart(filtered_df, platform, 'likes')
                    if fig_likes:
                        st.plotly_chart(fig_likes, use_container_width=True)
                    
                    # Posts comparison
                    if 'posts' in filtered_df.columns:
                        fig_posts_comp = create_comparison_chart(filtered_df, platform, 'posts')
                        if fig_posts_comp:
                            st.plotly_chart(fig_posts_comp, use_container_width=True)
                
                with col2:
                    # Comments comparison
                    if 'comments' in filtered_df.columns:
                        fig_comments_comp = create_comparison_chart(filtered_df, platform, 'comments')
                        if fig_comments_comp:
                            st.plotly_chart(fig_comments_comp, use_container_width=True)
                    
                    # Followers comparison
                    if 'followers' in filtered_df.columns:
                        platform_data = filtered_df[filtered_df['platform'] == platform]
                        followers_latest = platform_data.groupby('university')['followers'].last().sort_values(ascending=False)
                        fig_followers_comp = px.bar(
                            x=followers_latest.values,
                            y=followers_latest.index,
                            orientation='h',
                            title=f'{platform.upper()} - Latest Follower Count',
                            labels={'x': 'Followers', 'y': 'University'},
                            color=followers_latest.values,
                            color_continuous_scale='Blues'
                        )
                        fig_followers_comp.update_layout(
                            height=500,
                            template='plotly_white',
                            yaxis=dict(categoryorder='total ascending'),
                            showlegend=False
                        )
                        st.plotly_chart(fig_followers_comp, use_container_width=True)
            
            with tab3:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Likes heatmap
                    fig_heatmap_likes = create_heatmap(filtered_df, platform, 'likes')
                    if fig_heatmap_likes:
                        st.plotly_chart(fig_heatmap_likes, use_container_width=True)
                
                with col2:
                    # Posts heatmap
                    if 'posts' in filtered_df.columns:
                        fig_heatmap_posts = create_heatmap(filtered_df, platform, 'posts')
                        if fig_heatmap_posts:
                            st.plotly_chart(fig_heatmap_posts, use_container_width=True)
            
            with tab4:
                # Engagement rate
                fig_engagement = create_engagement_chart(filtered_df, platform)
                if fig_engagement:
                    st.plotly_chart(fig_engagement, use_container_width=True)
                
                # Engagement over time
                platform_data = filtered_df[filtered_df['platform'] == platform]
                if 'engagement_rate' in platform_data.columns:
                    engagement_over_time = platform_data.groupby(['week_num', 'university'])['engagement_rate'].mean().reset_index()
                    fig_engagement_time = px.line(
                        engagement_over_time,
                        x='week_num',
                        y='engagement_rate',
                        color='university',
                        title=f'{platform.upper()} - Engagement Rate Over Time',
                        labels={'week_num': 'Week', 'engagement_rate': 'Engagement Rate (%)'},
                        markers=True
                    )
                    fig_engagement_time.update_layout(
                        height=500,
                        template='plotly_white',
                        hovermode='x unified'
                    )
                    st.plotly_chart(fig_engagement_time, use_container_width=True)
        
        # Detailed Comparison Table
        st.markdown('<div class="sub-header">📋 Detailed Comparison</div>', unsafe_allow_html=True)
        
        comparison_data = []
        for platform in selected_platforms:
            platform_data = filtered_df[filtered_df['platform'] == platform]
            for uni in selected_universities:
                uni_data = platform_data[platform_data['university'] == uni]
                if not uni_data.empty:
                    comparison_data.append({
                        'Platform': platform.upper(),
                        'University': uni,
                        'Total Followers': format_number(uni_data['followers'].iloc[-1] if 'followers' in uni_data.columns else 0),
                        'Total Posts': format_number(uni_data['posts'].sum() if 'posts' in uni_data.columns else 0),
                        'Total Likes': format_number(uni_data['likes'].sum() if 'likes' in uni_data.columns else 0),
                        'Total Comments': format_number(uni_data['comments'].sum() if 'comments' in uni_data.columns else 0),
                        'Avg Engagement Rate': f"{uni_data['engagement_rate'].mean():.2f}%" if 'engagement_rate' in uni_data.columns else "N/A"
                    })
        
        if comparison_data:
            comparison_df = pd.DataFrame(comparison_data)
            st.dataframe(comparison_df, use_container_width=True, hide_index=True)
        
        # Insights Section
        st.markdown('<div class="sub-header">💡 Key Insights & Recommendations</div>', unsafe_allow_html=True)
        
        insights = []
        recommendations = []
        
        for platform in selected_platforms:
            platform_data = filtered_df[filtered_df['platform'] == platform]
            
            if not platform_data.empty:
                # Top performer by likes
                if 'likes' in platform_data.columns:
                    top_uni = platform_data.groupby('university')['likes'].sum().idxmax()
                    top_likes = platform_data.groupby('university')['likes'].sum().max()
                    insights.append(f"**{platform.upper()}**: 🏆 {top_uni} leads with {format_number(top_likes)} total likes")
                
                # Most active
                if 'posts' in platform_data.columns:
                    most_active = platform_data.groupby('university')['posts'].sum().idxmax()
                    most_posts = platform_data.groupby('university')['posts'].sum().max()
                    insights.append(f"**{platform.upper()}**: 📝 {most_active} is most active with {int(most_posts)} total posts")
                
                # Best engagement rate
                if 'engagement_rate' in platform_data.columns:
                    best_engagement = platform_data.groupby('university')['engagement_rate'].mean().idxmax()
                    best_rate = platform_data.groupby('university')['engagement_rate'].mean().max()
                    insights.append(f"**{platform.upper()}**: ⭐ {best_engagement} has the highest engagement rate at {best_rate:.2f}%")
                
                # Growth analysis
                if 'followers' in platform_data.columns and len(platform_data['week_num'].unique()) > 1:
                    growth_rates = []
                    for uni in platform_data['university'].unique():
                        uni_data = platform_data[platform_data['university'] == uni].sort_values('week_num')
                        if len(uni_data) > 1:
                            first_followers = uni_data.iloc[0]['followers']
                            last_followers = uni_data.iloc[-1]['followers']
                            if pd.notna(first_followers) and pd.notna(last_followers) and first_followers > 0:
                                growth = ((last_followers - first_followers) / first_followers) * 100
                                growth_rates.append((uni, growth))
                    
                    if growth_rates:
                        fastest_growing = max(growth_rates, key=lambda x: x[1])
                        insights.append(f"**{platform.upper()}**: 📈 {fastest_growing[0]} shows the fastest follower growth at {fastest_growing[1]:.2f}%")
                
                # Recommendations
                if 'posts' in platform_data.columns and 'likes' in platform_data.columns:
                    avg_posts = platform_data.groupby('university')['posts'].sum().mean()
                    low_activity = platform_data.groupby('university')['posts'].sum()
                    low_activity = low_activity[low_activity < avg_posts * 0.5]
                    if len(low_activity) > 0:
                        recommendations.append(f"**{platform.upper()}**: Consider increasing post frequency for {', '.join(low_activity.index[:3])}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📊 Performance Highlights")
            for insight in insights:
                st.markdown(f"- {insight}")
        
        with col2:
            st.markdown("#### 💼 Strategic Recommendations")
            if recommendations:
                for rec in recommendations:
                    st.markdown(f"- {rec}")
            else:
                st.markdown("- All universities are performing well!")
        
        # Export functionality
        st.markdown('<div class="sub-header">📥 Export Data</div>', unsafe_allow_html=True)
        
        export_col1, export_col2 = st.columns(2)
        
        with export_col1:
            if comparison_data:
                comparison_df_export = pd.DataFrame(comparison_data)
                csv_comparison = comparison_df_export.to_csv(index=False)
                st.download_button(
                    label="📥 Download Comparison Data as CSV",
                    data=csv_comparison,
                    file_name=f"florida_universities_comparison_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        with export_col2:
            csv_raw = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Raw Filtered Data as CSV",
                data=csv_raw,
                file_name=f"florida_universities_raw_data_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
        st.exception(e)

if __name__ == "__main__":
    main()

