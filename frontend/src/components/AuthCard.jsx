import { useState } from 'react'
import { errorMessage, signIn } from '../api/client'
import Icon from './Icon'

export default function AuthCard() {
  const [mode, setMode] = useState('login')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function submit(event) {
    event.preventDefault()
    const values = Object.fromEntries(new FormData(event.currentTarget))
    setError(''); setBusy(true)
    try { await signIn(mode, values) }
    catch (err) { setError(errorMessage(err)) }
    finally { setBusy(false) }
  }
  return <section className="auth-card" aria-labelledby="auth-title">
    <div className="icon-tile"><Icon name="lock" size={23} /></div>
    <p className="eyebrow">YOUR FOOD WORKSPACE</p>
    <h2 id="auth-title">{mode === 'login' ? '한 장의 사진에서 시작해요' : '나만의 탐색을 시작해요'}</h2>
    <p className="muted">{mode === 'login' ? '로그인하고 사진 속 한식을 알아보세요.' : '계정을 만들면 바로 이미지를 분석할 수 있어요.'}</p>
    <div className="auth-tabs" aria-label="계정 작업">
      <button disabled={busy} aria-pressed={mode === 'login'} onClick={() => { setMode('login'); setError('') }}>로그인</button>
      <button disabled={busy} aria-pressed={mode === 'register'} onClick={() => { setMode('register'); setError('') }}>회원가입</button>
    </div>
    <form key={mode} onSubmit={submit}>
      {mode === 'register' && <label>이름<input name="name" placeholder="이름을 입력해주세요" autoComplete="name" required maxLength={40} disabled={busy} /></label>}
      <label>이메일<input name="email" type="email" placeholder="you@example.com" autoComplete="email" required maxLength={254} disabled={busy} /></label>
      <label>비밀번호<input name="password" type="password" placeholder="4자 이상 입력해주세요" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} minLength={4} maxLength={128} required disabled={busy} /></label>
      {error && <p className="error" role="alert">{error}</p>}
      <button className="primary wide" disabled={busy}>{busy ? '처리 중…' : mode === 'login' ? '로그인' : '계정 만들기'}<Icon name="arrow" size={17} /></button>
    </form>
    <div className="auth-note"><Icon name="lock" size={14} /> 비밀번호는 안전하게 암호화해 저장합니다.</div>
  </section>
}
