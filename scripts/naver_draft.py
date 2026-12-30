"""캔블리 네이버 블로그 임시저장 자동화 (캔블리님 컴퓨터에서 실행)

하는 일: GitHub에 올라온 오늘 글(blog/<날짜>/post.json + 이미지)을 받아서
네이버 블로그 글쓰기 화면에 제목·본문·이미지를 넣고 [저장](임시저장)만 누른다. 발행은 절대 하지 않는다.

처음 한 번:  python3 naver_draft.py --login      ← 열린 창에서 캔블리님이 직접 네이버 로그인
매일(자동):  python3 naver_draft.py                ← 오늘 날짜 글을 임시저장
특정 날짜:   python3 naver_draft.py --date 2026-12-02 --watch   ← 화면을 보면서 실행(저장 전 확인)
이미지 링크: blocks의 img에 "link"가 있으면 네이버 편집기에서 이미지를 눌러 링크를 건다. 못 걸면 링크 한 줄을 대신 넣고 logs에 버튼 목록을 남긴다
이미지 정렬: 모든 이미지를 [가운데 정렬]로 맞추고, 본문을 다 넣은 뒤 한 장씩 확인해 logs에 남긴다

설정: 같은 폴더의 config.json  {"blog_id": "네이버 블로그 아이디"}
"""
import argparse, datetime, html, json, os, re, subprocess, sys, time, urllib.error, urllib.request

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

HOME = os.path.join(os.path.expanduser('~'), '.canbly')
PROFILE = os.path.join(HOME, 'naver-profile')     # 로그인 상태가 저장되는 전용 크롬 프로필
WORK = os.path.join(HOME, 'blog')
LOGS = os.path.join(HOME, 'logs')
RAW = 'https://raw.githubusercontent.com/canblyfeed/canbly-feed/main/blog/{date}/{name}'
SAVE_BTN = 'button[data-click-area="tpb.save"], button[class*="save_btn"]'
DRAFT_COUNT = 'button[data-click-area="tpb*s.count"], button[class*="save_count_btn"]'
KST = datetime.timezone(datetime.timedelta(hours=9))


def log(*a):
    os.makedirs(LOGS, exist_ok=True)
    line = datetime.datetime.now(KST).strftime('%m-%d %H:%M:%S ') + ' '.join(str(x) for x in a)
    print(line, flush=True)
    with open(os.path.join(LOGS, 'naver_draft.log'), 'a', encoding='utf-8') as f:
        f.write(line + '\n')


class SaveUnconfirmed(RuntimeError):
    """[저장]은 눌렀지만 목록에서 확인하지 못함. 처음부터 다시 하면 글이 겹칠 수 있어 재시도하지 않는다"""


def download_retry(date):
    """맥이 막 깨어나 인터넷이 아직 안 될 때를 대비해 1분 간격으로 다시 받는다"""
    for n in range(1, 11):
        try:
            return download(date)
        except urllib.error.HTTPError:
            raise                       # 404 = 오늘 글이 없음
        except (urllib.error.URLError, OSError) as e:
            if n == 10:
                raise
            log(f'인터넷 연결 안 됨({n}번째), 1분 뒤 다시 시도:', repr(e))
            time.sleep(60)


def download(date):
    """오늘 글과 이미지를 내려받는다"""
    d = os.path.join(WORK, date)
    os.makedirs(d, exist_ok=True)
    with urllib.request.urlopen(RAW.format(date=date, name='post.json'), timeout=30) as r:
        post = json.loads(r.read().decode('utf-8'))
    for b in post['blocks']:
        if b['t'] == 'img':
            p = os.path.join(d, b['file'])
            # 제한 시간이 없으면 맥이 잠들었다 깬 뒤 응답을 끝없이 기다린다(2026-12-25)
            with urllib.request.urlopen(RAW.format(date=date, name=b['file']), timeout=30) as r:
                data = r.read()
            with open(p, 'wb') as f:
                f.write(data)
    return post, d


