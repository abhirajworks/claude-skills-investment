"""Download a free Pexels photo by its id and log the credit.
  python3 pexels.py get <id> out.jpg [width] ["Photographer name"] ["short place or subject"]
How to find ids: web search "site:pexels.com <subject>" and take the number at the end of the photo URL
(https://www.pexels.com/photo/<slug>-<id>/). Open the page to confirm the photographer name.
Pexels License: free to use, no attribution required, but the report credits every photo anyway.
The direct file URL pattern is https://images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg?auto=compress&cs=tinysrgb&w=<width>
The host images.pexels.com must be allowed in the environment's network settings."""
import sys, os, urllib.request

def get(pid, out, width=1920, author='Pexels contributor', subject=''):
    url = f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w={width}'
    data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'ReportBuilder/1.0'}), timeout=90).read()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'wb').write(data)
    log = os.path.join(os.path.dirname(os.path.abspath(out)), 'credits.tsv')
    new = not os.path.exists(log)
    with open(log, 'a') as f:
        if new: f.write('file\tphotographer\tlicense\turl\n')
        name = author + (f' ({subject})' if subject else '')
        f.write(f'{os.path.basename(out)}\t{name}\tPexels License\thttps://www.pexels.com/photo/{pid}/\n')
    print(out, len(data), 'bytes')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] != 'get': print(__doc__); sys.exit(1)
    get(a[1], a[2], int(a[3]) if len(a) > 3 else 1920, a[4] if len(a) > 4 else 'Pexels contributor', a[5] if len(a) > 5 else '')
