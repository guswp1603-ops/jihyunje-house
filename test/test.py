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
const S={events:{a:{title:'테스트 기념일',date:'2027-04-20',kind:'기념일',who:'함께',repeat:'y'},b:{title:'월말 결산',date:'2027-01-31',kind:'돈',who:'함께',repeat:'m'},c:{title:'테스트 생일',date:'2027-04-07',kind:'기념일',who:'현제',repeat:'y'}},talks:{q:{text:'테스트 이야기',done:false,at:1}},notes:{},wants:{w:{title:'테스트 조건',who:'함께',must:'꼭 필요',at:1}},homes:{},savings:{h:{title:'내 집 마련',at:1}},assets:{},meals:{m:{title:'기존 식단',slot:'점심',date:'2026-12-30'}},pantry:{p:{title:'기존 재료',place:'냉장',amount:'테스트'}},menus:{o:{title:'2026-12-21',mon:'지난주 메뉴',tue:'[한식] 테스트국 (계란, 대파(반 개))'},a:{title:'[한식] 두부부침 (두부, 계란)'},b:{title:'[일식] 테스트 요리 (양배추, 당근)'}}};const L={};let n=0;
const fire=c=>L[c]?.({docs:Object.entries(S[c]).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}});
const doc=p=>{const [c,i]=p.split('/');return{set:async d=>{S[c][i]=d;fire(c)},update:async d=>{for(const [key,value] of Object.entries(d)){
const [field,nested]=key.split('.');
if(nested)(S[c][i][field]??={})[nested]=value;else S[c][i][field]=value;
}fire(c)},delete:async()=>{delete S[c][i];fire(c)}}};
export const connect=async()=>({me:'현제',doc,collection:c=>({doc:()=>doc(c+'/n'+n++),add:async d=>doc(c+'/n'+n++).set(d),onSnapshot:f=>{L[c]=f;setTimeout(()=>fire(c),50)}})});
export {S,fire};'''
# 화면 시험 중 실제 Firebase에 연결하지 않고, 성공한 경우에만 변경을 한꺼번에 반영한다.
transaction_mock="""
const {S,fire}=await import(location.origin+'/firebase.js');
export const getFirestore=()=>S,doc=(_,path)=>path.split('/');
export async function runTransaction(_,work){
  const copy=structuredClone(S),changed=new Set();
  const put=([c,i],d)=>{copy[c][i]={...copy[c][i],...d};changed.add(c)};
  await work({
    get:async ([c,i])=>({data:()=>copy[c][i]}),
    set:put,update:put,delete:([c,i])=>{delete copy[c][i];changed.add(c)}
  });
  if(window.failWrite)throw Error('test');
  for(const c of changed){S[c]=copy[c];fire(c)}
}
"""
with P() as p:
  b=p.chromium.launch(executable_path=os.environ.get('CHROME'))
  for w,h in((1180,900),(390,844)):
    c=b.new_context(viewport={'width':w,'height':h},timezone_id='Asia/Seoul',locale='ko-KR');g=c.new_page()
    er=[];g.on('pageerror',lambda e:er.append(str(e)))
    g.clock.set_fixed_time('2026-12-30T18:05:00+09:00')
    g.route('**/firebase-firestore.js',lambda r:r.fulfill(body=transaction_mock,content_type='text/javascript',headers={'Access-Control-Allow-Origin':'*'}))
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
    def go(k):g.click(f'#nav a[href="#{k}"]');g.wait_for_timeout(80)
    assert g.locator('#nav a').all_inner_texts()==['홈','집','부엌','돈','회의']
    assert not g.is_visible('#talks')
    assert not g.locator('[data-page=trip],[data-page=goal],[data-page=study]').count()
    go('meeting')
    assert '테스트 이야기' in g.inner_text('#talks')
    assert g.inner_text('#talks .agendaWho')=='함께'
    assert g.locator('#talkWho option').all_inner_texts()==['함께','지현','현제']
    g.select_option('#talkWho',index=1)
    g.fill('#talk','테스트 안건');g.click('#talkForm button');g.wait_for_timeout(100)
    assert g.locator('#talks li').count()==2 and g.input_value('#talkWho')=='함께'
    assert g.locator('#talks li').filter(has_text='테스트 안건').locator('.agendaWho').inner_text()=='지현'
    g.click('#newMeeting');assert g.input_value('#fKind')=='회의'
    g.fill('#fTitle','테스트 회의');g.fill('#fDate','2026-12-31')
    assert not g.is_visible('#meetingFields') and not g.is_visible('#addTask')
    g.click('#evForm button.go');g.wait_for_selector('#meetingDates button')
    assert '테스트 안건' in g.inner_text('#talks')
    go('home');assert '테스트 회의' in g.inner_text('#day')
    assert not g.locator('#homeTasks input').count()
    go('meeting');g.click('#meetingDates button')
    assert g.is_visible('#meetingFields') and '논의 내용' in g.inner_text('#meetingFields')
    g.locator('#agendaChoices label').filter(has_text='테스트 안건').locator('input').check()
    g.fill('#minutes','논의 내용 <b>');g.click('#addTask')
    g.fill('#taskRows input[aria-label="할 일 내용"]','테스트 할 일');g.fill('#taskRows input[type=date]','2027-01-15');g.select_option('#taskRows select',index=1)
    g.click('#addTask');g.locator('#taskRows input[aria-label="할 일 내용"]').last.fill('할 일 2')
    assert g.evaluate('document.documentElement.scrollWidth')<=w
    g.screenshot(path=f'{HERE}/minutes{w}.png',full_page=True)
    g.click('#evForm button.go');g.wait_for_selector('#minutesList button')
    assert '논의 내용 <b>' in g.inner_text('#minutesList') and not g.locator('#minutesList b').count()
    g.click('#newMeeting');g.fill('#fTitle','다음 회의');g.click('#evForm button.go');g.wait_for_selector('#meetingDates button')
    assert g.locator('#meetingDates button').count()==1
    assert '테스트 안건' not in g.inner_text('#talks') and '테스트 이야기' in g.inner_text('#talks')
    g.evaluate('scrollTo(0,0)');g.screenshot(path=f'{HERE}/meet{w}.png',full_page=True)
    assert g.evaluate('document.documentElement.scrollWidth')<=w
    go('home')
    assert g.is_visible('section[aria-label="To do"]') and '2027-01-15' in g.inner_text('#homeTasks')
    assert g.locator('#homeTasks input').count()==2 and '테스트 할 일' in g.inner_text('#homeTasks')
    assert g.locator('#homeTasks').bounding_box()['y']<g.locator('#notes').bounding_box()['y']
    g.locator('#homeTasks input').first.click();g.wait_for_selector('#homeTasks summary')
    go('meeting');g.click('#minutesList button')
    assert g.input_value('#minutes')=='논의 내용 <b>' and g.locator('#taskRows .taskRow').count()==2
    assert g.locator('#agendaChoices input:checked').count()==1
    assert g.inner_text('#agendaChoices input:checked + .agendaWho')=='지현'
    assert g.locator('#taskRows input[type=date]').first.input_value()=='2027-01-15'
    g.fill('#minutes','수정');g.click('#evForm button.go');g.wait_for_selector('#nav')
    go('home');assert g.locator('#homeTasks input:checked').count()==1
    g.click('#homeTasks summary');g.click('#homeTasks details input');g.wait_for_timeout(100)
    assert not g.locator('#homeTasks input:checked').count()
    g.evaluate('document.activeElement.blur();scrollTo(0,0);document.getElementById("toast").hidden=true');g.wait_for_timeout(500);g.screenshot(path=f'{HERE}/s{w}.png',full_page=True)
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
    go('house');add('눈여겨본 단지',title='단지 <b>',price='85000',size='59');g.click('[data-plan="집"]');assert g.input_value('#fKind')=='집';g.fill('#fTitle','임장');g.click('#evForm button.go');g.wait_for_timeout(80);assert '임장' in g.inner_text('[data-plans="집"]')
    g.screenshot(path=f'{HERE}/h{w}.png',full_page=True)
    # 기존 부엌 기록, 주간 메모, 재료 선택과 정렬
    go('kitchen')
    assert '지난주 메뉴' in g.inner_text('section[aria-label="한 주 추천 메뉴"]')
    assert g.input_value('[name=wed]')=='점심 기존 식단'
    assert g.locator('#days textarea').count()==7
    assert g.locator('#days textarea').first.get_attribute('name')=='wed'
    assert not g.locator('#days textarea[placeholder]').count()
    assert g.locator('.fold[aria-expanded=false]').count()==3
    assert len({el.bounding_box()['y'] for el in g.locator('.fold').all()})==1
    assert (g.locator('.half').first.bounding_box()['y']==g.locator('.half').last.bounding_box()['y'])==(w>860)
    g.fill('#basket','테스트 목록')
    g.fill('[name=mon]','첫 줄\n둘째 줄')
    g.fill('[name=sun]','<b>메뉴')
    assert not g.locator('#thisWeek').count() and g.inner_text('#saveWeek')=='✓'
    def first_day():return g.locator('#days tr').first.get_attribute('data-day')
    def shift(n):
      for _ in range(abs(n)):g.click('#later' if n>0 else '#earlier')
    g.click('#saveWeek');shift(1);assert first_day()=='2026-12-31'
    assert g.input_value('[name=mon]')=='첫 줄\n둘째 줄'
    go('home');go('kitchen');assert first_day()=='2026-12-31'
    g.click('#earlier');assert g.input_value('[name=mon]')=='첫 줄\n둘째 줄' and g.input_value('[name=sun]')=='<b>메뉴'
    assert g.input_value('#basket')=='테스트 목록'
    assert g.input_value('[name=wed]')=='점심 기존 식단'
    g.fill('#basket','수정');g.click('#saveBasket');shift(7)
    assert g.input_value('#basket')=='' and g.input_value('[name=mon]')==''
    shift(-7);assert g.input_value('#basket')=='수정'
    g.evaluate('document.getElementById("toast").hidden=true;scrollTo(0,0)');g.screenshot(path=f'{HERE}/closed{w}.png',full_page=True)
    for fold in g.locator('.fold').all():fold.click()
    fr=g.locator('.stock').first
    def names():return fr.locator('li span').all_inner_texts()
    def check(i):fr.locator('li input').nth(i).check()
    assert names()==['기존 재료']
    for i,title in [(0,'가'),(0,'나'),(0,'다'),(1,'냉동 재료'),(2,'상온 재료')]:
      zone=g.locator('.stock').nth(i)
      zone.locator('input[type=text]').fill(title)
      zone.locator('button[type=submit]').click()
    assert names()==['다','나','가','기존 재료']
    check(0);check(1)
    fr.locator('ul').evaluate("el=>el.scrollIntoView({block:'center'})")
    a=fr.locator('.grip').first.bounding_box();dest=fr.locator('li').last.bounding_box()
    g.mouse.move(a['x']+10,a['y']+15);g.mouse.down()
    g.mouse.move(a['x']+10,dest['y']+dest['height']-3,steps=10);g.mouse.up()
    g.wait_for_timeout(150)
    assert names()==['가','기존 재료','다','나'],names()
    fr.locator('[data-action=urgent]').click()
    assert names()==['다','나','가','기존 재료'] and fr.locator('.urgent').count()==2
    check(0);check(1);fr.locator('[data-action=urgent]').click()
    assert names()==['가','기존 재료','다','나']
    check(0);check(2);fr.locator('[data-action=delete]').click()
    assert names()==['기존 재료','나']
    check(0);fr.locator('[data-action=urgent]').click()
    fr.locator('.urgent .rename').click();fr.locator('.editName').fill('새 이름')
    fr.locator('[data-action=rename]').click()
    fr.locator('.fold').click();assert not fr.locator('ul').is_visible()
    fr.locator('.fold').click();assert fr.locator('.urgent span').inner_text()=='새 이름'
    # 주간 추천과 낱개 추천을 한 날짜에 함께 옮긴다.
    assert not g.locator('.newMenu,#saveMenu,#menuList input[type=text],[aria-label="추천 메뉴 추가"]').count()
    g.click('#putMenu');assert '선택해' in g.inner_text('#toast')
    g.click('#days tr:nth-child(3) th');assert '1일(금)' in g.inner_text('#putMenu')
    g.fill('[name=fri]','원래 메뉴')
    g.fill('#basket','직접 작성')
    g.locator('#menuList li').filter(has_text='두부부침').locator('input').check()
    g.locator('#menuList li').filter(has_text='테스트국').locator('span').click()
    assert g.locator('#menuList input:checked').count()==2
    g.evaluate('window.failWrite=true')
    g.click('#putMenu');g.wait_for_selector('#putMenu:enabled')
    assert g.locator('#menuList input:checked').count()==2 and g.input_value('[name=fri]')=='원래 메뉴'
    assert not g.locator('#shopping li').count()
    g.evaluate('window.failWrite=false')
    g.click('#putMenu');g.wait_for_selector('#putMenu:enabled')
    assert g.input_value('[name=fri]').splitlines()==['원래 메뉴','두부부침','테스트국']
    assert g.locator('#menuList input').count()==2 and '지난주 메뉴' in g.inner_text('#menuList')
    assert g.input_value('#basket')=='직접 작성'
    def items():return g.locator('#shopping span').all_inner_texts()
    assert items()==['두부','계란','대파(반 개)'],items()
    g.click('#saveBasket');shift(3);assert not items()
    shift(-3);assert len(items())==3 and '테스트국' in g.input_value('[name=fri]')
    g.locator('#shopping input').first.check();g.locator('#shopping input').last.check()
    g.click('#cutBasket');g.wait_for_selector('#cutBasket:enabled')
    assert items()==['계란'] and g.input_value('#basket')=='직접 작성'
    g.click('#later');g.click('#earlier');assert items()==['계란']
    g.evaluate('document.getElementById("toast").hidden=true')
    g.locator('#basket').evaluate("el=>el.parentElement.scrollIntoView()")
    g.screenshot(path=f'{HERE}/menu{w}.png')
    g.locator('#menuList input').first.check();g.click('#cutMenu');g.wait_for_selector('#cutMenu:enabled')
    assert g.locator('#menuList input').count()==1
    assert g.evaluate('document.documentElement.scrollWidth')<=w
    g.evaluate('scrollTo(0,0)');g.wait_for_timeout(300);g.screenshot(path=f'{HERE}/k{w}.png',full_page=True)
    g.click('[name=fri]');g.click('#clearDay');g.wait_for_selector('#clearDay:enabled')
    shift(-1);assert first_day()=='2026-12-29'
    assert not g.input_value('[name=fri]') and g.input_value('[name=sun]')=='<b>메뉴'
    assert items()==['계란'] and g.input_value('#basket')=='직접 작성'
    g.clock.set_fixed_time("2027-01-02T10:00:00+09:00")
    g.reload(wait_until="domcontentloaded");g.wait_for_selector("#days tr")
    assert first_day()=="2026-12-29"
    # 구글 로그인 창은 window.open으로 열린다
    assert '[native code]' in g.evaluate('String(window.open)')
    assert not er,er
    assert g.evaluate('document.documentElement.scrollWidth')<=w
print('모두 통과')