def open_browser(p, headless=False):
    os.makedirs(PROFILE, exist_ok=True)
    opts = dict(user_data_dir=PROFILE, headless=headless, viewport={'width': 1400, 'height': 900}, locale='ko-KR',
                args=['--disable-blink-features=AutomationControlled'])
    try:
        ctx = p.chromium.launch_persistent_context(channel='chrome', **opts)   # 설치된 크롬 사용
    except Exception:
        ctx = p.chromium.launch_persistent_context(**opts)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin='https://blog.naver.com')
    return ctx


def editor_frame(page):
    """글쓰기 편집기가 들어 있는 프레임(구 주소는 mainFrame 안, 새 주소는 페이지 자체)"""
    for _ in range(40):
        for fr in [page.main_frame] + page.frames:
            try:
                if fr.locator('.se-documentTitle').count():
                    return fr
            except Exception:
                pass
        time.sleep(0.5)
    raise RuntimeError('글쓰기 편집기를 찾지 못했습니다 (로그인이 풀렸을 수 있습니다. --login 으로 다시 로그인하세요)')


def close_popups(fr):
    for sel in ['.se-popup-button-cancel', '.se-help-panel-close-button', 'button.se-popup-close-button']:
        try:
            loc = fr.locator(sel)
            if loc.count() and loc.first.is_visible():
                loc.first.click()
                time.sleep(0.5)
        except Exception:
            pass


def wait_popups(fr, seconds=8):
    """'작성 중인 글이 있습니다' 창은 편집기보다 늦게 뜰 때가 있어 잠시 지켜보며 닫는다([취소] = 새 글로 시작)"""
    end = time.time() + seconds
    while time.time() < end:
        close_popups(fr)
        time.sleep(0.5)


def norm(s):
    return ''.join(s.replace('\u200b', '').replace('\ufeff', '').split())     # 편집기가 넣는 보이지 않는 글자도 뺀다


def draft_titles_text(fr):
    """임시저장 목록을 열어 그 안의 글자를 읽고 닫는다. 목록을 못 열면 None"""
    btn = fr.locator(DRAFT_COUNT).first
    # 편집기 밖에서 새로 보이게 된 글자만 목록으로 본다(편집 중인 제목을 목록으로 착각하지 않게)
    snap = """() => [...document.querySelectorAll('li, [role="listitem"], [class*="layer_popup"]')]
      .filter(e => e.offsetParent !== null && !e.closest('.se-content, .se-documentTitle, .se-component'))
      .map(e => e.innerText || '')"""
    try:
        before = set(fr.evaluate(snap))
        btn.click(timeout=5000)
    except Exception as e:
        log('임시저장 목록을 열지 못함', repr(e))
        return None
    found = None
    for _ in range(10):
        time.sleep(0.5)
        new = [t for t in fr.evaluate(snap) if t not in before]
        if new:
            found = '\n'.join(new)
            time.sleep(0.5)     # 목록이 다 그려진 뒤 한 번 더 읽는다
            found += '\n' + '\n'.join(t for t in fr.evaluate(snap) if t not in before)
            break
    try:
        close = fr.locator('button[data-click-area="tpb*s.close"]').first
        if close.count() and close.is_visible():
            close.click(timeout=3000)
        else:
            btn.click(timeout=3000)
    except Exception:
        pass
    return found


