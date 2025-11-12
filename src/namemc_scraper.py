"""
NameMC Scraper - Automatically import username drops
"""
import requests
import re
import json
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from pathlib import Path


class NameMCScraper:
    """Scrape username drops from NameMC"""
    
    def __init__(self):
        self.base_url = "https://namemc.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def search_usernames(self, query="", page=1):
        """
        Search for usernames on NameMC
        
        Args:
            query: Search query (e.g., "zzz" for short names)
            page: Page number
            
        Returns:
            List of username dictionaries with drop times
        """
        url = f"{self.base_url}/minecraft-names"
        
        params = {}
        if query:
            params['q'] = query
        if page > 1:
            params['page'] = page
        
        print(f"[*] Fetching NameMC: {url} (query='{query}', page={page})")
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            usernames = []
            
            # Find all username cards
            cards = soup.find_all('div', class_='card')
            
            for card in cards:
                try:
                    username_data = self._parse_username_card(card)
                    if username_data:
                        usernames.append(username_data)
                except Exception as e:
                    print(f"[!] Error parsing card: {e}")
                    continue
            
            print(f"[+] Found {len(usernames)} usernames")
            return usernames
            
        except requests.exceptions.RequestException as e:
            print(f"[!] Error fetching NameMC: {e}")
            return []
    
    def _parse_username_card(self, card):
        """Parse individual username card"""
        
        # Get username
        username_elem = card.find('a', href=re.compile(r'/name/'))
        if not username_elem:
            return None
        
        username = username_elem.text.strip()
        
        # Get drop time
        time_elem = card.find('time')
        if not time_elem:
            return None
        
        datetime_str = time_elem.get('datetime')
        if not datetime_str:
            return None
        
        # Parse drop time
        try:
            drop_time = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        except:
            return None
        
        # Check if it's actually dropping (not already taken)
        status_elem = card.find('span', class_='badge')
        if status_elem and 'available soon' not in status_elem.text.lower():
            return None  # Not dropping
        
        # Get searches (popularity indicator)
        searches = 0
        search_elem = card.find('div', string=re.compile(r'searches'))
        if search_elem:
            search_match = re.search(r'(\d+)', search_elem.text)
            if search_match:
                searches = int(search_match.group(1))
        
        return {
            'username': username,
            'drop_time': drop_time.isoformat(),
            'searches': searches,
            'length': len(username),
            'source': 'namemc'
        }
    
    def get_upcoming_drops(self, max_pages=5, query=""):
        """
        Get all upcoming drops from multiple pages
        
        Args:
            max_pages: Number of pages to scan
            query: Search filter
            
        Returns:
            List of all found usernames
        """
        all_usernames = []
        
        for page in range(1, max_pages + 1):
            usernames = self.search_usernames(query=query, page=page)
            
            if not usernames:
                break  # No more results
            
            all_usernames.extend(usernames)
        
        return all_usernames
    
    def filter_by_criteria(self, usernames, min_length=3, max_length=16, 
                          min_searches=0, hours_ahead=24):
        """
        Filter usernames by criteria
        
        Args:
            usernames: List of username dicts
            min_length: Minimum username length
            max_length: Maximum username length
            min_searches: Minimum search count (popularity)
            hours_ahead: Only include drops within this many hours
            
        Returns:
            Filtered list
        """
        filtered = []
        cutoff_time = datetime.now() + timedelta(hours=hours_ahead)
        
        for user in usernames:
            # Check length
            if user['length'] < min_length or user['length'] > max_length:
                continue
            
            # Check popularity
            if user['searches'] < min_searches:
                continue
            
            # Check time
            drop_time = datetime.fromisoformat(user['drop_time'])
            if hours_ahead > 0 and drop_time > cutoff_time:
                continue
            
            # Check if drop time is in the past
            if drop_time < datetime.now():
                continue
            
            filtered.append(user)
        
        return filtered
    
    def assign_priorities(self, usernames):
        """
        Automatically assign priorities based on username quality
        
        Shorter names = higher priority
        More searches = higher priority
        """
        for user in usernames:
            # Base priority on length (3-char = 10, 4-char = 9, etc.)
            priority = max(1, 13 - user['length'])
            
            # Bonus for popularity
            if user['searches'] > 1000:
                priority += 3
            elif user['searches'] > 500:
                priority += 2
            elif user['searches'] > 100:
                priority += 1
            
            user['priority'] = priority
        
        # Sort by priority (highest first)
        usernames.sort(key=lambda x: x['priority'], reverse=True)
        
        return usernames
    
    def export_to_targets(self, usernames, filepath="config/targets.json", 
                         merge=True, enabled=False):
        """
        Export usernames to targets.json
        
        Args:
            usernames: List of username dicts
            filepath: Path to targets file
            merge: Merge with existing targets
            enabled: Enable targets by default
        """
        
        # Load existing targets if merging
        existing_targets = []
        if merge:
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    existing_targets = data.get('targets', [])
            except:
                pass
        
        # Convert to target format
        new_targets = []
        existing_usernames = {t['username'].lower() for t in existing_targets}
        
        for user in usernames:
            # Skip if already exists
            if user['username'].lower() in existing_usernames:
                print(f"[*] Skipping duplicate: {user['username']}")
                continue
            
            target = {
                'username': user['username'],
                'drop_time': user['drop_time'],
                'priority': user.get('priority', 1),
                'enabled': enabled,
                'notes': f"NameMC: {user['searches']} searches, {user['length']} chars"
            }
            
            new_targets.append(target)
        
        # Merge and save
        all_targets = existing_targets + new_targets
        
        # Create directory if needed
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump({'targets': all_targets}, f, indent=2)
        
        print(f"\n[+] Exported {len(new_targets)} new targets to {filepath}")
        print(f"[+] Total targets: {len(all_targets)}")
        
        return len(new_targets)


