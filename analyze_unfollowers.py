#!/usr/bin/env python3
"""
Script untuk menganalisis siapa saja yang unfollow Anda di Instagram
"""

import json
import re
from html.parser import HTMLParser
from pathlib import Path

class InstagramDataParser(HTMLParser):
    """Parser untuk file HTML Instagram"""
    
    def __init__(self):
        super().__init__()
        self.data = []
        self.current_data = {}
        self.in_link = False
        self.current_tag = None
        
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.in_link = True
            for attr, value in attrs:
                if attr == 'href':
                    self.current_data['profile_url'] = value
        self.current_tag = tag
    
    def handle_data(self, data):
        data = data.strip()
        if data and self.in_link:
            self.current_data['username'] = data
    
    def handle_endtag(self, tag):
        if tag == 'a' and self.in_link:
            self.in_link = False
            if 'username' in self.current_data:
                self.data.append(self.current_data.copy())
            self.current_data = {}

def extract_usernames_from_html(file_path):
    """Ekstrak username dari file HTML Instagram"""
    usernames = set()
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Cari semua link Instagram dengan pattern yang lebih spesifik
        import re
        # Pattern untuk mencari username dari URL Instagram format: https://www.instagram.com/_u/username
        pattern = r'href="https://www\.instagram\.com/_u/([^/"]+)"'
        matches = re.findall(pattern, content)
        
        for username in matches:
            if username:
                usernames.add(username)
                
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
    
    return usernames

def main():
    uploads_dir = Path('/vercel/sandbox/uploads')
    
    # Path ke file followers dan following
    followers_files = [
        uploads_dir / 'connections/followers_and_following/followers_1.html',
        uploads_dir / 'connections/followers_and_following/followers_2.html'
    ]
    following_file = uploads_dir / 'connections/followers_and_following/following.html'
    
    print("=" * 60)
    print("ANALISIS UNFOLLOWERS INSTAGRAM")
    print("=" * 60)
    print()
    
    # Ekstrak followers
    print("📊 Menganalisis data followers...")
    followers = set()
    for file_path in followers_files:
        if file_path.exists():
            users = extract_usernames_from_html(file_path)
            followers.update(users)
            print(f"   ✓ {file_path.name}: {len(users)} akun")
    
    print(f"\n✅ Total Followers: {len(followers)}")
    
    # Ekstrak following
    print("\n📊 Menganalisis data following...")
    following = set()
    if following_file.exists():
        following = extract_usernames_from_html(following_file)
        print(f"   ✓ {following_file.name}: {len(following)} akun")
    
    print(f"\n✅ Total Following: {len(following)}")
    
    # Cari yang tidak follow back (unfollowers)
    print("\n" + "=" * 60)
    print("HASIL ANALISIS")
    print("=" * 60)
    
    unfollowers = following - followers
    
    print(f"\n❌ Akun yang TIDAK follow back Anda: {len(unfollowers)}")
    print("-" * 60)
    
    if unfollowers:
        sorted_unfollowers = sorted(unfollowers)
        for i, username in enumerate(sorted_unfollowers, 1):
            print(f"{i:3d}. @{username}")
    else:
        print("Semua akun yang Anda follow, follow back Anda! 🎉")
    
    # Bonus: Akun yang follow Anda tapi tidak Anda follow back
    print(f"\n\n✅ Akun yang follow Anda tapi TIDAK Anda follow back: {len(followers - following)}")
    print("-" * 60)
    
    fans = followers - following
    if fans:
        sorted_fans = sorted(fans)
        # Tampilkan hanya 20 pertama jika terlalu banyak
        display_count = min(20, len(sorted_fans))
        for i, username in enumerate(sorted_fans[:display_count], 1):
            print(f"{i:3d}. @{username}")
        
        if len(sorted_fans) > display_count:
            print(f"\n... dan {len(sorted_fans) - display_count} akun lainnya")
    
    # Simpan hasil ke file
    output_file = uploads_dir / 'unfollowers_report.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("LAPORAN UNFOLLOWERS INSTAGRAM\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total Followers: {len(followers)}\n")
        f.write(f"Total Following: {len(following)}\n\n")
        f.write(f"Akun yang TIDAK follow back: {len(unfollowers)}\n")
        f.write("-" * 60 + "\n")
        for i, username in enumerate(sorted(unfollowers), 1):
            f.write(f"{i:3d}. @{username}\n")
        
        f.write(f"\n\nAkun yang follow Anda tapi tidak Anda follow back: {len(fans)}\n")
        f.write("-" * 60 + "\n")
        for i, username in enumerate(sorted(fans), 1):
            f.write(f"{i:3d}. @{username}\n")
    
    print(f"\n\n💾 Laporan lengkap disimpan di: {output_file}")
    print("=" * 60)

if __name__ == '__main__':
    main()
