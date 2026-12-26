import React, {Component, lazy, Suspense, useCallback, useEffect, useRef, useState} from 'react'
import {Icon, useMedia, useVisible} from './ui'

const Model = lazy(() => import('./Model'))
const views = [
  ['explore', 'Profile', 'S–01', 'A running shoe concept with a rounded heel, a rising toe and a split line of orange and black that follows the arch.'],
  ['anatomy', 'Exploded', 'Seven layers', 'Trace the construction from the support frame down to the tread. Choose a part to inspect it on its own.'],
  ['impact', 'Cushioning', 'Ground contact', 'This concept animation shows how the foam compresses under the heel and springs back as the foot lifts.']
]

const details = {
  Support: ['Support frame', 'The frame joins the lace openings to the heel counter, wrapping both sides of the shoe.'],
  Upper: ['Mesh upper', 'A continuous mesh shell wraps around the toe. Flat woven laces cross the tongue.'],
  Lining: ['Interior lining', 'A graphite lining follows the inside of the upper and rolls over the collar.'],
  Insole: ['Insole', 'A bright orange footbed sits just above the cushioning foam.'],
  Foam: ['Foam midsole', 'Two sculpted foam sections sandwich the plate, sweeping upward at the ends.'],
  Plate: ['Reinforcement plate', 'A thin, curved reinforcement runs the length of the midsole.'],
  Outsole: ['Rubber outsole', 'Individual blocks of rubber follow the contours of the sole, with orange accents at the heel and toe.']
}

class FallbackBoundary extends Component {
  state = {failed:false}
  static getDerivedStateFromError() { return {failed:true} }
  componentDidCatch() { this.props.fail() }
  render() { return this.state.failed ? null : this.props.children }
}

function StaticView({step, compressed}) {
  if (step < 2) return <img className="still" src={step ? '/media/layers.jpg' : '/media/hero.jpg'}
    alt={step ? 'Separated components of the S–01' : 'S–01 profile'}/>
  return <svg viewBox="0 0 480 260" role="img" aria-label="Conceptual illustration of the foam compression" className="still">
    <g style={{transformOrigin:'center 205px', transform: compressed ? 'scale(1.05, .5)' : 'none', transition:'transform .25s ease'}}>
      <path d="M37 110Q65 166 221 123T454 104L442 178Q380 205 218 205T37 110" fill="#dddcd5"/>
      <path d="M49 148Q99 192 221 161T448 142" stroke="#151515" strokeWidth="8" fill="none"/>
      <path d="M78 178Q110 207 218 205T442 178" stroke="#ff5114" strokeWidth="9" fill="none"/>
    </g>
    <path d="M54 213H445" stroke="#b5b5b5"/>
  </svg>
}

function canRender() {
  const probe = document.createElement('canvas').getContext('webgl2')
  probe?.getExtension('WEBGL_lose_context')?.loseContext()
  return Boolean(probe)
}

export default function Inspector() {
  const root = useRef(null)
  const stage = useRef(null)
  const model = useRef(null)
  const motion = useRef(0)
  const active = useRef(0)
  const [step, setStep] = useState(0)
  const [part, setPart] = useState('')
  const [pressure, setPressure] = useState(false)
  const [ready, setReady] = useState(false)
  const [supported, setSupported] = useState(null)
  const near = useVisible(root, navigator.connection?.saveData ? '0px' : '240px 0px')
  const reduced = useMedia('(prefers-reduced-motion: reduce)')
  const onLoad = useCallback(() => setReady(true), [])

  useEffect(() => {
    if (near && supported === null) setSupported(canRender())
  }, [near,supported])

  useEffect(() => {
    const update = () => {
      const area = root.current.getBoundingClientRect()
      const range = area.height - stage.current.offsetHeight
      const position = Math.min(2,Math.max(0, -2*area.top / range))
      const next = Math.round(position)
      if (next !== active.current) {
        setPart('')
        setPressure(false)
        active.current = next
        setStep(next)
        model.current?.reset()
      }
      const value = reduced ? next : position
      if (motion.current !== value) {
        motion.current = value
        model.current?.redraw()
      }
    }
    update()
    window.addEventListener('scroll', update, {passive:true})
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [reduced])

  function select(e) {
    setPart(e.target.value)
    model.current?.reset()
  }

  return <section className="inspector" ref={root} aria-label="Explore the S–01">
    {views.map(([id]) => <span className="snap" id={id} key={id}/>)}
    <div className="stage" ref={stage}>
      <nav aria-label="Shoe views">
        {views.map(([link,label],i) =>
          <a href={'#'+link} key={link} aria-current={step === i ? 'step':undefined}>{label}</a>
        )}
      </nav>
      <div className="display">
        {supported === false ? <StaticView step={step} compressed={pressure}/> : <>
          {!ready && <span className="pending" role="status">Loading 3D model…</span>}
          {supported && <FallbackBoundary fail={() => setSupported(false)}>
            <Suspense fallback={null}>
              <Model ref={model} motion={motion} focus={part} pressure={pressure} ready={onLoad}
                reduced={reduced} lost={() => setSupported(false)} />
            </Suspense>
          </FallbackBoundary>}
        </>}
        {ready && supported && <div className="tools">
          <span><Icon name="orbit"/>Drag to rotate</span>
          <button className="circle" aria-label="Zoom out" onClick={() => model.current.zoom(-1)}><Icon name="minus"/></button>
          <button className="circle" aria-label="Zoom in" onClick={() => model.current.zoom(1)}><Icon name="plus"/></button>
          <button className="circle" aria-label="Reset camera" onClick={() => model.current.reset()}><Icon name="reset"/></button>
        </div>}
      </div>
      <div className="notes">
        <h2>{views[step][2]}</h2>
        <p aria-live="polite">
          {part ? details[part][1] : step === 1 && supported === false ?
            'The structural frame and lining wrap around the mesh. The footbed sits above the foam, plate and rubber outsole.' : views[step][3]}
        </p>
        {step === 1 && supported !== false && <select value={part} onChange={select} aria-label="Inspect a component">
          <option value="">All components</option>
          {Object.entries(details).map(([name,[label]]) => <option key={name} value={name}>{label}</option>)}
        </select>}
        {step === 2 && <button className="pill compress" aria-pressed={pressure} onClick={() => setPressure(!pressure)}>
          <Icon name="arrow" rotate={pressure?-90:90}/> {pressure ? 'Release foam' : 'Compress foam'}
        </button>}
      </div>
    </div>
  </section>
}