def interactive_import():
    """Interactive CLI for importing from NameMC"""
    
    print("="*60)
    print("  NameMC Target Importer")
    print("="*60)
    
    scraper = NameMCScraper()
    
    # Get search query
    print("\nSearch filters:")
    print("1. Short names (3-4 chars)")
    print("2. Custom search query")
    print("3. All upcoming drops")
    
    choice = input("\nSelect option (1-3): ").strip()
    
    query = ""
    if choice == "1":
        query = "zzz"  # Shows short names
        print(f"[*] Searching for short names...")
    elif choice == "2":
        query = input("Enter search query: ").strip()
    else:
        print("[*] Searching all upcoming drops...")
    
    # Get number of pages
    max_pages = input("\nHow many pages to scan? (1-10, default=3): ").strip()
    max_pages = int(max_pages) if max_pages.isdigit() else 3
    
    # Fetch usernames
    print(f"\n[*] Scanning {max_pages} pages...")
    usernames = scraper.get_upcoming_drops(max_pages=max_pages, query=query)
    
    if not usernames:
        print("[!] No usernames found")
        return
    
    print(f"\n[+] Found {len(usernames)} total usernames")
    
    # Apply filters
    print("\nFilters:")
    min_len = input("Minimum length (3-16, default=3): ").strip()
    min_len = int(min_len) if min_len.isdigit() else 3
    
    max_len = input("Maximum length (3-16, default=16): ").strip()
    max_len = int(max_len) if max_len.isdigit() else 16
    
    hours = input("Only drops within X hours (0=all, default=168): ").strip()
    hours = int(hours) if hours.isdigit() else 168  # 1 week default
    
    usernames = scraper.filter_by_criteria(
        usernames,
        min_length=min_len,
        max_length=max_len,
        hours_ahead=hours
    )
    
    print(f"\n[+] {len(usernames)} usernames after filtering")
    
    if not usernames:
        print("[!] No usernames match your criteria")
        return
    
    # Assign priorities
    usernames = scraper.assign_priorities(usernames)
    
    # Show preview
    print("\nTop 10 targets:")
    print("-" * 70)
    print(f"{'Name':<20} {'Drop Time':<25} {'Priority':<10} {'Searches'}")
    print("-" * 70)
    
    for user in usernames[:10]:
        drop_time = datetime.fromisoformat(user['drop_time']).strftime('%Y-%m-%d %H:%M:%S')
        print(f"{user['username']:<20} {drop_time:<25} {user['priority']:<10} {user['searches']}")
    
    if len(usernames) > 10:
        print(f"... and {len(usernames) - 10} more")
    
    # Confirm export
    print()
    confirm = input("Export to targets.json? (yes/no): ").strip().lower()
    
    if confirm in ['yes', 'y']:
        enabled = input("Enable all targets? (yes/no, default=no): ").strip().lower()
        enabled = enabled in ['yes', 'y']
        
        scraper.export_to_targets(
            usernames,
            filepath="config/targets.json",
            merge=True,
            enabled=enabled
        )
        
        print("\n[+] Import complete!")
    else:
        print("[*] Export cancelled")


if __name__ == "__main__":
    interactive_import()