def save_draft(fr, title):
    """[저장]을 누르고, 임시저장 목록에 이 제목이 실제로 있는지 확인한다. 없으면 다시 누른다(최대 3번)"""
    if not wait_uploads(fr):
        raise RuntimeError('사진 업로드가 끝나지 않아 저장하지 않았습니다')
    for n in range(1, 4):
        close_popups(fr)
        save = fr.locator(SAVE_BTN).first
        if not save.count():
            save = fr.get_by_role('button', name='저장', exact=True).first
        save.click(timeout=10000)
        time.sleep(4)
        text = draft_titles_text(fr)
        if text and norm(title) in norm(text):
            log(f'임시저장 목록에서 제목 확인({n}번째)')
            return
        log(f'임시저장 목록에 제목이 없음({n}번째). 목록:', repr((text or '')[:200]))
    dump_buttons(fr, '저장 확인 실패')
    raise SaveUnconfirmed('[저장]을 눌렀지만 임시저장 목록에서 글을 찾지 못했습니다. '
                       '글쓰기 화면에서 "이어서 작성"을 누르면 글이 남아 있을 수 있습니다')


def notify(msg):
    """맥 화면 알림 (실패를 모르고 지나가지 않게)"""
    if sys.platform == 'darwin':
        subprocess.run(['osascript', '-e', f'display notification {json.dumps(msg, ensure_ascii=False)} '
                        'with title "네이버 블로그 임시저장"'], check=False)


def keep_awake():
    """저장이 끝날 때까지 맥이 잠들지 않게 한다. 잠들면 중간에 몇 분씩 멈추고 버튼 누르기가 실패한다(2026-12-24).
    이 프로그램이 끝나면 저절로 풀린다. 덮개를 닫아 두면 막지 못한다"""
    if sys.platform != 'darwin':
        return
    try:
        subprocess.Popen(['caffeinate', '-u', '-t', '5'])                     # 화면을 켜서 완전히 깨운다
        subprocess.Popen(['caffeinate', '-i', '-s', '-w', str(os.getpid())])  # 끝날 때까지 잠자기 막기
    except OSError as e:
        log('잠자기 막기를 켜지 못함', repr(e))


def paste_html(page, fr, html):
    """본문 커서 위치에 HTML을 붙여넣는다 (굵게·줄바꿈 유지)"""
    ok = fr.evaluate("""(h) => {
      const t = document.activeElement || document.body;
      const dt = new DataTransfer();
      dt.setData('text/html', h);
      dt.setData('text/plain', h.replace(/<br\\s*\\/?>/g,'\\n').replace(/<\\/p>/g,'\\n').replace(/<[^>]+>/g,''));
      const ev = new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true});
      t.dispatchEvent(ev);
      return ev.defaultPrevented;
    }""", html)
    if not ok:  # 편집기가 붙여넣기를 받지 않으면 글자만 직접 입력
        txt = re.sub(r'<br\s*/?>', '\n', html)
        txt = re.sub(r'</p>', '\n', txt)
        txt = re.sub(r'<[^>]+>', '', txt)
        for line in txt.strip().split('\n'):
            page.keyboard.type(line)
            page.keyboard.press('Enter')
    time.sleep(0.8)


def paste_link(page, fr, html):
    """링크가 든 글을 넣고, 네이버가 뒤늦게 끼워 넣는 링크 카드를 기다린다. 카드가 생기면 True"""
    cards = fr.locator('.se-component.se-oglink').count()
    paste_html(page, fr, html)
    for _ in range(20):
        if fr.locator('.se-component.se-oglink').count() > cards:
            time.sleep(1.0)
            return True
        time.sleep(0.5)
    return False


def link_follows(blocks, i):
    """i번째 이미지 바로 다음 글에 같은 링크가 있으면 True (카드가 두 번 나오지 않게)"""
    nxt = blocks[i + 1] if i + 1 < len(blocks) else {}
    return nxt.get('t') == 'text' and blocks[i]['link'] in nxt.get('html', '')


