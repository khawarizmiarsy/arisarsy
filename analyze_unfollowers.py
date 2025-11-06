#!/usr/bin/env python3
"""
Script untuk menganalisis data Instagram dan menemukan siapa yang unfollow
"""

import re
from html.parser import HTMLParser
from collections import defaultdict

class InstagramHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.users = []
        self.current_link = None
        self.in_link = False
        
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.in_link = True
            for attr, value in attrs:
                if attr == 'href':
                    self.current_link = value
                    
    def handle_endtag(self, tag):
        if tag == 'a':
            self.in_link = False
            self.current_link = None
            
    def handle_data(self, data):
        if self.in_link and self.current_link:
            # Ekstrak username dari link Instagram
            if 'instagram.com' in self.current_link:
                username = data.strip()
                if username and username not in self.users:
                    self.users.append(username)

def parse_instagram_html(file_path):
    """Parse file HTML Instagram dan ekstrak daftar username"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Ekstrak username dari link Instagram menggunakan regex
        # Format: https://www.instagram.com/_u/username atau https://www.instagram.com/username
        pattern = r'https://www\.instagram\.com/(?:_u/)?([^/"<>]+)'
        matches = re.findall(pattern, content)
        
        # Filter dan bersihkan username
        usernames = []
        for username in matches:
            # Bersihkan karakter yang tidak diinginkan
            username = username.strip().rstrip('<>')
            if username and username not in usernames:
                usernames.append(username)
        
        return usernames
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
        return []

def main():
    print("=" * 60)
    print("ANALISIS INSTAGRAM UNFOLLOWERS")
    print("=" * 60)
    print()
    
    # Parse followers
    print("📊 Membaca data followers...")
    followers = []
    followers.extend(parse_instagram_html('/vercel/sandbox/uploads/connections/followers_and_following/followers_1.html'))
    followers.extend(parse_instagram_html('/vercel/sandbox/uploads/connections/followers_and_following/followers_2.html'))
    followers = list(set(followers))  # Remove duplicates
    
    print(f"✓ Total followers: {len(followers)}")
    
    # Parse following
    print("📊 Membaca data following...")
    following = parse_instagram_html('/vercel/sandbox/uploads/connections/followers_and_following/following.html')
    following = list(set(following))  # Remove duplicates
    
    print(f"✓ Total following: {len(following)}")
    print()
    
    # Cari yang tidak follow back (unfollowers)
    unfollowers = [user for user in following if user not in followers]
    unfollowers.sort()
    
    # Cari yang follow tapi tidak di-follow back
    not_following_back = [user for user in followers if user not in following]
    not_following_back.sort()
    
    # Tampilkan hasil
    print("=" * 60)
    print("🚫 ORANG YANG ANDA FOLLOW TAPI TIDAK FOLLOW BACK")
    print("=" * 60)
    print(f"Total: {len(unfollowers)} orang")
    print()
    
    if unfollowers:
        for i, user in enumerate(unfollowers, 1):
            print(f"{i:3d}. {user}")
    else:
        print("Tidak ada! Semua orang yang Anda follow juga follow back 🎉")
    
    print()
    print("=" * 60)
    print("📊 STATISTIK")
    print("=" * 60)
    print(f"Total Followers:        {len(followers)}")
    print(f"Total Following:        {len(following)}")
    print(f"Not Following Back:     {len(unfollowers)}")
    print(f"Fans (follow tapi tidak di-follow): {len(not_following_back)}")
    print(f"Mutual Followers:       {len(followers) - len(not_following_back)}")
    print()
    
    # Simpan hasil ke file
    with open('/vercel/sandbox/unfollowers_report.txt', 'w', encoding='utf-8') as f:
        f.write("LAPORAN INSTAGRAM UNFOLLOWERS\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total Followers: {len(followers)}\n")
        f.write(f"Total Following: {len(following)}\n")
        f.write(f"Not Following Back: {len(unfollowers)}\n\n")
        f.write("DAFTAR ORANG YANG TIDAK FOLLOW BACK:\n")
        f.write("-" * 60 + "\n")
        for i, user in enumerate(unfollowers, 1):
            f.write(f"{i}. {user}\n")
    
    print("✓ Laporan lengkap disimpan di: unfollowers_report.txt")
    print()

if __name__ == "__main__":
    main()
