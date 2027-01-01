import {initializeApp} from 'https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js';
import {getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup} from 'https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js';
import {getFirestore, doc, collection, setDoc, updateDoc, deleteDoc, addDoc, onSnapshot} from 'https://www.gstatic.com/firebasejs/13.5.1/firebase-firestore.js';

// Firebase 콘솔 > 프로젝트 설정 > 내 앱에 나오는 값. 공개되어도 되는 값이고, 접근은 firestore.rules가 막는다.
const app = initializeApp({
  apiKey: 'AIzaSyDZ5QCHP50MXkGMd-rjfz_MPMi7G6tBelA',
  authDomain: 'jihyunje-house.firebaseapp.com',
  projectId: 'jihyunje-house',
  appId: '1:178620080348:web:7fe4f6fceb45c237785419'
});

// 로그인될 때까지 box를 보여주고, 로그인되면 index.html이 쓰는 저장소를 돌려준다
export function connect(box) {
  const auth = getAuth(app), fs = getFirestore(app), msg = box.querySelector('p');
  // 카카오톡 안에서 열면 구글이 로그인을 막는다
  msg.textContent = /KAKAOTALK/i.test(navigator.userAgent) ? '카카오톡 메뉴에서 "다른 브라우저로 열기"를 눌러 주세요.' : '우리 둘만 볼 수 있어요.';
  box.querySelector('button').onclick = () => signInWithPopup(auth, new GoogleAuthProvider()).catch(() => { msg.textContent = '로그인하지 못했어요. 다시 눌러 주세요.'; });
  const ref = r => ({set: d => setDoc(r, d), update: d => updateDoc(r, d), delete: () => deleteDoc(r)});
  return new Promise(done => onAuthStateChanged(auth, user => {
    box.hidden = !!user;
    if (user) done({
      // shortcut: 구글 이름에 '현제'가 있으면 현제, 아니면 지현. 현제의 구글 이름이 바뀌면 여기도 고친다
      me: user.displayName?.includes('현제') ? '현제' : '지현',
      doc: path => ref(doc(fs, path)),
      collection: name => {
        const c = collection(fs, name);
        return {doc: () => ref(doc(c)), add: d => addDoc(c, d), onSnapshot: (next, error) => onSnapshot(c, next, error)};
      }
    });
  }));
}