def order_problems(blocks, comps):
    """넣으려던 순서(blocks)와 편집기에 실제로 들어간 것(comps: [종류, 글자])을 견주어 다른 곳을 돌려준다"""
    problems, pos = [], 0       # pos = 다음 블록을 찾기 시작할 편집기 칸
    for b in blocks:
        if b['t'] == 'img':
            kind, want, name = 'img', '', b['file']
        elif b['t'] == 'quote':
            kind, want, name = 'quote', norm(b['text']), b['text'].replace('\n', ' ')
        else:
            lines = [norm(html.unescape(re.sub(r'<[^>]+>', '', x))) for x in re.split(r'<br\s*/?>|</p>', b['html'])]
            lines = [x for x in lines if x]
            if not lines:
                continue
            kind, want, name = 'text', lines[0], lines[0][:25]
            hit = next((c[1] for c in comps[pos:] if c[0] == 'text' and want in norm(c[1])), None)
            if hit is not None:     # 첫 줄은 맞아도 뒷줄이 다른 곳으로 옮겨질 수 있다(2026-12-29)
                problems += [x[:25] for x in lines[1:] if x not in norm(hit)]
        for j in range(pos, len(comps)):
            if comps[j][0] == kind and want in norm(comps[j][1]):
                # 글은 한 칸에 이어 붙을 수 있어 같은 칸부터 다시 찾는다
                pos = j if kind == 'text' else j + 1
                break
        else:
            problems.append(name)
    return problems


def check_order(fr, blocks):
    """본문을 다 넣은 뒤, 인용구·글·사진이 원래 순서대로 들어갔는지 확인해 기록한다"""
    try:
        comps = fr.evaluate("""() => [...document.querySelectorAll('.se-component')]
          .filter(e => !e.parentElement.closest('.se-component') && !e.classList.contains('se-documentTitle'))
          .map(e => [e.classList.contains('se-image') ? 'img' : e.classList.contains('se-quotation') ? 'quote'
                     : e.classList.contains('se-text') ? 'text' : 'other', e.innerText || ''])""")
    except Exception as e:
        log('글 순서를 확인하지 못함', repr(e))
        return True
    bad = order_problems(blocks, comps)
    if bad:
        log('경고: 순서가 다르거나 빠진 곳:', ' / '.join(bad))
        log('편집기에 들어간 순서:', ' | '.join(k + ':' + norm(t)[:60] for k, t in comps))
    else:
        log('글 순서 확인: 인용구·글·사진이 원래 순서대로 들어감')
    return not bad


def to_end(page, fr):
    """본문 맨 끝 문단으로 커서 이동"""
    last = fr.locator('.se-component.se-text .se-text-paragraph').last
    # 가운데 정렬된 빈 문단은 깜빡이는 커서 막대가 한가운데를 가려 누를 수 없다(2026-12-29).
    # 왼쪽 끝도 가운데도 아닌 곳을 누르고, 그래도 가려지면 가려진 채로 누른다
    box = last.bounding_box() or {'width': 40, 'height': 20}
    pos = {'x': box['width'] * 0.25, 'y': box['height'] / 2}
    try:
        last.click(position=pos, timeout=5000)
    except PWTimeout:
        last.click(position=pos, force=True, timeout=5000)
    page.keyboard.press('End')
    page.keyboard.press('Control+End' if sys.platform != 'darwin' else 'Meta+ArrowDown')


def wait_uploads(fr, seconds=180):
    """앞 사진 업로드가 끝날 때까지 기다린다. 네이버는 자리만 먼저 만들고 뒤에서 올리는데,
    그동안은 [사진]을 눌러도 파일 창이 열리지 않는다(2026-12-25 화면 캡처로 확인).
    끝나면 True, 시간이 지나도 "업로드 준비 중입니다"가 남아 있으면 False"""
    quiet = 0
    end = time.time() + seconds
    while time.time() < end:
        busy = fr.evaluate("""() => {
          const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
          while (w.nextNode()) {
            const e = w.currentNode.parentElement;
            if (/(업로드|전송)\\s*(준비\\s*)?중/.test(w.currentNode.data) && e
                && !e.closest('.se-text, .se-quotation, .se-documentTitle, script, style')
                && e.getClientRects().length) return true;
          }
          return false;
        }""")
        quiet = 0 if busy else quiet + 1
        if quiet >= 3:      # 잠깐 사라진 것을 끝난 것으로 보지 않게 1.5초 연속 확인
            return True
        time.sleep(0.5)
    log('경고: 사진 업로드가 오래 걸립니다')
    return False


