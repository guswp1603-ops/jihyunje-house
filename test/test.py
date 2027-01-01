# 준비: pip install playwright && playwright install chromium
# 실행: python3 test/test.py  (화면 사진은 test/ 폴더에 남는다)
import functools, http.server, os, threading
from playwright.sync_api import sync_playwright as P
HERE=os.path.dirname(os.path.abspath(__file__))
class Quiet(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a): pass
web=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=os.path.dirname(HERE)))
threading.Thread(target=web.serve_forever,daemon=True).start()
# firebase.js 자리에 끼우는 가짜 저장소. 날짜와 이름은 모두 지어낸 값이다.
mock='''
const S={events:{a:{title:'테스트 기념일',date:'2027-04-20',kind:'기념일',who:'함께',repeat:'y'},b:{title:'월말 결산',date:'2027-01-31',kind:'돈',who:'함께',repeat:'m'},c:{title:'테스트 생일',date:'2027-04-07',kind:'기념일',who:'현제',repeat:'y'}},talks:{q:{text:'테스트 이야기',done:false,at:1}},notes:{},wants:{w:{title:'테스트 조건',who:'함께',must:'꼭 필요',at:1}},homes:{},savings:{h:{title:'내 집 마련',at:1}},assets:{},trips:{s:{title:'테스트 여행',type:'여행',state:'해봤어',at:1}},study:{},goals:{},reviews:{},meals:{},pantry:{},menus:{o:{title:'2026-12-21',mon:'지난주 메뉴'}}};const L={};let n=0;
const fire=c=>L[c]?.({docs:Object.entries(S[c]).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}});
const doc=p=>{const [c,i]=p.split('/');return{set:async d=>{S[c][i]=d;fire(c)},update:async d=>{S[c][i]={...S[c][i],...d};fire(c)},delete:async()=>{delete S[c][i];fire(c)}}};
export const connect=async()=>({me:'현제',doc,collection:c=>({doc:()=>doc(c+'/n'+n++),add:async d=>doc(c+'/n'+n++).set(d),onSnapshot:f=>{L[c]=f;setTimeout(()=>fire(c),50)}})});'''
with P() as p:
  b=p.chromium.launch(executable_path=os.environ.get('CHROME'))
  for w,h in((1180,900),(390,844)):
    c=b.new_context(viewport={'width':w,'height':h},timezone_id='Asia/Seoul',locale='ko-KR');g=c.new_page()
    er=[];g.on('pageerror',lambda e:er.append(str(e)))
    g.clock.set_fixed_time('2026-12-30T18:05:00+09:00')
    g.route('**/firebase.js',lambda r:r.fulfill(body=mock,content_type='text/javascript'));url=f'http://127.0.0.1:{web.server_port}/index.html';g.goto(url,wait_until='domcontentloaded');g.wait_for_timeout(400)
    print(g.inner_text('#next'),'|',g.inner_text('#soon'))
    assert '월말 결산' in g.inner_text('#next') and 'D-32' in g.inner_text('#next')
    g.click('#fwd');g.click('#fwd');assert '월말' in g.get_attribute('[data-d="2027-02-28"]','aria-label') or g.locator('[data-d="2027-02-28"] em').count()==1
    g.click('#fwd');g.click('#fwd');assert g.locator('[data-d="2027-04-30"] em').count()==1
    g.click('[data-d="2027-04-10"]');g.click('#new');g.fill('#fTitle','제주 <b>여행');g.fill('#fEnd','2027-04-12');g.select_option('#fKind','여행')
    assert g.is_checked('#fAllDay') and not g.is_visible('#fStartTime')
    assert g.locator('#fKind option').all_text_contents()[1:3]==['기념일','가족행사']
    assert g.url.endswith('#home/event-new') and not g.is_visible('#nav')
    assert g.evaluate('document.documentElement.scrollWidth')<=w
    assert g.locator("#evForm").bounding_box()["width"]>=min(w-48,620)
    g.screenshot(path=f'{HERE}/event{w}.png')
    g.click('#evForm button.go');g.wait_for_timeout(100);assert g.locator('[data-d="2027-04-12"] em').count()==1
    g.click('.ev');original=g.input_value('#fTitle')
    assert g.is_checked('#fAllDay')
    g.fill('#fTitle','수정 중');g.go_back();g.wait_for_selector('#nav')
    g.click('.ev');assert g.input_value('#fTitle')==original
    g.click('#del');g.wait_for_timeout(100);assert g.locator('[data-d="2027-04-12"] em').count()==0
    g.click('#toast button');g.wait_for_timeout(100);assert g.locator('[data-d="2027-04-12"] em').count()==1
    g.click('#new');g.fill('#fTitle','테스트');g.select_option('#fKind','가족행사')
    g.uncheck('#fAllDay');g.fill('#fStartTime','14:00');g.fill('#fEndTime','13:00')
    g.click('#evForm button.go');assert g.is_visible('#evForm') and '종료 시간' in g.inner_text('#toast')
    g.fill('#fEndTime','15:00');g.click('#evForm button.go')
    timed=g.locator('.ev').filter(has_text='가족행사')
    timed.wait_for();assert '14:00 – 15:00' in timed.inner_text()
    timed.click();assert not g.is_checked('#fAllDay') and g.input_value('#fStartTime')=='14:00'
    assert g.evaluate('document.documentElement.scrollWidth')<=w
    g.check('#fAllDay');g.click('#evForm button.go');timed.wait_for()
    assert '14:00' not in timed.inner_text()
    timed.click();g.click('#del');g.wait_for_selector('#nav')
    assert g.inner_text('#who')=='현제 이름으로 남겨요.' and g.locator('#who button').count()==0;g.fill('#memo','오늘도 고마워');g.click('#send');g.wait_for_timeout(100);g.click('[data-h]');assert '♥' in g.inner_text('#notes') and '현제,' in g.inner_text('#notes')
    g.check('#talks input');g.fill('#talk','봄 여행');g.click('#talkForm button');g.wait_for_timeout(100);assert g.locator('#talks li').count()==2
    g.evaluate('document.activeElement.blur();scrollTo(0,0);document.getElementById("toast").hidden=true');g.wait_for_timeout(500);g.screenshot(path=f'{HERE}/s{w}.png',full_page=True)
    def go(k): g.click(f'#nav a[href="#{k}"]');g.wait_for_timeout(80)
    def add(sec,**v):
      g.click(f'section[aria-label="{sec}"]:visible [data-new]')
      assert g.url.endswith('/new') and not g.is_visible('#nav')
      assert g.evaluate('document.documentElement.scrollWidth')<=w
      for k,x in v.items():
        e=g.locator('#g-'+k); e.select_option(x) if e.evaluate('e=>e.tagName')=='SELECT' else e.fill(x)
      g.click('#itForm button.go');g.wait_for_timeout(80);assert not g.locator('#dlg2').is_visible()
    go('money');add('월말 결산',title='2026-11',total='21000',debt='9000');add('월말 결산',title='2026-12',total='23500',debt='8800',memo='외식 줄이기');
    assert '순자산 1억 4,700만원' in g.inner_text('section[aria-label="월말 결산"]') and '2026년 12월' in g.inner_text('section[aria-label="월말 결산"]')
    g.click('text=내 집 마련');assert g.url.endswith('#money/edit')
    g.screenshot(path=f'{HERE}/entry{w}.png')
    g.fill('#g-title','수정 중');g.click('#cancel2');g.wait_for_selector('#nav')
    assert g.url.endswith('#money')
    g.click('text=내 집 마련');g.fill('#g-now','3000');g.fill('#g-goal','20000');g.click('#itForm button.go');g.wait_for_timeout(80);assert '15%' in g.inner_text('section[aria-label="모으는 돈"]')
    assert 'D-32' in g.inner_text('[data-plans="돈"]')
    g.screenshot(path=f'{HERE}/m{w}.png',full_page=True)
    go('study');add('뉴스와 질문',title='금리 <i>',link='https://a.b/?x=1&y=2');add('용어 사전',title='LTV');assert 'LTV' in g.inner_text('section[aria-label="용어 사전"]');assert g.locator('#pages a').get_attribute('href')=='https://a.b/?x=1&y=2'
    go('goal');add('한 해 돌아보기',happy='테스트 순간');assert '2026년' in g.inner_text('section[aria-label="한 해 돌아보기"]')
    go('trip');add('하고 싶은 일',title='오로라 보기',type='버킷리스트',when='2028년 겨울',budget='600');g.screenshot(path=f'{HERE}/r{w}.png',full_page=True)
    g.click('text=오로라 보기');g.select_option('#g-state','해봤어');g.click('#itForm button.go');g.wait_for_timeout(80);assert '오로라' in g.inner_text('section[aria-label="함께 해본 일"]')
    g.click('text=오로라 보기');g.click('#del2');g.wait_for_timeout(80);g.click('#toast button');g.wait_for_timeout(80);assert '오로라' in g.inner_text('section[aria-label="함께 해본 일"]')
    go('house');add('눈여겨본 단지',title='단지 <b>',price='85000',size='59');g.click('[data-plan="집"]');assert g.input_value('#fKind')=='집';g.fill('#fTitle','임장');g.click('#evForm button.go');g.wait_for_timeout(80);assert '임장' in g.inner_text('[data-plans="집"]')
    g.screenshot(path=f'{HERE}/h{w}.png',full_page=True)
    # 부엌: 기한이 가까운 재료가 위, 상온은 따로, 지난 식단은 아래
    go('kitchen');add('냉장고',title='두부',until='2027-01-05');add('냉장고',title='우유',until='2026-12-31',amount='반 통');add('냉장고',title='만두',place='냉동');add('냉장고',title='햄',until='2026-12-29');add('상온 제품',title='라면',amount='5개')
    fr=g.locator('section[aria-label="냉장고"]');assert [[c.locator('h3').inner_text(),*c.locator('strong').all_inner_texts()] for c in fr.locator('.cols>div').all()]==[['냉동','만두'],['냉장','햄','우유','두부']];assert all(x in fr.inner_text() for x in('기한 지남','D-1','D-6'));assert g.locator('section[aria-label="상온 제품"] strong').all_inner_texts()==['라면']
    add('식단',title='지난 국',date='2026-12-29');add('식단',title='두부찌개',use='두부');add('식단',title='토스트',slot='아침');add('식단',title='만둣국',date='2027-01-01',slot='점심')
    assert g.locator('section[aria-label="식단"] strong').all_inner_texts()==['토스트','두부찌개','만둣국','지난 국'] and '오늘' in g.inner_text('section[aria-label="식단"]')
    add('한 주 추천 메뉴',title='2027-01-04',mon='두부부침',sun='미역국',memo='대파');add('한 주 추천 메뉴',title='2026-12-28',wed='볶음밥')
    mn=g.locator('section[aria-label="한 주 추천 메뉴"]');assert mn.locator('strong').all_inner_texts()==['12월 28일 월요일부터','1월 4일 월요일부터'];assert mn.locator('small').all_inner_texts()[1]=='월  두부부침\n일  미역국\n장볼 것: 대파'
    g.evaluate('scrollTo(0,0)');g.wait_for_timeout(300);g.screenshot(path=f'{HERE}/k{w}.png',full_page=True)
    # 구글 로그인 창은 window.open으로 열린다
    assert '[native code]' in g.evaluate('String(window.open)')
    assert not er,er
    assert g.evaluate('document.documentElement.scrollWidth')<=w
print('모두 통과')
