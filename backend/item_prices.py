# backend/item_prices.py
import requests
import json
import os
from typing import Dict, Any, Optional, List

def get_item_mapping() -> Dict[int, str]:
    """Fetch the item ID to name mapping from OSRS API"""
    url = "https://secure.runescape.com/m=itemdb_oldschool/api/catalogue/items.json"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        if response.status_code == 200:
            data = response.json()
            item_mapping = {}
            for item in data.get('items', []):
                item_mapping[item['id']] = item['name']
            return item_mapping
        else:
            print(f"Error: Received status code {response.status_code}")
            return {}
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching item mapping: {e}")
        return {}

def parse_price_string(price_str: str) -> int:
    """Parse price string from OSRS API which may contain formatting like '- 7' or '+ 12%'"""
    if not price_str:
        return 0
    
    price_str = str(price_str).strip()
    
    if not price_str:
        return 0
    
    try:
        if price_str.startswith('-'):
            return -int(price_str[1:].strip().replace(',', '').replace('%', ''))
        elif price_str.startswith('+'):
            return int(price_str[1:].strip().replace(',', '').replace('%', ''))
        else:
            return int(price_str.replace(',', '').replace('%', ''))
    except ValueError:
        return 0

def get_item_price(item_id: int) -> Optional[Dict[str, Any]]:
    """Fetch current price data for a specific item from OSRS API"""
    url = f"https://secure.runescape.com/m=itemdb_oldschool/api/catalogue/detail.json?item={item_id}"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        if response.status_code == 200:
            data = response.json()
            item_data = data.get('item', {})
            
            current_price_str = item_data.get('current', {}).get('price', '0')
            today_price_str = item_data.get('today', {}).get('price', '0')
            
            current_price = parse_price_string(current_price_str)
            today_price = parse_price_string(today_price_str)
            
            price_info = {
                'item_id': item_id,
                'item_name': item_data.get('name', 'Unknown'),
                'current_price': current_price,
                'current_price_formatted': current_price,
                'today_price': today_price,
                'today_change': today_price - current_price,
                'today_change_percent': 0,
                'description': item_data.get('description', ''),
                'members': item_data.get('members', False),
                'stackable': item_data.get('stackable', False),
                'noteable': item_data.get('noteable', False),
                'category': item_data.get('category', '')
            }
            
            if price_info['current_price'] > 0:
                price_info['today_change_percent'] = (
                    (price_info['today_price'] - price_info['current_price']) / 
                    price_info['current_price'] * 100
                )
            
            return price_info
        else:
            print(f"Error: Received status code {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching price for item {item_id}: {e}")
        return None

def get_item_price_history(item_id: int, days: int = 180) -> Optional[Dict[str, Any]]:
    """Fetch price history for an item from OSRS API"""
    url = f"https://secure.runescape.com/m=itemdb_oldschool/api/graph/{item_id}.json"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        if response.status_code == 200:
            data = response.json()
            
            price_history = {
                'item_id': item_id,
                'daily_prices': [],
                'summary': {}
            }
            
            daily_data = data.get('daily', {})
            for timestamp, price in sorted(daily_data.items(), key=lambda x: int(x[0])):
                price_history['daily_prices'].append({
                    'timestamp': int(timestamp),
                    'price': price
                })
            
            if price_history['daily_prices']:
                prices = [p['price'] for p in price_history['daily_prices']]
                price_history['summary'] = {
                    'min_price': min(prices),
                    'max_price': max(prices),
                    'avg_price': sum(prices) / len(prices),
                    'current_price': prices[-1] if prices else 0,
                    'data_points': len(prices)
                }
            
            return price_history
        else:
            print(f"Error: Received status code {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching price history for item {item_id}: {e}")
        return None

def save_item_price_to_json(price_data: Dict[str, Any], output_dir: str = 'backend/item_prices_data'):
    """Save item price data to JSON file"""
    os.makedirs(output_dir, exist_ok=True)
    
    item_id = price_data.get('item_id', 'unknown')
    file_path = os.path.join(output_dir, f'item_{item_id}_price.json')
    
    with open(file_path, 'w') as json_file:
        json.dump(price_data, json_file, indent=4)
    
    print(f"Price data saved to {file_path}")

def save_item_history_to_json(history_data: Dict[str, Any], output_dir: str = 'backend/item_prices_data'):
    """Save item price history to JSON file"""
    os.makedirs(output_dir, exist_ok=True)
    
    item_id = history_data.get('item_id', 'unknown')
    file_path = os.path.join(output_dir, f'item_{item_id}_history.json')
    
    with open(file_path, 'w') as json_file:
        json.dump(history_data, json_file, indent=4)
    
    print(f"Price history saved to {file_path}")

def get_multiple_item_prices(item_ids: List[int]) -> List[Dict[str, Any]]:
    """Fetch prices for multiple items"""
    prices = []
    for item_id in item_ids:
        price_data = get_item_price(item_id)
        if price_data:
            prices.append(price_data)
    return prices

if __name__ == '__main__':
    test_items = [2, 10, 15, 20]
    
    print("Fetching item prices...")
    for item_id in test_items:
        price_data = get_item_price(item_id)
        if price_data:
            print(f"\nItem: {price_data['item_name']} (ID: {item_id})")
            print(f"Current Price: {price_data['current_price']:,} gp")
            print(f"Today's Change: {price_data['today_change']:,} gp ({price_data['today_change_percent']:.2f}%)")
            
            save_item_price_to_json(price_data)
            
            history_data = get_item_price_history(item_id)
            if history_data:
                print(f"Price History: {len(history_data['daily_prices'])} data points")
                print(f"Min: {history_data['summary']['min_price']:,} gp")
                print(f"Max: {history_data['summary']['max_price']:,} gp")
                print(f"Avg: {history_data['summary']['avg_price']:,.0f} gp")
                
                save_item_history_to_json(history_data)
        else:
            print(f"\nFailed to fetch data for item {item_id}")
