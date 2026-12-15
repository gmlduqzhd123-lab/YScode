# 사용: /usr/bin/python3 make-webp.py <YScode 폴더>
# covers/*.jpg 를 모음집 화면용 webp 두 가지로 만든다(이미 최신이면 건너뜀).
#   covers/<이름>.webp     1200px (추천 배너)
#   covers/<이름>-sm.webp   640px (분류 줄·바둑판 카드)
# jpg 원본은 공유 미리보기·og 이미지용으로 그대로 둔다. webp가 없으면 화면은 jpg로 대신 보여 준다.
import os, sys
from PIL import Image
root = sys.argv[1] if len(sys.argv) > 1 else '.'
d = os.path.join(root, 'covers')
before = after = 0
for f in sorted(os.listdir(d)):
    if not f.endswith('.jpg'):
        continue
    src = os.path.join(d, f)
    base = src[:-4]
    for out, w in ((base + '.webp', 1200), (base + '-sm.webp', 640)):
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
            continue
        im = Image.open(src).convert('RGB')
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(out, 'WEBP', quality=80, method=6)
    before += os.path.getsize(src)
    after += os.path.getsize(base + '-sm.webp')
print(f'covers: jpg {before/1024:.0f}KB -> 카드용 webp {after/1024:.0f}KB')