def add_image(page, fr, path):
    wait_uploads(fr)
    before = fr.locator('.se-component.se-image').count()
    btn = fr.locator('button.se-image-toolbar-button, button[data-name="image"]').first
    # [사진]을 눌러도 파일 창이 안 열릴 때가 있다(2026-12-22, 12-23). 잠시 뒤 다시 누른다
    for n in range(1, 5):
        try:
            with page.expect_file_chooser(timeout=8000) as fc:
                btn.click(timeout=8000)
            fc.value.set_files(path)
            break
        except PWTimeout:
            log(f'사진 창이 열리지 않음({n}번째):', os.path.basename(path))
            page.screenshot(path=os.path.join(LOGS, f'image_button_fail_{n}.png'))
            if n == 4:
                raise
            close_popups(fr)
            wait_uploads(fr)
            to_end(page, fr)
            time.sleep(3)
    for _ in range(60):  # 업로드 끝날 때까지
        if fr.locator('.se-component.se-image').count() > before:
            break
        time.sleep(0.5)
    else:
        raise RuntimeError(f'이미지 업로드가 끝나지 않았습니다: {os.path.basename(path)}')
    wait_uploads(fr)
    to_end(page, fr)


def dump_buttons(fr, tag):
    """링크 버튼을 못 찾았을 때, 지금 화면의 버튼 목록을 로그에 남긴다(다음에 선택자를 고치기 위한 기록)"""
    try:
        info = fr.evaluate("""() => [...document.querySelectorAll('button')]
          .filter(b => b.offsetParent !== null)
          .map(b => (b.getAttribute('data-name')||'') + '|' + (b.className||'').toString().slice(0,80) + '|' + (b.innerText||b.title||'').trim().slice(0,12))
          .slice(0, 80)""")
        log('버튼 목록(' + tag + '):', ' ; '.join(info))
    except Exception as e:
        log('버튼 목록을 읽지 못함', repr(e))


LINK_BTN = 'button[data-name="image-link"]'                 # 사진을 고르면 나오는 [링크]
LINK_INPUT = 'input.se-custom-layer-link-input'
LINK_APPLY = 'button.se-custom-layer-link-apply-button'


def open_link_layer(fr, comp):
    """사진을 골라 링크 입력창을 연다. 입력칸을 돌려준다"""
    comp.scroll_into_view_if_needed(timeout=5000)
    box = fr.locator(LINK_INPUT).last
    if not (box.count() and box.is_visible()):
        comp.locator('img').first.click(timeout=5000)
        time.sleep(0.8)
        fr.locator(LINK_BTN).first.click(timeout=5000)
    box.wait_for(state='visible', timeout=5000)
    return box


def close_link_layer(page, fr):
    """링크 입력창을 닫는다. 열린 채로 두면 다음 사진을 넣을 수 없다(2026-12-22)"""
    box = fr.locator(LINK_INPUT).last
    for how in ('버튼', 'Escape', '본문'):
        try:
            if not (box.count() and box.is_visible()):
                return True
            if how == '버튼':
                fr.locator(LINK_BTN).first.click(timeout=3000)
            elif how == 'Escape':
                page.keyboard.press('Escape')
            else:
                to_end(page, fr)
        except Exception:
            pass
        time.sleep(0.5)
    return not (box.count() and box.is_visible())


