import { useEffect, useRef, useState } from 'react'
import { api, errorMessage, refreshSession, signOut } from './api/client'
import { searchImageRag } from './api/imageRagApi'
import AuthCard from './components/AuthCard'
import Icon from './components/Icon'
import './App.css'

const navigation = [{ id: 'analysis', icon: 'grid', label: '이미지 분석' }, { id: 'account', icon: 'user', label: '내 계정' }, { id: 'guide', icon: 'help', label: '이용 안내' }]

export default function App() {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)
  const [view, setView] = useState('analysis')
  const [mobileOpen, setMobileOpen] = useState(false)
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState('')
  const [topK, setTopK] = useState(5)
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [accountBusy, setAccountBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const inputRef = useRef(null)
  const generation = useRef(0)

  useEffect(() => {
    let mounted = true
    const update = event => {
      setUser(event.detail)
      if (!event.detail) { generation.current += 1; setResult(null); setBusy(false) }
    }
    window.addEventListener('food-auth', update)
    refreshSession().catch(err => {
      if (mounted && err.response?.status !== 401) setNotice(errorMessage(err))
    }).finally(() => { if (mounted) setReady(true) })
    return () => { mounted = false; window.removeEventListener('food-auth', update) }
  }, [])

  useEffect(() => {
    return () => { if (preview) URL.revokeObjectURL(preview) }
  }, [preview])

  function selectFile(candidate) {
    if (!candidate || busy) return
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(candidate.type)) {
      setError('JPG, PNG, WEBP 파일을 선택해주세요.'); return
    }
    if (candidate.size > 10 * 1024 * 1024 || candidate.size === 0) {
      setError('0바이트보다 크고 10MB 이하인 사진을 선택해주세요.'); return
    }
    generation.current += 1
    setFile(candidate); setPreview(URL.createObjectURL(candidate)); setResult(null); setError('')
  }

  async function sample() {
    try {
      const response = await fetch('/sample-kimbap.jpg')
      if (!response.ok) throw new Error('sample')
      selectFile(new File([await response.blob()], '예시-김밥.jpg', { type: 'image/jpeg' }))
    } catch { setError('예시 사진을 불러오지 못했습니다.') }
  }

  async function analyze() {
    if (!user || !file || busy) return
    const id = ++generation.current
    setBusy(true); setError(''); setResult(null)
    try {
      const data = await searchImageRag({ file, topK })
      if (generation.current === id) setResult(data)
    } catch (err) { if (generation.current === id) setError(errorMessage(err)) }
    finally { if (generation.current === id) setBusy(false) }
  }

  async function logout() {
    setAccountBusy(true); setNotice('')
    try { await signOut() }
    catch (err) { setNotice(errorMessage(err)) }
    finally { setAccountBusy(false) }
  }

  async function checkProfile() {
    setAccountBusy(true); setNotice('')
    try { const { data } = await api.get('/auth/me'); setUser(data); setNotice('로그인 상태와 회원 정보를 확인했습니다.') }
    catch (err) { setNotice(errorMessage(err)) }
    finally { setAccountBusy(false) }
  }

  return <div className="app-shell">
    {mobileOpen && <button className="scrim" aria-label="메뉴 닫기" onClick={() => setMobileOpen(false)} />}
    <aside className={`sidebar ${mobileOpen ? 'open' : ''}`}>
      <a className="brand" href="#analysis" onClick={() => { setView('analysis'); setMobileOpen(false) }}><span className="brand-mark"><Icon name="bowl" size={27} /></span><span>한입<span className="brand-en">HANIP LAB</span></span></a>
      <div className="nav-caption">WORKSPACE</div>
      <nav aria-label="주 메뉴">{navigation.map(item => <button key={item.id} className={`nav-item ${view === item.id ? 'active' : ''}`} aria-current={view === item.id ? 'page' : undefined} onClick={() => { setView(item.id); setMobileOpen(false); setNotice('') }}><Icon name={item.icon} />{item.label}{view === item.id && <span className="nav-dot" />}</button>)}</nav>
      <div className="sidebar-bottom"><div className="sidebar-tip"><span>사진으로 만나는 한식</span><p>익숙한 한 끼도,<br />새로운 발견이 되도록.</p><Icon name="bowl" size={31} /></div><div className="sidebar-foot">KOREAN FOOD IMAGE RAG<span>한입의 새로운 발견</span></div></div>
    </aside>

    <div className="main-shell">
      <header className="topbar">
        <div className="breadcrumb">
          <button className="icon-button mobile-menu" aria-label="메뉴 열기" aria-expanded={mobileOpen} onClick={() => setMobileOpen(true)}><Icon name="menu" /></button>
          <span>워크스페이스</span><span className="slash">/</span>
          <strong>{navigation.find(n => n.id === view).label}</strong>
        </div>
        <div className="header-account">
          {user ? (
            <>
              <button className="header-profile" onClick={() => setView('account')} title={`${user.name} · ${user.email}`} aria-label={`${user.name}, ${user.email}, 내 계정 보기`}>
                <span className="avatar" aria-hidden="true">{user.name.slice(0, 1)}</span>
                <span className="header-identity">
                  <strong>{user.name}</strong>
                  <span>{user.email}</span>
                </span>
              </button>
              <button className="text-button logout" onClick={logout} disabled={accountBusy}>로그아웃</button>
            </>
          ) : (
            <>
              <span className="private-label"><Icon name="lock" size={13} /> 개인 워크스페이스</span>
              <button className="avatar" aria-label="로그인" onClick={() => setView('account')}><Icon name="user" size={18} /></button>
            </>
          )}
        </div>
      </header>
      <main>
        {notice && <div className="notice" role="status">{notice}<button className="icon-button" onClick={() => setNotice('')} aria-label="알림 닫기"><Icon name="close" size={16} /></button></div>}
        {view === 'analysis' && <>
          <div className="page-heading"><div><p className="eyebrow">A TASTE OF DISCOVERY</p><h1>이 음식, 무엇일까요?</h1><p className="muted">사진 한 장으로 한식을 알아보고, 닮은 음식 이미지를 찾아보세요.</p></div><span className="outline-badge"><span /> AI 이미지 분석</span></div>
          <div className="steps"><span className="step-active"><b>01</b> 사진 선택</span><i /><span className={busy || result ? 'step-active' : ''}><b>02</b> AI 분석</span><i /><span className={result ? 'step-active' : ''}><b>03</b> 결과 확인</span></div>
          <div className="workspace-grid">
            <section className="panel upload-panel"><div className="panel-heading"><h2>음식 사진</h2><span>STEP 01</span></div>
              <input ref={inputRef} type="file" accept="image/jpeg,image/png,image/webp" hidden disabled={busy} onChange={event => { selectFile(event.target.files?.[0]); event.target.value = '' }} />
              <button className={`dropzone ${file ? 'has-image' : ''}`} disabled={busy} onClick={() => inputRef.current?.click()} onDragOver={event => event.preventDefault()} onDrop={event => { event.preventDefault(); selectFile(event.dataTransfer.files?.[0]) }} aria-label={file ? '선택한 음식 사진 바꾸기' : '음식 사진 업로드'}>
                {file && preview ? <><img src={preview} alt="분석할 음식 사진" /><span className="replace-label"><Icon name="image" size={15} /> 사진 바꾸기</span></> : <><span className="upload-icon"><Icon name="upload" size={30} /></span><strong>어떤 음식을 드셨나요?</strong><span>사진을 끌어놓거나 클릭해서 업로드하세요</span><small>JPG, PNG, WEBP · 최대 10MB</small></>}
              </button>
              <div className="file-row">{file ? <span className="filename"><Icon name="check" size={15} />{file.name}</span> : <span>사진이 없으신가요?</span>}<button className="text-button" onClick={sample} disabled={busy}>예시 사진 불러오기 <span>↗</span></button></div>
              <div className="analysis-controls"><label htmlFor="top-k">관련 이미지<select id="top-k" value={topK} disabled={busy} onChange={event => { setTopK(Number(event.target.value)); setResult(null) }}>{[3,5,10,20].map(n => <option key={n} value={n}>{n}개</option>)}</select></label><button className="primary" onClick={analyze} disabled={!ready || !user || !file || busy}>{busy ? <><span className="spinner" /> 분석 중…</> : <>음식 분석하기<Icon name="arrow" size={18} /></>}</button></div>
              <div className="upload-note"><Icon name="lock" size={13} />{user ? '분석할 사진은 AI 분석 서비스로 전송됩니다.' : '사진을 먼저 선택하고, 로그인 후 분석할 수 있어요.'}</div>
              {error && <p className="error" role="alert">{error}</p>}
            </section>
            {!ready ? <section className="panel waiting" role="status"><span className="spinner" />로그인 상태 확인 중…</section> : !user ? <AuthCard /> : <section className="panel results-panel" aria-live="polite" aria-busy={busy}><div className="panel-heading"><h2>분석 결과</h2><span>STEP 02—03</span></div>{result ? <><div className="result-title"><div><span className="eyebrow">발견한 음식</span><h3>{result.food_name}</h3><span className="category">{result.matched_category}</span></div><div className="confidence"><strong>{Math.round(result.confidence * 100)}<small>%</small></strong><span>AI 신뢰도</span></div></div><div className="confidence-bar"><span style={{ width: `${Math.max(0, Math.min(100, result.confidence * 100))}%` }} /></div><p className="reason">{result.reason}</p><div className="panel-heading related-heading"><h2>관련 이미지</h2><span>S3 · {result.results.length}개</span></div><div className="result-images">{result.results.map((image, index) => <a key={`${image.filename}-${index}`} href={image.url} target="_blank" rel="noreferrer"><img src={image.url} alt={`${image.category} 관련 사진 ${index + 1}`} loading="lazy" /><span>{image.category} <Icon name="arrow" size={13} /></span></a>)}</div>{!result.results.length && <p className="muted">해당 카테고리에 관련 이미지가 없습니다.</p>}<small className="result-disclaimer">AI 분석은 참고용이며 실제 음식과 다를 수 있어요.</small></> : <div className="result-empty"><div className={`icon-tile ${busy ? 'pulse' : ''}`}><Icon name="bowl" size={34} /></div><h3>{busy ? '사진 속 한식을 살펴보고 있어요' : '어떤 발견이 기다리고 있을까요?'}</h3><p>{busy ? '음식을 분석하고 S3에서 관련 사진을 찾고 있습니다.' : '왼쪽에 사진을 올리고 음식 분석하기를 눌러주세요.'}</p>{busy && <span className="spinner" />}<span className="empty-caption">음식 이름 · 분석 설명 · 관련 이미지</span></div>}</section>}
          </div><div className="workspace-footer"><span><Icon name="check" size={14} /> 업로드부터 결과까지, 한 화면에서</span><span>HANIP LAB · FOOD DISCOVERY</span></div>
        </>}
        {view === 'account' && <><div className="page-heading"><div><p className="eyebrow">MY ACCOUNT</p><h1>내 계정</h1><p className="muted">계정 정보와 로그인 상태를 확인하세요.</p></div></div><div className="account-layout">{!ready ? <p role="status">로그인 상태 확인 중…</p> : user ? <section className="panel profile"><span className="large-avatar">{user.name.slice(0,1)}</span><h2>{user.name}님, 반가워요.</h2><dl><dt>이메일</dt><dd>{user.email}</dd><dt>가입일</dt><dd>{new Date(user.created_at).toLocaleDateString('ko-KR')}</dd><dt>로그인 상태</dt><dd><span className="category">로그인됨</span></dd></dl><button className="primary wide" disabled={accountBusy} onClick={checkProfile}>회원 정보 다시 확인</button><button className="secondary wide" disabled={accountBusy} onClick={logout}><Icon name="logout" size={17} /> 로그아웃</button></section> : <AuthCard />}<section className="panel account-info"><Icon name="lock" size={28} /><h2>안전하게 연결된 워크스페이스</h2><p>회원 정보는 PostgreSQL에, 로그인 세션은 Redis에 보관합니다.</p><p>짧은 유효기간의 JWT로 요청을 인증하고, 로그인 상태는 자동으로 갱신합니다. 로그아웃하면 현재 세션이 종료됩니다.</p><button className="text-button" onClick={() => setView('analysis')}>음식 이미지 분석으로 돌아가기 →</button></section></div></>}
        {view === 'guide' && <><div className="page-heading"><div><p className="eyebrow">HOW IT WORKS</p><h1>한 장으로 충분해요.</h1><p className="muted">익숙한 음식을 새롭게 발견하는 세 단계.</p></div></div><div className="guide-grid">{[{ n: '01', title: '음식 사진을 선택하세요', text: '음식이 잘 보이는 JPG, PNG, WEBP 사진을 올려주세요. 최대 10MB까지 가능합니다.', icon: 'upload' }, { n: '02', title: '로그인하고 분석하세요', text: '사진을 AI 서비스로 전송해 음식 이름과 카테고리를 분석합니다. 계정이 없다면 회원가입부터 시작하세요.', icon: 'lock' }, { n: '03', title: '닮은 이미지를 만나세요', text: '연결된 S3에서 같은 음식 카테고리의 사진을 가져옵니다. 사진을 누르면 원본을 새 창에서 볼 수 있어요.', icon: 'image' }].map(step => <section className="panel guide-card" key={step.n}><span className="eyebrow">STEP {step.n}</span><Icon name={step.icon} size={30} /><h2>{step.title}</h2><p>{step.text}</p></section>)}</div><p className="guide-note">사진이 흐리거나 여러 음식이 섞여 있으면 분석 결과가 달라질 수 있습니다. 관련 사진은 S3의 동일 카테고리에서 조회하며, 유사도 순위 검색은 아닙니다.</p><button className="primary" onClick={() => setView('analysis')}>사진으로 시작하기<Icon name="arrow" size={18} /></button></>}
      </main>
    </div>
  </div>
}
