"""마케팅 도서관 블로그 이미지 만들기

python3 scripts/blog_images.py blog/2026-12-02
  → blog/<날짜>/post.json 의 "images" 목록대로 PNG(1080×1080)를 만든다.

템플릿 (post.json images[].template)
  cover      : 표지. eyebrow, sub, title(2줄), site(포트폴리오 PC 화면)
  checkpoint : 남색 체크포인트. eyebrow, title, items(3~4개), bottom
  case       : 제작 사례. site, tag, title, sub (PC + 휴대폰 목업)
  insight    : 인사이트 인용. eyebrow, title, desc, box
  cta        : 카카오톡 문의 카드 (QR 포함). title, desc
글자 강조: [[파랑 글자]] 로 감싸면 포인트 파랑색. 줄바꿈은 \n
"""
import base64, html, io, json, os, re, sys
import qrcode
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVY, GREEN, LIGHT = '#152541', '#4F7DF3', '#F2F3F5'  # GREEN은 이름만 남은 포인트색(파랑)
KAKAO = 'https://pf.kakao.com/_Qsepn/chat'
FONT = 'file://' + os.path.join(R, 'node_modules/pretendard/dist/web/static/pretendard.css')


def b64(path):
    with open(path, 'rb') as f:
        ext = 'png' if path.endswith('png') else 'jpeg'
        return f'data:image/{ext};base64,' + base64.b64encode(f.read()).decode()


ICON_NAVY = b64(os.path.join(R, 'assets/brand/mktlib_symbol_navy.png'))
ICON_WHITE = b64(os.path.join(R, 'assets/brand/mktlib_symbol_white.png'))


def t(s):
    """[[강조]] → 초록, \n → 줄바꿈"""
    s = html.escape(s)
    s = re.sub(r'\[\[(.+?)\]\]', r'<em>\1</em>', s)
    return s.replace('\n', '<br>')


def logo(color):
    icon = ICON_WHITE if color.upper() == '#FFFFFF' else ICON_NAVY
    return f'<div class="logo"><img src="{icon}"><span style="color:{color}">마케팅 도서관</span></div>'


def site_img(site, name='desktop.jpg'):
    return b64(os.path.join(R, 'assets/sites', site, name))


BASE = f"""<link rel="stylesheet" href="{FONT}"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1080px;font-family:Pretendard,sans-serif;letter-spacing:-0.02em;word-break:keep-all;overflow:hidden}}
em{{font-style:normal;color:{GREEN}}}
.logo{{display:flex;align-items:center;gap:12px}}.logo img{{height:58px}}.logo span{{font-size:46px;font-weight:700;letter-spacing:-0.03em}}
.eb{{font-size:26px;font-weight:600;letter-spacing:.18em;color:{GREEN}}}
</style>"""


def cover(d):
    return BASE + f"""<body style="background:{LIGHT};padding:70px 80px">
<div style="display:flex;justify-content:center">{logo(NAVY)}</div>
<div style="position:relative;margin:56px 10px 0 0;height:440px">
 <div style="position:absolute;left:30px;top:30px;right:-10px;bottom:-26px;border:5px solid {NAVY}"></div>
 <img src="{site_img(d['site'])}" style="position:absolute;left:0;top:0;width:880px;height:440px;object-fit:cover;object-position:top">
</div>
<div class="eb" style="margin-top:78px">{t(d.get('eyebrow', 'MARKETING LIBRARY · HOMEPAGE'))}</div>
<div style="font-size:40px;font-weight:600;color:#4A5160;margin-top:18px;letter-spacing:.06em">{t(d['sub'])}</div>
<div style="font-size:92px;font-weight:800;line-height:1.18;color:{NAVY};margin-top:14px;letter-spacing:.02em">{t(d['title'])}</div>
</body>"""


def checkpoint(d):
    rows = ''.join(f"""<div style="display:flex;gap:40px;align-items:center;border-top:2px solid #3A4050;padding:34px 0">
 <b style="color:{GREEN};font-size:40px;font-weight:800">{i:02d}</b><span style="color:#fff;font-size:42px;font-weight:700">{t(x)}</span></div>"""
                   for i, x in enumerate(d['items'], 1))
    return BASE + f"""<body style="background:{NAVY};padding:90px 110px">
{logo('#FFFFFF')}
<div class="eb" style="margin-top:56px">{t(d.get('eyebrow', 'CHECK POINT'))}</div>
<div style="font-size:84px;font-weight:800;line-height:1.25;color:#fff;margin:18px 0 48px">{t(d['title'])}</div>
{rows}<div style="border-top:2px solid #3A4050"></div>
<div style="margin-top:64px;border-left:8px solid {GREEN};padding-left:24px;color:#fff;font-size:38px;font-weight:700">{t(d['bottom'])}</div>
</body>"""