def set_image_link(page, fr, link):
    """방금 넣은 사진(맨 아래 사진)에 링크를 걸고, 입력창을 다시 열어 주소가 남아 있는지 확인한다.
    성공하면 True. 못 하면 False (호출한 쪽이 본문에 링크 한 줄을 대신 넣는다)"""
    comp = fr.locator('.se-component.se-image').last
    ok = False
    try:
        box = open_link_layer(fr, comp)
        box.fill(link, timeout=5000)
        fr.locator(LINK_APPLY).last.click(timeout=5000)
        time.sleep(1.0)
        close_link_layer(page, fr)
        to_end(page, fr)
        time.sleep(0.5)
        saved = open_link_layer(fr, comp).input_value(timeout=3000)
        ok = saved.strip().rstrip('/') == link.rstrip('/')
        if not ok:
            log('이미지 링크 확인 실패. 남아 있는 주소:', repr(saved[:100]))
    except Exception as e:
        log('이미지 링크 걸기 실패:', repr(e))
        dump_buttons(fr, '이미지 링크')
    if not close_link_layer(page, fr):
        log('경고: 링크 입력창이 닫히지 않았습니다')
    return ok


CENTER_BTN = 'button.se-align-group-toggle-toolbar-button'     # 사진을 고르면 나오는 [왼쪽·가운데·오른쪽 정렬]


def is_centered(comp):
    return comp.locator('.se-section-image.se-section-align-center').count() > 0


def center_image(page, fr, comp):
    """사진 하나를 골라 [가운데 정렬]을 누르고, 정말 가운데 정렬이 됐는지 확인한다. 됐으면 True.
    이미 가운데면 누르지 않는다. 실패해도 글 저장은 계속한다"""
    try:
        if is_centered(comp):
            return True
        comp.scroll_into_view_if_needed(timeout=5000)
        comp.locator('img').first.click(timeout=5000)
        time.sleep(0.8)
        fr.locator(CENTER_BTN).filter(has_text='가운데 정렬').first.click(timeout=5000)
        for _ in range(10):
            if is_centered(comp):
                return True
            time.sleep(0.3)
        log('가운데 정렬을 눌렀지만 확인되지 않음:', comp.locator('.se-section-image').first.get_attribute('class', timeout=3000))
    except Exception as e:
        log('가운데 정렬 실패:', repr(e))
        dump_buttons(fr, '가운데 정렬')
    return False


def center_all_images(page, fr):
    """본문을 다 넣은 뒤 모든 사진을 가운데 정렬한다. 글을 넣는 중간에 하면 그다음에 생기는 글까지
    가운데로 바뀌고 저장이 멈춘 것으로 보여(2026-12-29) 맨 마지막에 한 번에 한다"""
    try:
        comps = fr.locator('.se-component.se-image')
        total = comps.count()
        bad = [i + 1 for i in range(total) if not center_image(page, fr, comps.nth(i))]
        to_end(page, fr)
    except Exception as e:
        log('사진 정렬을 확인하지 못함', repr(e))
        return
    centered = fr.locator('.se-component.se-text .se-text-paragraph-align-center').count()
    if centered:
        log(f'참고: 가운데 정렬된 본문 문단이 {centered}개 있습니다')
    if bad:
        log(f'경고: 가운데 정렬이 안 된 사진: {total}장 중', ', '.join(f'{n}번째' for n in bad))
        notify(f'가운데 정렬이 안 된 사진이 {len(bad)}장 있습니다. 임시저장 글을 확인해 주세요')
    else:
        log(f'사진 {total}장 모두 가운데 정렬 확인')


def last_is_text_after(fr, comp):
    """comp(인용구) 뒤에 커서를 둘 본문 문단이 있는지"""
    return fr.evaluate("""(q) => {
      const ps = [...document.querySelectorAll('.se-component.se-text .se-text-paragraph')];
      const p = ps[ps.length - 1];
      return !!p && !!(q.compareDocumentPosition(p) & Node.DOCUMENT_POSITION_FOLLOWING);
    }""", comp.element_handle())


