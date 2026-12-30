"""A1 favicon: exact approved vector, colors, raster sizes, links and cache keys."""
from single_html import unbundle, PAGES as SINGLE_PAGES
from pathlib import Path
import re,hashlib,struct,base64,json
from xml.etree import ElementTree
ROOT=Path(__file__).resolve().parents[1]
approved=json.loads((ROOT/'_qa/favicon-a1-approved.json').read_text())
HASHES={'assets/favicon-a1-20261230.ico': '0b9d1e65b66866cefa6c0defe5a48c960aa434a2b4e1784a221d794be4fc1704', 'assets/favicon-a1-20261230.svg': 'e22fede4f1564466d541add264bf452f7b3d7ab0f542da72adb958f661eff3cf', 'assets/favicon-a1-20261230-16.png': '45b98e0f6fbb45a41f0980a5450df1ea5624ba0a933f5562545780fcaa2ebf10', 'assets/favicon-a1-20261230-32.png': '97c3a3de63c82a34b98669f4e1da6cfd7d74afb1e042fcdc6cf2de0c9939ecbd', 'assets/favicon-a1-20261230-apple.png': 'c881ae190c4a2303c2b3f5c7669f492eb444032f5ebdb98b4694aea8ee7e7537', 'favicon.ico': '0b9d1e65b66866cefa6c0defe5a48c960aa434a2b4e1784a221d794be4fc1704', 'apple-touch-icon.png': 'c881ae190c4a2303c2b3f5c7669f492eb444032f5ebdb98b4694aea8ee7e7537', 'assets/favicon.svg': 'e22fede4f1564466d541add264bf452f7b3d7ab0f542da72adb958f661eff3cf'}
for name,expected in HASHES.items():
    actual=(ROOT/name).read_bytes()
    assert hashlib.sha256(actual).hexdigest()==expected,name
svg=ElementTree.fromstring((ROOT/'assets/favicon-a1-20261230.svg').read_bytes())
assert [el.attrib.get('fill') for el in svg if el.tag.endswith(('rect','path'))]==['#D7E4D4','#244B40']
assert len([el for el in svg if el.tag.endswith('path')])==1
assert not any(el.tag.endswith(('text','image')) for el in svg.iter())
ico=(ROOT/'favicon.ico').read_bytes()
assert ico==(ROOT/'assets/favicon-a1-20261230.ico').read_bytes()
assert struct.unpack_from('<HHH',ico)==(0,1,2)
sizes=set()
for i in range(2):
    w,h,_,_,_,_,length,offset=struct.unpack_from('<BBBBHHII',ico,6+i*16)
    assert offset+length<=len(ico)
    assert ico[offset:offset+length]==(ROOT/f'assets/favicon-a1-20261230-{w}.png').read_bytes()
    sizes.add((w,h))
assert sizes=={(16,16),(32,32)}
for name,side in (('assets/favicon-a1-20261230-16.png',16),('assets/favicon-a1-20261230-32.png',32),('assets/favicon-a1-20261230-apple.png',180),('apple-touch-icon.png',180)):
    assert struct.unpack_from('>II',(ROOT/name).read_bytes(),16)==(side,side),name
for name,(_,block) in approved.items():
    raw=(ROOT/name).read_text()
    head=unbundle(raw).split('</head>',1)[0]
    assert head.count(block)==1,name
    assert len(re.findall(r'<link[^>]*rel="(?:icon|shortcut icon|apple-touch-icon)"',head))==5,name
    for url in re.findall(r'href="([^"]+)"',block):
        assert ((ROOT/name).parent/url).resolve().is_file(),(name,url)
    if name in SINGLE_PAGES:
        assert 'data:image/svg+xml;base64,' in raw and raw.count('data:image/png;base64,')>=2,name
    if name.startswith('mobile/') or name in ('mobile.html','mobile-contact.html','mobile-trend.html','resume.html'):
        assert head.index(block)<head.index('http-equiv="refresh"'),name
    print(name+': A1 favicon and Apple Touch Icon verified')
print('Favicon consistency PASS')
