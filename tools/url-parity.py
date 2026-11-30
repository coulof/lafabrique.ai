#!/usr/bin/env python3
"""Compare the live sitemap with the Hugo build. Usage: url-parity.py LIVE_SITEMAP public/sitemap.xml"""
import re, sys
from urllib.parse import urlparse

def urls(path):
    return sorted({urlparse(u).path for u in re.findall(r'<loc>(.*?)</loc>', open(path, encoding='utf-8').read())})

live, new = urls(sys.argv[1]), set(urls(sys.argv[2]))
posts = [u for u in live if re.match(r'^/blog/[^/]+/$', u) and not u.startswith(('/blog/archive', '/blog/category', '/blog/page'))]
miss_posts = [u for u in posts if u not in new]
other = [u for u in live if u not in posts]
miss_other = [u for u in other if u not in new]
print(f'live URLs: {len(live)}  new URLs: {len(new)}')
print(f'live posts: {len(posts)}  missing in new build: {len(miss_posts)}')
for u in miss_posts: print('  MISSING POST', u)
print(f'other live URLs: {len(other)}  missing in new build (need _redirects): {len(miss_other)}')
for u in miss_other: print('  NEEDS REDIRECT', u)
extra = sorted(u for u in new if u not in live and re.match(r'^/blog/[^/]+/$', u))
print(f'posts only in the new build: {len(extra)}')
for u in extra: print('  NEW', u)
sys.exit(1 if miss_posts else 0)
