#!/usr/bin/env python3
"""
XHTTP Stats Tracker
Tracks user data usage from Xray stats API
"""

import json
import os
import subprocess
import time
from datetime import datetime

USERS_DIR = "/etc/xhttp-users"
STATE_FILE = "/etc/xhttp-installer/info.env"
XRAY_API_PORT = 10085

def get_xray_stats():
    """Get stats from Xray API"""
    try:
        # Use xray ctl command to get stats
        result = subprocess.run(
            ['xray', 'api', 'stats', '--server=127.0.0.1:10085'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            return json.loads(result.stdout)
    except Exception as e:
        print(f"Error getting stats: {e}")
    return None

def update_user_stats():
    """Update user stats from Xray"""
    if not os.path.exists(USERS_DIR):
        return
    
    stats = get_xray_stats()
    if not stats:
        print("Could not get Xray stats")
        return
    
    # Load current user data
    users = {}
    for filename in os.listdir(USERS_DIR):
        if filename.endswith('.json'):
            filepath = os.path.join(USERS_DIR, filename)
            with open(filepath) as f:
                user = json.load(f)
                users[user['uuid']] = {
                    'data': user,
                    'filepath': filepath
                }
    
    # Parse stats and update user usage
    if 'stat' in stats:
        for stat in stats['stat']:
            if 'name' in stat and 'value' in stat:
                # Parse stat name like "user>>>user_10gb@xhttp.local>>>traffic>>>uplink"
                parts = stat['name'].split('>>>')
                if len(parts) >= 3:
                    email = parts[0].split('@')[0] if '@' in parts[0] else parts[0]
                    direction = parts[2]  # uplink or downlink
                    
                    # Find user by email
                    for uuid, user_info in users.items():
                        if user_info['data']['name'] == email:
                            current_used = user_info['data']['used_bytes']
                            user_info['data']['used_bytes'] += stat['value']
                            
                            # Save updated data
                            with open(user_info['filepath'], 'w') as f:
                                json.dump(user_info['data'], f, indent=2)
                            
                            print(f"Updated {email}: +{stat['value']} bytes ({direction})")
                            break
    
    print("Stats update completed")

if __name__ == '__main__':
    update_user_stats()
