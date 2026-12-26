import React, {useEffect, useRef, useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Icon, Loop, Wordmark} from './ui'
import Inspector from './Inspector'
import './styles.css'

function Header() {
  const [open, setOpen] = useState(false)
  const menu = useRef(null)
  const firstLink = useRef(null)
  const header = useRef(null)
  useEffect(() => {
    if (!open) return
    firstLink.current.focus({preventScroll:true})
    const dismiss = e => {
      if (!header.current.contains(e.target)) setOpen(false)
    }
    document.addEventListener('pointerdown', dismiss)
    document.addEventListener('focusin', dismiss)
    return () => {
      document.removeEventListener('pointerdown', dismiss)
      document.removeEventListener('focusin', dismiss)
    }
  }, [open])
  return <header ref={header} onKeyDown={e => {
      if (e.key === 'Escape') { setOpen(false); menu.current.focus() }
    }}>
    <Wordmark/>
    <nav id="sections" className={open ? 'expanded' : ''} onClick={() => setOpen(false)}>
      <a ref={firstLink} href="#anatomy">Anatomy</a>
      <a href="#materials">Materials</a>
      <a href="#process">Process</a>
    </nav>
    <a className="inspect-link pill" href="#explore" onClick={() => setOpen(false)}>
      <Icon name="cube" size={18}/> Explore in 3D
    </a>
    <button className="menu" ref={menu} aria-controls="sections" aria-expanded={open}
      aria-label={open ? 'Close menu' : 'Menu'} onClick={() => setOpen(!open)}>
      <Icon name={open ? 'close' : 'menu'} size={25}/>
    </button>
  </header>
}

function Film({close}) {
  const modal = useRef(null)
  const [failed, setFailed] = useState(false)
  useEffect(() => {
    const el = modal.current
    el.showModal()
    return () => el.close()
  }, [])
  return <dialog ref={modal} aria-label="STRIDE S–01 campaign film" onClose={close}
    onClick={e => {if (e.target === e.currentTarget) close()}}>
    <button className="dismiss circle" onClick={close} aria-label="Close film"><Icon name="close"/></button>
    {failed ? <p>Film unavailable. <a href="/media/stride.mp4?v=1.1.0">Open video file</a></p> :
      <video src="/media/stride.mp4?v=1.1.0" controls autoPlay playsInline poster="/media/thumbnail.jpg"
        aria-label="Motion, engineered. A forty-second film with music and sound effects." onError={() => setFailed(true)}>
        <track kind="captions" src="/stride.vtt" srcLang="en" label="English"/>
      </video>}
  </dialog>
}

function Play({onPlay}) {
  return <button className="play" onClick={onPlay}>
    <span><Icon name="play" size={23}/></span>Watch film <small>00:40</small>
  </button>
}

function Hero({play, blocked}) {
  return <section className="landing" id="top" aria-label="S–01">
    <Header/>
    <Loop file="hero" description="The bone white S–01, suspended over a studio floor" blocked={blocked}/>
    <div className="intro">
      <div className="model"><img src="/mark.svg" alt="" width="31" height="24"/> S–01 <i/> Performance running</div>
      <h1>Motion,<br/>engineered.</h1>
      <Play onPlay={play}/>
    </div>
    <a className="scroll" href="#explore"><Icon name="arrow" rotate={90} size={19}/>Scroll to explore</a>
  </section>
}

const studies = [
  ['mesh','Engineered mesh','Fine yarns loop around a repeating pattern of openings across the upper.'],
  ['sole','Sculpted foam','A deep channel cuts through the sidewall where two tiers of foam meet.'],
  ['lace','Laces and eyelets','Flat woven laces pass through six pairs of eyelets. Orange rings mark the final pair for a heel lock.'],
  ['tread','Rubber tread','The tread narrows at the arch. Orange rubber picks out the heel and forefoot.'],
]

function Materials() {
  const scroller = useRef(null)
  const [start, setStart] = useState(true)
  const [end, setEnd] = useState(false)
  useEffect(() => {
    const el = scroller.current
    function update() {
      setStart(el.scrollLeft < 1)
      setEnd(el.scrollLeft + el.clientWidth >= el.scrollWidth - 1)
    }
    update()
    window.addEventListener('resize',update)
    el.addEventListener('scroll',update,{passive:true})
    return () => {
      window.removeEventListener('resize',update)
      el.removeEventListener('scroll',update)
    }
  },[])
  function slide(direction) {
    const el = scroller.current
    const width = el.children[1].offsetLeft - el.children[0].offsetLeft
    el.scrollBy({left:width * direction})
  }
  return <section className="materials" id="materials">
    <div className="strip-title">
      <h2>Material studies</h2>
      <div>
        <button className="circle" disabled={start} onClick={() => slide(-1)} aria-label="Previous material">
          <Icon name="arrow" rotate={180}/>
        </button>
        <button className="circle" disabled={end} onClick={() => slide(1)} aria-label="Next material">
          <Icon name="arrow"/>
        </button>
      </div>
    </div>
    <div className="studies" ref={scroller} tabIndex={0} role="region" aria-label="Material close-ups">
      {studies.map(([file,title,copy]) => <figure key={file}>
        <img src={'/media/'+file+'.jpg'} alt={'Detail of '+title.toLowerCase()} loading="lazy" decoding="async" />
        <figcaption><h3>{title}</h3><p>{copy}</p></figcaption>
      </figure>)}
    </div>
  </section>
}

function Process({play, blocked}) {
  return <section id="process" className="process">
    <div>
      <h2>Behind the film</h2>
      <p>The S–01 began as a set of curves in Blender. Those curves shape the shoe from heel to toe, guiding the knit, the laces and even the path of each stitch.</p>
      <a className="source" href="https://github.com/yoonmax/stride-commercial" target="_blank" rel="noopener noreferrer">
        View source on GitHub<Icon name="arrow" rotate={-45}/>
      </a>
    </div>
    <figure>
      <img src="/media/wire.jpg" alt="Wireframe of the original S–01 model" loading="lazy"/>
      <figcaption>Model topology</figcaption>
    </figure>
    <figure>
      <Loop file="layers" description="Separate shoe components in the assembly sequence" blocked={blocked}/>
      <figcaption>Assembly sequence</figcaption>
    </figure>
    <div className="replay">
      <h3>Motion, engineered.</h3>
      <Play onPlay={play}/>
    </div>
  </section>
}

function App() {
  const [watch, setWatch] = useState(false)
  const play = () => setWatch(true)
  return <>
    <main>
      <Hero play={play} blocked={watch}/>
      <Inspector/>
      <Materials/>
      <Process play={play} blocked={watch}/>
    </main>
    <footer><Wordmark/><span>S–01 Running concept</span><a href="#top">Back to top <Icon name="arrow" rotate={-90}/></a></footer>
    {watch && <Film close={() => setWatch(false)}/>}
  </>
}

createRoot(document.getElementById('root')).render(<App/>)
