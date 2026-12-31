# 지현제 하우스

둘이 함께 쓰고 함께 가꾸는 집 대시보드.

화면 코드는 이 저장소에, 두 사람의 기록은 Firebase에 있다. 기록은 허락한 구글 계정 두 개만 읽고 쓸 수 있다.

## 처음 한 번만 하는 설정

### 1. Firebase (기록을 담는 곳)
1. <https://console.firebase.google.com> 에서 새 프로젝트를 만든다. 요금제는 무료인 Spark 그대로 둔다.
2. **Authentication** > 로그인 방법에서 **Google**을 켠다.
3. **Firestore Database**를 만든다. 위치는 서울(`asia-northeast3`), **프로덕션 모드**로 시작한다.
4. Firestore의 **규칙** 탭에 `firestore.rules` 내용을 붙여넣고, 이메일 두 개를 두 사람의 구글 이메일로 바꿔 게시한다. **실제 이메일은 콘솔에만 적는다.**
5. 프로젝트 설정 > 내 앱에서 **웹 앱**을 추가하고, 나온 값 네 개를 `firebase.js`에 넣는다.

### 2. GitHub Pages (화면을 여는 곳)
1. 저장소 **Settings > Pages**에서 `main` 브랜치, `/ (root)`를 고른다.
2. Firebase **Authentication > 설정 > 승인된 도메인**에 `<깃허브 아이디>.github.io`를 추가한다.

### 3. 함께 고치기
**Settings > Collaborators**에서 상대의 깃허브 계정을 초대한다.

## 고치는 방법
1. Claude나 ChatGPT(Codex)에 이 저장소를 연결하고 바꾸고 싶은 걸 말한다. 두 AI 모두 `AGENTS.md`의 약속을 따른다.
2. AI가 풀 리퀘스트를 열면 내용을 보고 **Merge**를 누른다. 잠시 뒤 화면에 반영된다.
3. 마음에 안 들면 그 풀 리퀘스트에서 **Revert**를 누른다. 기록은 그대로 남는다.