def case(d):
    s = d['site']
    return BASE + f"""<body style="background:{LIGHT}">
<div style="height:600px;padding:64px 90px 0;position:relative">
 {logo(NAVY)}
 <div style="position:absolute;left:90px;top:170px;width:760px;border-radius:14px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.18);background:#fff">
  <div style="height:34px;background:#E4E6EA;display:flex;gap:9px;align-items:center;padding-left:16px"><i style="width:12px;height:12px;border-radius:50%;background:#C5C8CE"></i><i style="width:12px;height:12px;border-radius:50%;background:#C5C8CE"></i><i style="width:12px;height:12px;border-radius:50%;background:#C5C8CE"></i></div>
  <img src="{site_img(s)}" style="display:block;width:760px;height:372px;object-fit:cover;object-position:top"></div>
 <div style="position:absolute;right:90px;top:250px;width:230px;height:470px;border-radius:34px;background:#111;padding:10px;box-shadow:0 20px 50px rgba(0,0,0,.25)">
  <img src="{site_img(s, 'm01.jpg')}" style="width:210px;height:450px;object-fit:cover;object-position:top;border-radius:26px;display:block"></div>
</div>
<div style="background:{NAVY};height:480px;padding:110px 90px 0">
 <span style="background:{GREEN};color:{NAVY};font-size:32px;font-weight:700;padding:10px 22px;border-radius:6px">{t(d.get('tag', '제작 사례'))}</span>
 <div style="font-size:72px;font-weight:800;line-height:1.25;color:#fff;margin-top:34px">{t(d['title'])}</div>
 <div style="font-size:36px;color:#C9CED8;margin-top:22px">{t(d['sub'])}</div>
</div></body>"""


def insight(d):
    q = f'font-family:Georgia,serif;font-size:220px;line-height:1;color:{GREEN};position:absolute;font-weight:700'
    return BASE + f"""<body style="background:{LIGHT};padding:70px">
<div style="position:relative;border:3px solid {NAVY};height:940px;display:flex;flex-direction:column;align-items:center;padding:56px 90px 0;text-align:center">
 <div style="{q};left:40px;top:70px">“</div><div style="{q};right:40px;bottom:-60px">”</div>
 {logo(NAVY)}
 <div class="eb" style="margin-top:120px">{t(d.get('eyebrow', 'MARKETING LIBRARY INSIGHT'))}</div>
 <div style="font-size:84px;font-weight:800;line-height:1.25;color:{NAVY};margin-top:26px">{t(d['title'])}</div>
 <div style="font-size:36px;color:#4A5160;line-height:1.6;margin-top:36px">{t(d['desc'])}</div>
 <div style="background:{NAVY};color:#fff;font-size:44px;font-weight:800;line-height:1.4;padding:30px 50px;margin-top:56px">{t(d['box'])}</div>
</div></body>"""


def cta(d):
    qr = qrcode.QRCode(border=1, box_size=12)
    qr.add_data(KAKAO)
    buf = io.BytesIO()
    qr.make_image(fill_color=NAVY, back_color='white').save(buf, format='PNG')
    qsrc = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    return BASE + f"""<body style="background:{NAVY};padding:90px 100px;text-align:center;display:flex;flex-direction:column;align-items:center">
{logo('#FFFFFF')}
<div class="eb" style="margin-top:60px">FREE CHECK</div>
<div style="font-size:78px;font-weight:800;line-height:1.28;color:#fff;margin-top:22px">{t(d.get('title', '우리 가게 홈페이지\n[[무료로 진단]]해 드려요'))}</div>
<div style="font-size:36px;color:#C9CED8;line-height:1.6;margin-top:30px">{t(d.get('desc', '카카오톡 채널 마케팅 도서관으로\n주소만 보내주세요'))}</div>
<div style="display:flex;gap:40px;align-items:center;margin-top:56px">
 <img src="{qsrc}" style="width:230px;height:230px;border-radius:12px">
 <div style="text-align:left"><div style="background:#FEE500;color:#191919;font-size:40px;font-weight:800;padding:24px 36px;border-radius:14px">카카오톡 상담하기</div>
 <div style="color:#C9CED8;font-size:28px;margin-top:16px">QR을 찍거나 본문 링크를 눌러 주세요</div></div>
</div></body>"""


T = dict(cover=cover, checkpoint=checkpoint, case=case, insight=insight, cta=cta)


def main(folder):
    spec = json.load(open(os.path.join(folder, 'post.json'), encoding='utf-8'))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1080}, device_scale_factor=1)
        for im in spec['images']:
            pg.set_content(T[im['template']](im), wait_until='networkidle')
            pg.wait_for_timeout(300)
            out = os.path.join(folder, im['file'])
            pg.screenshot(path=out, type='png')
            print('ok', out)
        b.close()


if __name__ == '__main__':
    main(sys.argv[1])
