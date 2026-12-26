import React, {useEffect, useRef, useState} from 'react'

const lines = {
  arrow: 'M3 12h17M13 5l7 7-7 7',
  close: 'M5 5l14 14m0-14L5 19',
  menu: 'M2 9h20M2 15h20',
  cube: 'M12 2l9 5v10l-9 5-9-5V7ZM3 7l9 5 9-5M12 12v10',
  pause: 'M9 6v12m6-12v12',
  plus: 'M5 12h14M12 5v14',
  minus: 'M5 12h14',
  reset: 'M4 10a8.6 8.6 0 1 1 1 7M4 4v6h6',
  orbit: 'M17 7c3.4.8 5 2 5 4 0 3-4.5 5-10 5S2 14 2 11c0-2 2-3.5 6-4m0 5 4 4-4 4',
}
export function Icon({name, size=20, rotate=0}) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"
    style={{transform:'rotate(' + rotate + 'deg)'}}>
    {name === 'play' ? <path fill="currentColor" stroke="none" d="M6 3.5v17L21 12Z"/> : <path d={lines[name]}/>}
  </svg>
}

export function Wordmark() {
  return <a className="wordmark" href="#top" aria-label="Stride home">STRIDE</a>
}

export function useMedia(query) {
  const [matches, set] = useState(() => matchMedia(query).matches)
  useEffect(() => {
    const m = matchMedia(query)
    const update = () => set(m.matches)
    m.addEventListener('change', update)
    return () => m.removeEventListener('change', update)
  }, [query])
  return matches
}

export function useVisible(reference, margin='0px') {
  const [inside, set] = useState(false)
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => set(entry.isIntersecting), {rootMargin:margin})
    observer.observe(reference.current)
    return () => observer.disconnect()
  }, [reference,margin])
  return inside
}

// Mount sources near the viewport. Keep a paused loop at its current position.
export function Loop({file, description, blocked=false}) {
  const ref = useRef(null)
  const inside = useVisible(ref)
  const reduce = useMedia('(prefers-reduced-motion: reduce)')
  const [allowed, set] = useState(!reduce && !navigator.connection?.saveData)
  const [loaded, setLoaded] = useState(false)
  const [failed, setFailed] = useState(false)
  const play = inside && allowed && !blocked
  useEffect(() => {
    const vid = ref.current
    if (!play) return vid.pause()
    if (!vid.hasAttribute('src')) {
      vid.src = '/media/' + file + '.mp4'
      setLoaded(true)
    }
    vid.play().catch(e => {
      if (e.name !== 'AbortError') set(false)
    })
  }, [play,file])
  useEffect(() => { if (reduce) set(false) }, [reduce])
  return <>
    <video className={'loop ' + file} ref={ref} poster={'/media/'+file+'.jpg'}
      muted playsInline loop preload="none" aria-label={description}
      onError={() => setFailed(true)} />
    {!failed && <button className="loop-toggle circle"
      aria-label={allowed ? 'Pause animation' : 'Play animation'}
      onClick={() => set(!allowed)}>
      <Icon name={allowed && loaded ? 'pause' : 'play'} size={18}/>
    </button>}
  </>
}
