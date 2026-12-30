"""마케팅 도서관 블로그 이미지 만들기

python3 scripts/blog_images.py blog/2026-12-02
  → blog/<날짜>/post.json 의 "images" 목록대로 PNG(1080×1080)를 만든다.

템플릿 (post.json images[].template)
  cover      : 표지. eyebrow, sub, title(2줄), site(포트폴리오 PC 화면)
  problem    : 남색 문제 3가지. title, items(3개), bottom (예전 글의 checkpoint와 같은 틀)
  case       : 예시로 만든 홈페이지. site, tag, title, sub (PC + 휴대폰 목업)
  scene      : 글을 여는 장면. label, title(2줄, 사장님의 속마음), desc(2줄). 실제 후기·상담처럼 쓰지 않는다
  step       : 해결 방법 1개를 요약. no(1~4), title(2줄), bad, good
  flow       : 손님이 문의하기까지의 순서. title(2줄), items(3개)
  insight    : 인사이트 인용. eyebrow, title, desc, box
  cta        : 카카오톡 문의 카드 (QR 포함). title, desc
  contact    : 글 앞부분 문의 배너(1080×330). 눌러서 카톡 상담으로 가는 이미지. title, sub
  portfolio  : 포트폴리오 사이트 배너(1080×520). 눌러서 사이트로 가는 이미지. site, label
이미지에 거는 링크는 blocks의 {"t":"img","file":...,"link":...} 에 적는다. 비워 두면 이 스크립트가
contact·cta → 카톡 채널, portfolio → assets/sites/sites.json 의 사이트 주소로 채워 post.json에 저장한다.
이미지 높이는 images[].height 로 바꿀 수 있다(기본 1080, contact 330, portfolio 520).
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


def problem(d):
    rows = ''.join(f"""<div style="display:flex;gap:40px;align-items:center;border-top:2px solid #3A4050;padding:34px 0">
 <b style="color:{GREEN};font-size:40px;font-weight:800">{i:02d}</b><span style="color:#fff;font-size:42px;font-weight:700">{t(x)}</span></div>"""
                   for i, x in enumerate(d['items'], 1))
    return BASE + f"""<body style="background:{NAVY};padding:90px 110px">
{logo('#FFFFFF')}
<div class="eb" style="margin-top:56px">{t(d.get('eyebrow', '이런 모습이 있습니다'))}</div>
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
 <span style="background:{GREEN};color:{NAVY};font-size:32px;font-weight:700;padding:10px 22px;border-radius:6px">{t(d.get('tag', '예시로 만든 홈페이지'))}</span>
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


def scene(d):
    return BASE + f"""<body style="background:{LIGHT};padding:80px 90px">
{logo(NAVY)}
<div style="font-size:34px;font-weight:700;color:#4A5160;margin-top:110px">{t(d.get('label', '이런 상황을 떠올려 보세요'))}</div>
<div style="position:relative;background:#fff;border-radius:36px;padding:70px 64px;margin-top:32px">
 <div style="font-size:76px;font-weight:800;line-height:1.35;color:{NAVY}">{t(d['title'])}</div>
 <i style="position:absolute;left:80px;bottom:-38px;border:20px solid transparent;border-top-color:#fff;border-left-color:#fff"></i>
</div>
<div style="font-size:40px;font-weight:600;line-height:1.55;color:#4A5160;margin-top:84px">{t(d['desc'])}</div>
</body>"""


def step(d):
    def row(mark, color, label, text):
        return f"""<div style="display:flex;gap:32px;align-items:center;background:#fff;border-radius:20px;padding:38px 40px;margin-top:28px">
 <b style="flex:none;width:76px;height:76px;border-radius:50%;background:{color};color:#fff;font-size:42px;display:flex;align-items:center;justify-content:center">{mark}</b>
 <div><div style="font-size:28px;font-weight:700;color:#4A5160">{label}</div><div style="font-size:44px;font-weight:800;color:{NAVY};margin-top:6px">{t(text)}</div></div></div>"""
    return BASE + f"""<body style="background:{LIGHT};padding:80px 90px">
{logo(NAVY)}
<div style="font-size:150px;font-weight:800;line-height:1;color:{GREEN};margin-top:64px">{int(d['no']):02d}</div>
<div style="font-size:84px;font-weight:800;line-height:1.25;color:{NAVY};margin:24px 0 48px">{t(d['title'])}</div>
{row('전', '#8A909C', d.get('bad_label', '흔한 모습'), d['bad'])}
{row('후', GREEN, d.get('good_label', '바꾼 모습'), d['good'])}
</body>"""


