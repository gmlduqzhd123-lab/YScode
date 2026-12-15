# 사용: /usr/local/bin/python3 make-hub-fonts.py <YScode 폴더> <PretendardVariable.woff2>
#   (PretendardVariable.woff2 는 setup-tools.sh 의 $YS_FONT)
# 모음집 index.html 에 실제로 쓰인 글자만 남긴 글꼴 2개를 fonts/ 에 만든다.
#   fonts/pretendard-hub.woff2   본문(한글) Pretendard 가변 글꼴
#   fonts/noto-serif-kr-hub.woff2 제목 명조 Noto Serif KR 600~700 (Google Fonts text= 로 받음)
# 앱을 새로 넣거나 이름·설명을 바꾸면 다시 실행해야 새 글자가 같은 글꼴로 보인다(없으면 기기 글꼴로 대신 보임).
import os, sys, re, urllib.request, urllib.parse
from fontTools import subset

root, pret = sys.argv[1:3]
html = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
chars = set(html) | set(chr(c) for c in range(0x20, 0x7F)) | set('·…‘’“”–—→←↑↓•※○●□■△▲▽▼☆★')
chars = {c for c in chars if ord(c) >= 0x20 and c not in '  '}
out = os.path.join(root, 'fonts')
os.makedirs(out, exist_ok=True)

# 1) Pretendard: 쓰는 글자만 남김
dst = os.path.join(out, 'pretendard-hub.woff2')
opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.name_IDs = ['*']; opt.notdef_outline = True
f = subset.load_font(pret, opt); s = subset.Subsetter(opt); s.populate(unicodes=[ord(c) for c in chars]); s.subset(f); subset.save_font(f, dst, opt)
print('pretendard-hub.woff2', f'{os.path.getsize(dst)/1024:.0f}KB')

# 2) Noto Serif KR: Google Fonts 가 쓰는 글자만 담은 파일을 만들어 줌
text = ''.join(sorted(c for c in chars if not c.isspace() or c == ' '))
url = 'https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600..700&display=swap&text=' + urllib.parse.quote(text)
ua = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}
css = urllib.request.urlopen(urllib.request.Request(url, headers=ua)).read().decode()
srcs = re.findall(r'url\((https://[^)]+)\)', css)
if len(srcs) != 1:
    sys.exit(f'Noto Serif KR: 글꼴 주소를 {len(srcs)}개 받음(1개여야 함)')
dst = os.path.join(out, 'noto-serif-kr-hub.woff2')
open(dst, 'wb').write(urllib.request.urlopen(urllib.request.Request(srcs[0], headers=ua)).read())
print('noto-serif-kr-hub.woff2', f'{os.path.getsize(dst)/1024:.0f}KB', len(chars), 'chars')