def add_quote(page, fr, text, cite=''):
    """네이버 편집기 [인용구]를 넣고 글을 입력한다. 버튼을 못 찾으면 굵은 문단으로 대신 넣는다"""
    def fallback(why):
        log('인용구 대신 일반 문단으로 넣음:', why)
        paste_html(page, fr, '<p><b>“' + text.replace('\n', '<br>') + '”</b></p>')

    btn = fr.locator('button[data-name="quotation"], button.se-insert-quotation-default-toolbar-button').first
    if not btn.count():
        return fallback('인용구 버튼 없음')
    before = fr.locator('.se-component.se-quotation').count()
    btn.click()
    for _ in range(20):
        if fr.locator('.se-component.se-quotation').count() > before:
            break
        time.sleep(0.5)
    else:
        return fallback('인용구가 생기지 않음')
    time.sleep(0.5)
    q = fr.locator('.se-component.se-quotation').last
    q.locator('.se-quote .se-text-paragraph, .se-text-paragraph').first.click()
    lines = text.split('\n')
    for i, line in enumerate(lines):
        page.keyboard.type(line, delay=10)
        if i < len(lines) - 1:
            page.keyboard.press('Enter')
    if cite and q.locator('.se-cite .se-text-paragraph').count():
        q.locator('.se-cite .se-text-paragraph').first.click()
        page.keyboard.type(cite, delay=10)
    time.sleep(0.5)
    # 인용구 밖으로 나가기. 새 인용구 뒤에는 문단이 없어서, 그냥 붙여넣으면 다음 글의 첫 줄이
    # 인용구 안에 들어간다(2026-12-26). 본문 맨 아래 버튼을 눌러 새 문단을 만든다
    if not last_is_text_after(fr, q):
        try:
            fr.locator('.se-canvas-bottom button, button.se-canvas-bottom-button').first.click(timeout=5000)
            time.sleep(0.5)
        except Exception as e:
            log('본문 아래 버튼을 누르지 못함', repr(e))
    if not last_is_text_after(fr, q):
        q.locator('.se-text-paragraph').last.click()
        page.keyboard.press('End')
        for _ in range(3):
            page.keyboard.press('ArrowDown')
            time.sleep(0.3)
            if last_is_text_after(fr, q):
                break
        else:
            log('경고: 인용구 뒤에 새 문단을 만들지 못했습니다')
            return      # 순서가 틀어졌는지는 본문을 다 넣은 뒤 check_order가 확인한다
    to_end(page, fr)


