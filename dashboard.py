#!/usr/bin/env python3
"""
📊 FicUniverse Story Dashboard
Interactive visualization dashboard for storytelling analytics using Streamlit
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
import networkx as nx
from pathlib import Path
from collections import defaultdict
import matplotlib.pyplot as plt

# Set page config
st.set_page_config(
    page_title="FicUniverse Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_project_data(universe_name):
    """Load all data files for a universe"""
    project_path = Path("projects") / universe_name
    
    data = {
        'memory': None,
        'theme_scores': None,
        'relationships': None,
        'timeline': None
    }
    
    # Load memory data
    memory_file = project_path / "memory.json"
    if memory_file.exists():
        with open(memory_file, 'r', encoding='utf-8') as f:
            data['memory'] = json.load(f)
    
    # Load theme scores
    theme_file = project_path / "theme_scores.json"
    if theme_file.exists():
        with open(theme_file, 'r', encoding='utf-8') as f:
            data['theme_scores'] = json.load(f)
    
    # Load relationships
    rel_file = project_path / "character_relationships.json"
    if rel_file.exists():
        with open(rel_file, 'r', encoding='utf-8') as f:
            data['relationships'] = json.load(f)
    
    # Load timeline
    timeline_file = project_path / "timeline.txt"
    if timeline_file.exists():
        with open(timeline_file, 'r', encoding='utf-8') as f:
            data['timeline'] = f.read().strip().split('\n')
    
    return data

def get_available_universes():
    """Get list of available universe projects"""
    projects_dir = Path("projects")
    if not projects_dir.exists():
        return []
    
    universes = []
    for item in projects_dir.iterdir():
        if item.is_dir():
            universes.append(item.name)
    
    return sorted(universes)

def plot_theme_drift(theme_data):
    """📈 Plot theme scores over time"""
    if not theme_data or 'theme_scores' not in theme_data:
        st.warning("No theme data available")
        return
    
    # Convert theme scores to DataFrame
    scores_data = []
    for theme, chapters in theme_data['theme_scores'].items():
        for chapter_num, score_info in chapters.items():
            scores_data.append({
                'Theme': theme,
                'Chapter': int(chapter_num),
                'Score': score_info['score'],
                'Explanation': score_info['explanation']
            })
    
    if not scores_data:
        st.warning("No theme scores found")
        return
    
    df = pd.DataFrame(scores_data)
    
    # Create theme drift chart
    fig = px.line(df, x='Chapter', y='Score', color='Theme', 
                  title='📈 Theme Development Over Time',
                  hover_data=['Explanation'])
    
    fig.update_layout(
        xaxis_title="Chapter Number",
        yaxis_title="Theme Score (0-10)",
        yaxis=dict(range=[0, 10]),
        hovermode='closest'
    )
    
    # Add drift warning line
    fig.add_hline(y=3, line_dash="dash", line_color="red", 
                  annotation_text="Drift Warning Threshold")
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Theme statistics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_scores = df.groupby('Theme')['Score'].mean()
        st.metric("Highest Avg Theme", 
                  avg_scores.idxmax(), 
                  f"{avg_scores.max():.1f}/10")
    
    with col2:
        latest_chapter = df['Chapter'].max()
        latest_scores = df[df['Chapter'] == latest_chapter]
        st.metric("Latest Chapter", 
                  f"Chapter {latest_chapter}", 
                  f"{len(latest_scores)} themes")
    
    with col3:
        low_scores = df[df['Score'] <= 3]
        st.metric("Low Score Warnings", 
                  len(low_scores), 
                  "theme instances")

def plot_character_network(relationship_data):
    """🕸️ Create character relationship network graph"""
    if not relationship_data or 'relationships' not in relationship_data:
        st.warning("No relationship data available")
        return
    
    # Create network graph
    G = nx.Graph()
    edge_data = []
    
    for char_a, connections in relationship_data['relationships'].items():
        for char_b, rel_info in connections.items():
            # Add edge with relationship info
            trust_score = {'low': 1, 'medium': 2, 'high': 3}.get(rel_info.get('trust', 'medium'), 2)
            
            G.add_edge(char_a, char_b, 
                      relationship=rel_info.get('type', 'unknown'),
                      trust=trust_score,
                      tone=rel_info.get('tone', 'neutral'))
            
            edge_data.append({
                'Character A': char_a,
                'Character B': char_b,
                'Relationship': rel_info.get('type', 'unknown'),
                'Trust Level': rel_info.get('trust', 'medium'),
                'Tone': rel_info.get('tone', 'neutral'),
                'Last Interaction': f"Chapter {rel_info.get('last_interaction', 'Unknown')}"
            })
    
    if not G.nodes():
        st.warning("No character relationships found")
        return
    
    # Calculate layout
    try:
        pos = nx.spring_layout(G, k=3, iterations=50)
    except:
        pos = nx.random_layout(G)
    
    # Extract node and edge information
    node_x = [pos[node][0] for node in G.nodes()]
    node_y = [pos[node][1] for node in G.nodes()]
    node_text = list(G.nodes())
    
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    # Create plotly figure
    fig = go.Figure()
    
    # Add edges
    fig.add_trace(go.Scatter(x=edge_x, y=edge_y,
                            line=dict(width=2, color='#888'),
                            hoverinfo='none',
                            mode='lines',
                            name='Relationships'))
    
    # Add nodes
    fig.add_trace(go.Scatter(x=node_x, y=node_y,
                            mode='markers+text',
                            hoverinfo='text',
                            text=node_text,
                            textposition="middle center",
                            hovertext=node_text,
                            marker=dict(size=50,
                                      color='lightblue',
                                      line=dict(width=2, color='darkblue')),
                            name='Characters'))
    
    fig.update_layout(title='🕸️ Character Relationship Network',
                     titlefont_size=16,
                     showlegend=False,
                     hovermode='closest',
                     margin=dict(b=20,l=5,r=5,t=40),
                     annotations=[ dict(
                         text="Hover over characters to see names",
                         showarrow=False,
                         xref="paper", yref="paper",
                         x=0.005, y=-0.002,
                         xanchor="left", yanchor="bottom",
                         font=dict(color="gray", size=12)
                     )],
                     xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                     yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Relationship details table
    if edge_data:
        st.subheader("📋 Relationship Details")
        df_relationships = pd.DataFrame(edge_data)
        st.dataframe(df_relationships, use_container_width=True)

def plot_lore_analytics(memory_data):
    """🧠 Display lore entity analytics"""
    if not memory_data:
        st.warning("No memory data available")
        return
    
    # Entity counts
    entities = {
        'Characters': len(memory_data.get('characters', {})),
        'Locations': len(memory_data.get('locations', {})),
        'Terms': len(memory_data.get('terms', {})),
        'Events': len(memory_data.get('events', {}))
    }
    
    # Create pie chart
    fig = px.pie(values=list(entities.values()), 
                 names=list(entities.keys()),
                 title='🧠 Universe Entity Distribution')
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Entity details
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📚 Recent Characters")
        characters = memory_data.get('characters', {})
        for name, info in list(characters.items())[:5]:
            st.write(f"**{name}** (Chapter {info.get('first_appeared', '?')})")
            st.write(f"_{info.get('description', 'No description')}_")
            st.write("---")
    
    with col2:
        st.subheader("🗺️ Key Locations")
        locations = memory_data.get('locations', {})
        for name, info in list(locations.items())[:5]:
            st.write(f"**{name}** (Chapter {info.get('first_appeared', '?')})")
            st.write(f"_{info.get('description', 'No description')}_")
            st.write("---")

def plot_timeline(timeline_data):
    """📆 Display timeline visualization"""
    if not timeline_data:
        st.warning("No timeline data available")
        return
    
    # Parse timeline events
    events = []
    for i, line in enumerate(timeline_data):
        if line.strip():
            # Extract chapter info if present
            if "Chapter" in line:
                parts = line.split(":", 1)
                if len(parts) == 2:
                    chapter_info = parts[0].strip()
                    event_text = parts[1].strip()
                    events.append({
                        'Order': i + 1,
                        'Chapter': chapter_info,
                        'Event': event_text,
                        'Full_Text': line.strip()
                    })
    
    if not events:
        st.warning("No timeline events found")
        return
    
    # Create timeline visualization
    df_timeline = pd.DataFrame(events)
    
    fig = px.scatter(df_timeline, x='Order', y='Chapter', 
                     hover_data=['Event'],
                     title='📆 Story Timeline')
    
    fig.update_traces(marker=dict(size=12))
    fig.update_layout(
        xaxis_title="Event Order",
        yaxis_title="Chapter",
        hovermode='closest'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Timeline details
    st.subheader("📋 Complete Timeline")
    for event in events:
        st.write(f"**{event['Order']}.** {event['Full_Text']}")

def main():
    """Main dashboard application"""
    st.title("📊 FicUniverse Story Dashboard")
    st.markdown("### Interactive Analytics for Your Storytelling Universe")
    
    # Sidebar for universe selection
    st.sidebar.header("🌌 Universe Selection")
    
    universes = get_available_universes()
    if not universes:
        st.error("No universes found in the projects folder. Run your storytelling pipeline first!")
        st.info("Use `python main.py --full` to create a universe, then return to this dashboard.")
        return
    
    selected_universe = st.sidebar.selectbox(
        "Choose Universe to Analyze",
        universes,
        help="Select a universe that has been processed by the FicUniverse pipeline"
    )
    
    # Load data for selected universe
    data = load_project_data(selected_universe)
    
    # Main dashboard content
    st.header(f"🌟 {selected_universe} Analytics")
    
    # Create tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Theme Drift", "🕸️ Relationships", "🧠 Lore Analytics", "📆 Timeline"])
    
    with tab1:
        st.header("📈 Theme Development Analysis")
        plot_theme_drift(data['theme_scores'])
    
    with tab2:
        st.header("🕸️ Character Relationship Network")
        plot_character_network(data['relationships'])
    
    with tab3:
        st.header("🧠 Universe Lore Analytics")
        plot_lore_analytics(data['memory'])
    
    with tab4:
        st.header("📆 Story Timeline")
        plot_timeline(data['timeline'])
    
    # Sidebar stats
    st.sidebar.header("📊 Universe Stats")
    
    if data['memory']:
        memory_summary = {
            'Characters': len(data['memory'].get('characters', {})),
            'Locations': len(data['memory'].get('locations', {})),
            'Terms': len(data['memory'].get('terms', {})),
            'Events': len(data['memory'].get('events', {}))
        }
        
        for category, count in memory_summary.items():
            st.sidebar.metric(category, count)
    
    if data['theme_scores']:
        themes_count = len(data['theme_scores'].get('theme_scores', {}))
        st.sidebar.metric("Tracked Themes", themes_count)
    
    if data['relationships']:
        rel_count = sum(len(rels) for rels in data['relationships'].get('relationships', {}).values())
        st.sidebar.metric("Character Relationships", rel_count)
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🚀 FicUniverse Dashboard")
    st.sidebar.markdown("Powered by Streamlit & Plotly")
    
    # Instructions
    with st.expander("📖 How to Use This Dashboard"):
        st.markdown("""
        **Theme Drift**: Shows how your declared themes develop across chapters. Red line indicates drift warning threshold.
        
        **Relationships**: Interactive network showing character connections. Hover over nodes to see character names.
        
        **Lore Analytics**: Pie chart of universe entities (characters, locations, terms, events) with recent additions.
        
        **Timeline**: Chronological view of story events across chapters.
        
        **Tips**: 
        - Generate data by running `python main.py --full` first
        - Use multiple universes to compare different stories
        - Check back after adding new chapters to see updated analytics
        """)

if __name__ == "__main__":
    main()