def flow(d):
    rows = f'<div style="color:{GREEN};font-size:44px;font-weight:800;line-height:1;padding:12px 0 12px 58px">↓</div>'.join(
        f"""<div style="display:flex;gap:34px;align-items:center;background:rgba(255,255,255,.08);border-radius:20px;padding:34px 40px">
 <b style="flex:none;width:76px;height:76px;border-radius:50%;background:{GREEN};color:#fff;font-size:38px;display:flex;align-items:center;justify-content:center">{i}</b>
 <span style="color:#fff;font-size:44px;font-weight:700">{t(x)}</span></div>""" for i, x in enumerate(d['items'], 1))
    return BASE + f"""<body style="background:{NAVY};padding:90px 100px">
{logo('#FFFFFF')}
<div style="font-size:84px;font-weight:800;line-height:1.25;color:#fff;margin:40px 0 44px">{t(d['title'])}</div>
{rows}</body>"""


def cta(d):
    qr = qrcode.QRCode(border=1, box_size=12)
    qr.add_data(KAKAO)
    buf = io.BytesIO()
    qr.make_image(fill_color=NAVY, back_color='white').save(buf, format='PNG')
    qsrc = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    return BASE + f"""<body style="background:{NAVY};padding:90px 100px;text-align:center;display:flex;flex-direction:column;align-items:center">
{logo('#FFFFFF')}
<div class="eb" style="margin-top:60px">CONTACT</div>
<div style="font-size:78px;font-weight:800;line-height:1.28;color:#fff;margin-top:22px">{t(d.get('title', '우리 가게 홈페이지\n[[카카오톡]]으로 상담하세요'))}</div>
<div style="font-size:36px;color:#C9CED8;line-height:1.6;margin-top:30px">{t(d.get('desc', '카카오톡 채널 마케팅 도서관으로\n업종만 알려 주세요'))}</div>
<div style="display:flex;gap:40px;align-items:center;margin-top:56px">
 <img src="{qsrc}" style="width:230px;height:230px;border-radius:12px">
 <div style="text-align:left"><div style="background:#FEE500;color:#191919;font-size:40px;font-weight:800;padding:24px 36px;border-radius:14px">카카오톡 상담하기</div>
 <div style="color:#C9CED8;font-size:28px;margin-top:16px">QR을 찍거나 이 이미지를 눌러 주세요</div></div>
</div></body>"""


def contact(d):
    return BASE + f"""<body style="background:{NAVY};height:330px;padding:0 70px;display:flex;align-items:center;justify-content:space-between">
<div>
 {logo('#FFFFFF')}
 <div style="font-size:50px;font-weight:800;line-height:1.3;color:#fff;margin-top:22px">{t(d.get('title', '홈페이지 문의는\n[[카카오톡]]으로 편하게'))}</div>
 <div style="font-size:28px;color:#C9CED8;margin-top:12px">{t(d.get('sub', '지금 쓰는 주소만 보내 주세요'))}</div>
</div>
<div style="background:#FEE500;color:#191919;font-size:36px;font-weight:800;padding:34px 36px;border-radius:16px;text-align:center;line-height:1.35;flex:none">카카오톡<br>상담하기 ›</div>
</body>"""


def portfolio(d):
    s = d['site']
    return BASE + f"""<body style="background:{LIGHT};height:520px;padding:50px 70px;position:relative">
{logo(NAVY)}
<div style="position:absolute;left:70px;top:150px;width:520px;border-radius:12px;overflow:hidden;box-shadow:0 16px 40px rgba(0,0,0,.18);background:#fff">
 <div style="height:28px;background:#E4E6EA;display:flex;gap:8px;align-items:center;padding-left:14px"><i style="width:10px;height:10px;border-radius:50%;background:#C5C8CE"></i><i style="width:10px;height:10px;border-radius:50%;background:#C5C8CE"></i><i style="width:10px;height:10px;border-radius:50%;background:#C5C8CE"></i></div>
 <img src="{site_img(s)}" style="display:block;width:520px;height:254px;object-fit:cover;object-position:top"></div>
<div style="position:absolute;left:640px;top:140px;width:370px">
 <div class="eb" style="font-size:22px">PORTFOLIO</div>
 <div style="font-size:44px;font-weight:800;line-height:1.3;color:{NAVY};margin-top:12px">{t(d.get('title', '직접 만든 사이트\n[[눌러서 보기]]'))}</div>
 <div style="background:{NAVY};color:#fff;font-size:30px;font-weight:800;padding:20px 28px;border-radius:12px;margin-top:26px;display:inline-block">{t(d.get('label', '사이트 열어보기 ›'))}</div>
 <div style="font-size:22px;color:#4A5160;margin-top:16px;line-height:1.5">{t(d.get('note', '포트폴리오로 제작한 예시 사이트입니다'))}</div>
</div>
</body>"""


T = dict(scene=scene, step=step, flow=flow, cover=cover, problem=problem, checkpoint=problem, case=case, insight=insight, cta=cta, contact=contact, portfolio=portfolio)
HEIGHT = dict(contact=330, portfolio=520)


def site_url(key):
    sites = json.load(open(os.path.join(R, 'assets/sites/sites.json'), encoding='utf-8'))
    u = sites[key]['url']
    return u if u.startswith('http') else 'https://' + u


