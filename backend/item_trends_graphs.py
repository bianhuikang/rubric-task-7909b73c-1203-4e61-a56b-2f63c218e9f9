# backend/item_trends_graphs.py
import plotly.graph_objects as go
import plotly.io as pio
from datetime import datetime
import os
from typing import Dict, Any, List, Optional

from item_prices import get_item_price_history, save_item_history_to_json

def format_price(price: float) -> str:
    """Format price with commas for readability"""
    return f"{price:,.0f}"

def create_price_trend_graph(
    history_data: Dict[str, Any],
    output_dir: str = 'backend/item_trends_graphs',
    show_plot: bool = False,
    save_html: bool = True
) -> Optional[str]:
    """Create a price trend graph using Plotly and save as image"""
    os.makedirs(output_dir, exist_ok=True)
    
    item_id = history_data.get('item_id', 'unknown')
    item_name = history_data.get('item_name', f'Item {item_id}')
    daily_prices = history_data.get('daily_prices', [])
    
    if not daily_prices:
        print(f"No price data available for item {item_id}")
        return None
    
    timestamps = [p['timestamp'] for p in daily_prices]
    prices = [p['price'] for p in daily_prices]
    
    dates = []
    for ts in timestamps:
        ts_int = int(ts)
        if ts_int > 1e12:
            ts_int = ts_int // 1000
        try:
            date_str = datetime.fromtimestamp(ts_int).strftime('%Y-%m-%d')
            dates.append(date_str)
        except (OSError, ValueError, OverflowError):
            dates.append('Unknown')
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=prices,
        mode='lines',
        name='Price',
        line=dict(color='#2563eb', width=2),
        hovertemplate='<b>%{x}</b><br>Price: %{y:,.0f} gp<extra></extra>'
    ))
    
    summary = history_data.get('summary', {})
    if summary:
        min_price = summary.get('min_price', 0)
        max_price = summary.get('max_price', 0)
        avg_price = summary.get('avg_price', 0)
        
        fig.add_hline(
            y=avg_price,
            line_dash="dash",
            line_color="#94a3b8",
            annotation_text=f"Avg: {format_price(avg_price)} gp",
            annotation_position="top right",
            opacity=0.5
        )
    
    fig.update_layout(
        title={
            'text': f'{item_name} - Price Trend',
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'font': dict(size=20, family='Arial', weight='bold')
        },
        xaxis_title='Date',
        yaxis_title='Price (gp)',
        hovermode='x unified',
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family='Arial', size=12),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        margin=dict(l=60, r=60, t=80, b=60),
        height=600,
        width=1200
    )
    
    fig.update_xaxes(
        tickangle=45,
        tickformat='%b %d',
        showgrid=True,
        gridcolor='#e2e8f0',
        linecolor='#cbd5e1',
        linewidth=1
    )
    
    fig.update_yaxes(
        tickformat=',.0f',
        showgrid=True,
        gridcolor='#e2e8f0',
        linecolor='#cbd5e1',
        linewidth=1
    )
    
    image_path = os.path.join(output_dir, f'item_{item_id}_trend.png')
    pio.write_image(fig, image_path, width=1200, height=600, scale=2)
    print(f"Graph saved to {image_path}")
    
    if save_html:
        html_path = os.path.join(output_dir, f'item_{item_id}_trend.html')
        fig.write_html(html_path)
        print(f"Interactive HTML saved to {html_path}")
    
    if show_plot:
        fig.show()
    
    return image_path

def create_comparison_graph(
    histories: List[Dict[str, Any]],
    output_dir: str = 'backend/item_trends_graphs',
    show_plot: bool = False
) -> Optional[str]:
    """Create a comparison graph showing multiple item price trends"""
    os.makedirs(output_dir, exist_ok=True)
    
    if not histories:
        print("No price history data provided")
        return None
    
    fig = go.Figure()
    
    colors = ['#2563eb', '#dc2626', '#16a34a', '#d97706', '#7c3aed', '#db2777']
    
    for idx, history in enumerate(histories):
        item_id = history.get('item_id', 'unknown')
        item_name = history.get('item_name', f'Item {item_id}')
        daily_prices = history.get('daily_prices', [])
        
        if not daily_prices:
            continue
        
        timestamps = [p['timestamp'] for p in daily_prices]
        prices = [p['price'] for p in daily_prices]
        
        dates = []
        for ts in timestamps:
            ts_int = int(ts)
            if ts_int > 1e12:
                ts_int = ts_int // 1000
            try:
                date_str = datetime.fromtimestamp(ts_int).strftime('%Y-%m-%d')
                dates.append(date_str)
            except (OSError, ValueError, OverflowError):
                dates.append('Unknown')
        
        color = colors[idx % len(colors)]
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=prices,
            mode='lines',
            name=item_name,
            line=dict(color=color, width=2),
            hovertemplate='<b>%{x}</b><br>Price: %{y:,.0f} gp<extra></extra>'
        ))
    
    fig.update_layout(
        title={
            'text': 'Item Price Comparison',
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'font': dict(size=20, family='Arial', weight='bold')
        },
        xaxis_title='Date',
        yaxis_title='Price (gp)',
        hovermode='x unified',
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family='Arial', size=12),
        legend=dict(
            orientation='v',
            yanchor='top',
            y=0.99,
            xanchor='right',
            x=0.99
        ),
        margin=dict(l=60, r=60, t=80, b=60),
        height=600,
        width=1200
    )
    
    fig.update_xaxes(
        tickangle=45,
        tickformat='%b %d',
        showgrid=True,
        gridcolor='#e2e8f0'
    )
    
    fig.update_yaxes(
        tickformat=',.0f',
        showgrid=True,
        gridcolor='#e2e8f0'
    )
    
    image_path = os.path.join(output_dir, 'items_comparison_trend.png')
    pio.write_image(fig, image_path, width=1200, height=600, scale=2)
    print(f"Comparison graph saved to {image_path}")
    
    html_path = os.path.join(output_dir, 'items_comparison_trend.html')
    fig.write_html(html_path)
    print(f"Interactive HTML saved to {html_path}")
    
    if show_plot:
        fig.show()
    
    return image_path

def generate_item_trend(item_id: int, save_data: bool = True) -> Optional[str]:
    """Complete workflow: fetch data, save JSON, and generate graph"""
    print(f"Fetching price history for item {item_id}...")
    
    history_data = get_item_price_history(item_id)
    
    if not history_data:
        print(f"Failed to fetch price history for item {item_id}")
        return None
    
    if save_data:
        save_item_history_to_json(history_data)
    
    graph_path = create_price_trend_graph(history_data)
    
    return graph_path

if __name__ == '__main__':
    test_items = [2, 10, 15, 20]
    
    print("Generating price trend graphs...\n")
    
    histories = []
    for item_id in test_items:
        print(f"\nProcessing item {item_id}...")
        graph_path = generate_item_trend(item_id)
        
        history_data = get_item_price_history(item_id)
        if history_data:
            histories.append(history_data)
    
    if len(histories) > 1:
        print("\nGenerating comparison graph...")
        create_comparison_graph(histories)
    
    print("\nDone!")
