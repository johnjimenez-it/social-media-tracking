import pandas as pd
import numpy as np
import re
from typing import Dict, List, Tuple

def parse_number(value):
    """Convert string numbers with k/K/m/M suffixes to integers"""
    if pd.isna(value) or value == '' or value == 'uk' or str(value).strip() == '':
        return None
    
    value_str = str(value).strip().replace(',', '').replace('`', '')
    
    # Handle k/K suffix
    if 'k' in value_str.lower():
        num_str = re.sub(r'[kK]', '', value_str)
        try:
            num = float(num_str)
            return int(num * 1000)
        except:
            return None
    
    # Handle m/M suffix
    if 'm' in value_str.lower():
        num_str = re.sub(r'[mM]', '', value_str)
        try:
            num = float(num_str)
            return int(num * 1000000)
        except:
            return None
    
    try:
        return int(float(value_str))
    except:
        return None

def load_and_process_data(file_path: str) -> pd.DataFrame:
    """Load CSV and process into structured format"""
    df = pd.read_csv(file_path, header=None)
    
    universities = ['FSU', 'UF', 'UCF', 'USF', 'UNF', 'FAU', 'FAMU', 'FGCU', 'FIU', 'FPU', 'NCF', 'UWF']
    platforms_map = {'INSTAGRAM': 'instagram', 'FACEBOOK': 'facebook', 'LINKEDIN': 'linkedin'}
    
    data_rows = []
    
    # Find header row (row index 1, which is row 2 in Excel)
    header_row = df.iloc[1]
    header_parts = [str(x).strip() for x in header_row.values]
    
    # Find column positions for each platform
    platform_cols = {}
    for platform_name, platform_key in platforms_map.items():
        platform_cols[platform_key] = {}
        try:
            platform_idx = header_parts.index(platform_name)
            for j, uni in enumerate(universities):
                col_idx = platform_idx + 1 + j
                if col_idx < len(header_parts):
                    platform_cols[platform_key][uni] = col_idx
        except ValueError:
            continue
    
    # Process data starting from row 2 (index 2)
    current_week = None
    current_week_date = None
    i = 2  # Start after header row
    
    while i < len(df):
        row = df.iloc[i]
        first_col = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else ''
        
        # Check if this is a week row
        if first_col.startswith('Week'):
            parts = first_col.split()
            current_week = parts[1] if len(parts) > 1 else None
            current_week_date = parts[2] if len(parts) > 2 else ''
            
            # The week row itself contains follower data
            row_values = [str(x).strip() if pd.notna(x) else '' for x in row.values]
            
            for platform_key, uni_cols in platform_cols.items():
                for uni, col_idx in uni_cols.items():
                    if col_idx < len(row_values):
                        val = row_values[col_idx]
                        parsed = parse_number(val)
                        if parsed is not None and current_week:
                            data_rows.append({
                                'week': current_week,
                                'week_date': current_week_date,
                                'platform': platform_key,
                                'university': uni,
                                'metric': 'followers',
                                'value': parsed
                            })
            
            # Process next rows for posts, likes, comments
            for offset in range(1, 5):
                if i + offset >= len(df):
                    break
                
                metric_row = df.iloc[i + offset]
                metric_first_col = str(metric_row.iloc[0]).strip() if pd.notna(metric_row.iloc[0]) else ''
                
                # Determine metric type
                metric = None
                if 'posts' in metric_first_col.lower() or '# of posts' in metric_first_col.lower():
                    metric = 'posts'
                elif 'likes' in metric_first_col.lower() or 'total likes' in metric_first_col.lower():
                    metric = 'likes'
                elif 'comments' in metric_first_col.lower() or '# of comments' in metric_first_col.lower():
                    metric = 'comments'
                elif metric_first_col.lower() == 'notes' or metric_first_col == '':
                    # Skip notes row or empty row
                    break
                
                if metric:
                    row_values = [str(x).strip() if pd.notna(x) else '' for x in metric_row.values]
                    
                    for platform_key, uni_cols in platform_cols.items():
                        for uni, col_idx in uni_cols.items():
                            if col_idx < len(row_values):
                                val = row_values[col_idx]
                                parsed = parse_number(val)
                                if parsed is not None and current_week:
                                    data_rows.append({
                                        'week': current_week,
                                        'week_date': current_week_date,
                                        'platform': platform_key,
                                        'university': uni,
                                        'metric': metric,
                                        'value': parsed
                                    })
            
            i += 1
        else:
            i += 1
    
    # Convert to DataFrame
    if not data_rows:
        return pd.DataFrame()
    
    df_processed = pd.DataFrame(data_rows)
    
    # Pivot to get followers, posts, likes, comments as columns
    df_pivot = df_processed.pivot_table(
        index=['week', 'week_date', 'platform', 'university'],
        columns='metric',
        values='value',
        aggfunc='first'
    ).reset_index()
    
    # Rename columns
    df_pivot.columns.name = None
    
    # Forward fill followers within each platform-university combination
    if 'followers' in df_pivot.columns:
        df_pivot = df_pivot.sort_values(['platform', 'university', 'week'])
        df_pivot['followers'] = df_pivot.groupby(['platform', 'university'])['followers'].ffill()
    
    return df_pivot

def get_clean_dataframe(file_path: str) -> pd.DataFrame:
    """Get cleaned dataframe with all metrics"""
    df = load_and_process_data(file_path)
    
    if df.empty:
        return df
    
    # Calculate engagement rate
    if 'likes' in df.columns and 'followers' in df.columns:
        df['engagement_rate'] = (df['likes'] / df['followers'] * 100).fillna(0)
        df['engagement_rate'] = df['engagement_rate'].replace([np.inf, -np.inf], 0)
        df['engagement_rate'] = df['engagement_rate'].clip(upper=100)  # Cap at 100%
    
    # Calculate average likes per post
    if 'likes' in df.columns and 'posts' in df.columns:
        df['avg_likes_per_post'] = (df['likes'] / df['posts']).replace([np.inf, -np.inf], 0)
        df['avg_likes_per_post'] = df['avg_likes_per_post'].fillna(0)
    
    # Calculate average comments per post
    if 'comments' in df.columns and 'posts' in df.columns:
        df['avg_comments_per_post'] = (df['comments'] / df['posts']).replace([np.inf, -np.inf], 0)
        df['avg_comments_per_post'] = df['avg_comments_per_post'].fillna(0)
    
    # Ensure week is numeric for sorting
    if 'week' in df.columns:
        df['week_num'] = df['week'].astype(str).str.extract('(\d+)').astype(float)
        df = df.sort_values(['week_num', 'platform', 'university'])
    
    return df