def write_draft(date, watch=False, last=False):
    cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json'), encoding='utf-8'))
    done = os.path.join(HOME, 'done', date)
    if os.path.exists(done) and not watch:
        log(date, '이미 임시저장한 글입니다. 건너뜁니다')
        return
    post, d = download_retry(date)
    log(date, '글 받음:', post['title'])
    for b in post['blocks']:
        if b['t'] == 'text':        # 편집기가 &lt; &gt; 를 글자 그대로 보여 준다(2026-12-29). 모양이 같은 전각 괄호로 바꾼다
            b['html'] = b['html'].replace('&lt;', '＜').replace('&gt;', '＞')
    with sync_playwright() as p:
        ctx = open_browser(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(f"https://blog.naver.com/{cfg['blog_id']}?Redirect=Write&", wait_until='domcontentloaded')
        fr = editor_frame(page)
        wait_popups(fr)
        # 제목
        fr.locator('.se-documentTitle .se-text-paragraph').first.click()
        page.keyboard.type(post['title'], delay=20)
        # 본문
        fr.locator('.se-component.se-text .se-text-paragraph').first.click()
        for i, b in enumerate(post['blocks']):
            if b['t'] == 'text':
                if re.search(r'https?://\S+?</p>\s*$', b['html']):
                    # 링크로 끝나는 글. 카드가 생긴 뒤 넘어가야 해시태그가 주소에 붙지 않는다
                    if paste_link(page, fr, b['html']):
                        to_end(page, fr)
                    else:
                        page.keyboard.press('Enter')
                else:
                    paste_html(page, fr, b['html'])
            elif b['t'] == 'img':
                add_image(page, fr, os.path.join(d, b['file']))
                if b.get('link'):
                    if set_image_link(page, fr, b['link']):
                        log('이미지 링크 걸림:', b['file'], b['link'])
                    elif link_follows(post['blocks'], i):
                        log('이미지 링크 대신 바로 뒤 글의 같은 링크를 씀:', b['file'])
                    elif any(x.get('link') == b['link'] for x in post['blocks'][:i]):
                        # 같은 링크가 위쪽 문의 배너에 이미 있다. 글 아래에 카톡 링크를 또 넣지 않는다(2026-12-30)
                        log('이미지 링크를 걸지 못했지만 위쪽에 같은 링크가 있어 넘어감:', b['file'])
                    else:
                        # 이미지에 링크를 못 걸면 바로 아래에 링크 한 줄을 넣어 둔다(링크는 살린다)
                        log('경고: 이미지 링크를 걸지 못해 링크 한 줄로 대신 넣음:', b['file'])
                        to_end(page, fr)
                        paste_link(page, fr, '<p>' + b['link'] + '</p>')
                    to_end(page, fr)
            elif b['t'] == 'quote':
                add_quote(page, fr, b['text'], b.get('cite', ''))
        if post.get('tags'):
            paste_html(page, fr, '<p>' + ' '.join('#' + t for t in post['tags']) + '</p>')
        center_all_images(page, fr)
        if not check_order(fr, post['blocks']):
            if not (last or watch):     # 저장하지 않고 새 글로 한 번 더. 그래도 틀리면 저장하고 알린다
                raise RuntimeError('글이 원래 순서대로 들어가지 않았습니다')
            notify('임시저장 글에 순서가 틀린 곳이 있습니다. 발행 전에 확인해 주세요')
        os.makedirs(LOGS, exist_ok=True)
        shot = os.path.join(LOGS, f'{date}_before_save.png')
        page.screenshot(path=shot, full_page=False)
        if watch:
            input('화면을 확인하고, 임시저장하려면 Enter (그만두려면 창을 닫으세요) ')
        # [저장] = 임시저장. [발행]은 누르지 않는다
        try:
            save_draft(fr, post['title'])
        finally:
            page.screenshot(path=os.path.join(LOGS, f'{date}_saved.png'))
        os.makedirs(os.path.dirname(done), exist_ok=True)
        open(done, 'w').write(datetime.datetime.now(KST).isoformat())
        log(date, '임시저장 완료')
        ctx.close()


def login():
    with sync_playwright() as p:
        ctx = open_browser(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto('https://nid.naver.com/nidlogin.login')
        input('열린 창에서 네이버에 로그인하세요("로그인 상태 유지" 체크). 끝나면 여기서 Enter ')
        ctx.close()
    print('로그인 상태가 저장됐습니다.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--login', action='store_true')
    ap.add_argument('--date', default=datetime.datetime.now(KST).date().isoformat())
    ap.add_argument('--watch', action='store_true', help='저장 전에 멈추고 확인')
    a = ap.parse_args()
    if a.login:
        login()
    else:
        keep_awake()
        try:
            try:
                write_draft(a.date, a.watch)
            except (urllib.error.URLError, SaveUnconfirmed):
                raise
            except Exception as e:
                if a.watch:
                    raise
                log(a.date, '중간에 멈춤, 처음부터 한 번 더:', repr(e))
                time.sleep(10)
                write_draft(a.date, a.watch, last=True)
        except urllib.error.HTTPError as e:
            log(a.date, '오늘 글이 아직 없습니다', e)
            notify('오늘 글이 아직 없어 저장하지 못했습니다')
        except Exception as e:
            log(a.date, '실패:', repr(e))
            notify('임시저장에 실패했습니다. 클로드에게 알려 주세요')
            raise