def fill_links(spec):
    """contact·cta·portfolio 이미지 블록에 링크가 비어 있으면 채우고, 문의 배너가 빠졌으면 표지 다음에 넣는다. 바뀌면 True"""
    changed = False
    imgs = {im['file']: im for im in spec['images']}
    if not any(im['template'] == 'contact' for im in spec['images']):
        spec['images'].insert(0, {'file': '00_contact.png', 'template': 'contact'})
        imgs['00_contact.png'] = spec['images'][0]
        changed = True
    contact_file = next(im['file'] for im in spec['images'] if im['template'] == 'contact')
    if not any(b['t'] == 'img' and b['file'] == contact_file for b in spec['blocks']):
        spec['blocks'].insert(1, {'t': 'img', 'file': contact_file})     # 첫 이미지는 표지(대표 이미지)로 남긴다
        changed = True
    for b in spec['blocks']:
        if b['t'] != 'img' or b.get('link'):
            continue
        im = imgs.get(b['file'], {})
        tpl = im.get('template')
        if tpl in ('contact', 'cta'):
            b['link'] = KAKAO
        elif tpl == 'portfolio':
            b['link'] = site_url(im['site'])
        else:
            continue
        changed = True
    return changed


MAX_CHARS, MIN_IMAGES = 1500, 12     # 사장님 기준(2026-12-29): 본문 1500자 이하(공백 포함), 이미지는 많이
BANNED = re.compile(r'점검|체크|check|□|☑|✅', re.I)     # 점검표·체크리스트 내용은 쓰지 않는다(2026-12-29)


def check_rules(spec):
    """본문 글자 수(소제목 포함, 공백 포함, 해시태그 제외)와 이미지 장수가 기준에 맞는지 본다"""
    text = ''.join(html.unescape(re.sub(r'<[^>]+>', '', b.get('html') or b.get('text') or '')).replace('\n', '')
                   for b in spec['blocks'] if b['t'] in ('text', 'quote'))
    n = sum(b['t'] == 'img' for b in spec['blocks'])
    print(f'본문 {len(text)}자(공백 포함), 이미지 {n}장')
    bad = []
    if len(text) > MAX_CHARS:
        bad.append(f'본문이 {len(text) - MAX_CHARS}자 넘칩니다. {MAX_CHARS}자 이하로 줄이세요')
    if n < MIN_IMAGES:
        bad.append(f'이미지가 {MIN_IMAGES - n}장 모자랍니다. {MIN_IMAGES}장 이상 넣으세요')
    words = [spec['title'], *spec['tags'], text]
    words += [str(v) for im in spec['images'] for k, v in im.items() if k not in ('file', 'template')]
    hit = sorted({m for w in words for m in BANNED.findall(w)})
    if hit:
        bad.append('점검·체크 내용은 쓰지 않습니다. 이 말을 빼세요: ' + ', '.join(hit))
    if 'pf.kakao.com' in text:
        bad.append('글에 카톡 주소를 적지 않습니다. 위쪽 문의 배너 하나면 됩니다. 링크 줄을 빼세요')
    tpl = {im['file']: im['template'] for im in spec['images']}
    seen = False     # 문의 안내(＜ ... 문의하기 ＞)는 위쪽 문의 배너 앞에 한 번만(2026-12-30)
    for b in spec['blocks']:
        seen = seen or (b['t'] == 'img' and tpl.get(b['file']) == 'contact')
        if seen and b['t'] == 'text' and re.search(r'(＜|&lt;)[^＞&]*문의', b['html']):
            bad.append('글 아래쪽의 ＜ 문의하기 ＞ 문구를 빼세요')
    if any(im['template'] == 'checkpoint' for im in spec['images']):
        bad.append('template checkpoint 대신 problem을 쓰세요')
    unused = {im['file'] for im in spec['images']} ^ {b['file'] for b in spec['blocks'] if b['t'] == 'img'}
    if unused:
        bad.append('images와 blocks의 파일이 다릅니다: ' + ', '.join(sorted(unused)))
    return bad


def main(folder):
    path = os.path.join(folder, 'post.json')
    spec = json.load(open(path, encoding='utf-8'))
    if fill_links(spec):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(spec, f, ensure_ascii=False, indent=1)
            f.write('\n')
        print('post.json: 링크·문의 배너를 채웠습니다')
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1080}, device_scale_factor=1)
        for im in spec['images']:
            h = im.get('height') or HEIGHT.get(im['template'], 1080)
            pg.set_content(T[im['template']](im), wait_until='networkidle')
            pg.wait_for_timeout(300)
            out = os.path.join(folder, im['file'])
            pg.screenshot(path=out, type='png', clip={'x': 0, 'y': 0, 'width': 1080, 'height': h})
            print('ok', out)
        b.close()
    bad = check_rules(spec)
    if bad:
        sys.exit('기준에 맞지 않습니다. post.json을 고쳐 다시 실행하세요:\n- ' + '\n- '.join(bad))


if __name__ == '__main__':
    main(sys.argv[1])
