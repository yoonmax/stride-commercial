import React, {Suspense, useEffect, useImperativeHandle, useMemo, useRef} from 'react'
import {Canvas, useFrame, useLoader, useThree} from '@react-three/fiber'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {Box3, MathUtils, Vector3} from 'three'

const offsets = {Support:1.75, Upper:.86, Lining:0, Insole:-.25, Foam:-.49, Plate:-.74, Outsole:-1.22}
const {lerp, clamp, smoothstep} = MathUtils

// The foam bulges laterally while compressing. The upper travels with
// the foam, and the tread stays planted. This is a conceptual illustration.
function addCushionShader(material, compression) {
  material.onBeforeCompile = shader => {
    shader.uniforms.uLoad = compression
    shader.vertexShader = 'uniform float uLoad;\n' + shader.vertexShader.replace(
      '#include <begin_vertex>',
      `#include <begin_vertex>
       float heel = smoothstep(-1.3,1.0,position.x);
       float load = uLoad * (0.55 + 0.45 * heel);
       float bed = .246 + .112 * heel;
       float t = clamp((position.y-.047)/bed, 0., 1.);
       transformed.y -= bed * .41 * t * load;
       transformed.z *= 1.0 + load * sin(3.141593*t) * .145;`
    )
  }
}

// Two soft contact patches, plus a widening wave under the heel.
// All distances use the same local coordinates as the exported Blender shoe.
const groundVertex = `
  varying vec2 floorPoint;
  void main() {
    floorPoint = position.xy;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
  }`
const groundFragment = `
  varying vec2 floorPoint;
  uniform float uGround;
  uniform float uLoad;
  void main() {
    vec2 p = floorPoint;
    float heel = length((p - vec2(.82,0.)) * vec2(.92,1.08));
    float toe = length((p + vec2(.38,0.)) * vec2(.85,1.));
    float contact = exp(-4.4*heel*heel) + exp(-5.4*toe*toe);
    float wave = abs(heel - (.5+.31*uLoad));
    float line = 1. - smoothstep(.003,.008+fwidth(heel),wave);
    float glow = exp(-13.*wave) + .36*contact;
    float signal = uLoad * (.82*line + .46*glow);
    vec3 rgb = mix(vec3(.015),vec3(1.,.32,.08),smoothstep(.0,.44,signal));
    gl_FragColor = vec4(rgb, uGround * clamp(.82*contact + signal,0.,1.));
  }`

function Product({motion, focus, pressure, ready, reduced, controls}) {
  const {scene} = useLoader(GLTFLoader,'/shoe.glb')
  const invalidate = useThree(s => s.invalidate)
  const pivot = useRef()
  const transform = useRef()
  const compression = useMemo(() => ({value:0}), [])
  const floorMaterial = useRef()
  const floor = useMemo(() => ({uGround:{value:0}, uLoad:{value:0}}), [])
  const {pieces, centers} = useMemo(() => {
    const pieces = [], centers = {}
    for (const [part, distance] of Object.entries(offsets)) {
      const layer = scene.getObjectByName(part)
      centers[part] = new Box3().setFromObject(layer).getCenter(new Vector3()).y
      layer.traverse(mesh => {
        if (!mesh.isMesh) return
        const base = part === 'Foam' && mesh.material.name === 'Foam Stone'
        addCushionShader(mesh.material,compression)
        pieces.push({mesh, part, distance:base ? -.98 : distance})
      })
    }
    return {pieces,centers}
  }, [scene,compression])
  useEffect(() => {
    controls.current.draw = invalidate
    ready()
    return () => { controls.current.draw = null }
  }, [controls,invalidate,ready])

  useEffect(() => { invalidate() }, [invalidate, focus, pressure, reduced])

  useFrame(({size,camera},dt) => {
    const c = controls.current
    let moving = false
    const ease = (from,to,k=12) => {
      if (reduced || Math.abs(to-from) < .0003) return to
      moving = true
      return lerp(from,to,1-Math.exp(-k*Math.min(.055,dt)))
    }
    const progress = motion.current
    const exploded = focus ? 0 : smoothstep(progress,.1,.76)*(1-smoothstep(progress,1.2,1.62))
    const ground = smoothstep(progress,1.25,1.8)
    const impact = smoothstep(progress,1.68,1.84)*(1-smoothstep(progress,1.85,1.99))
    compression.value = ease(compression.value,pressure ? 1 : impact, pressure ? 11 : 16)
    const cameraX = focus ? (focus==='Outsole'?-1:.58) : lerp(lerp(.37,.13,exploded),.10,ground)
    const cameraY = focus ? -.24 : lerp(.46,-.32,exploded)*(1-ground)
    pivot.current.rotation.x = ease(pivot.current.rotation.x, cameraX + c.pitch)
    pivot.current.rotation.y = ease(pivot.current.rotation.y, cameraY + c.yaw)
    pivot.current.rotation.z = ease(pivot.current.rotation.z, .09*(1-ground)*(1-exploded))
    transform.current.position.y = ease(transform.current.position.y,focus ? -centers[focus] : -.57 - .31*exploded + .13 * ground)
    for (const {mesh,part,distance} of pieces) {
      mesh.visible = !focus || part === focus
      mesh.position.y = ease(mesh.position.y, distance*exploded)
    }
    const uniforms = floorMaterial.current.uniforms
    uniforms.uGround.value = ease(uniforms.uGround.value, ground)
    uniforms.uLoad.value = compression.value
    const span = Math.max(3.74 * size.height/size.width, 2.45 + 2.48 * exploded)
    camera.position.z = ease(camera.position.z, span/(.5359*c.zoom))
    if (moving) invalidate()
  })
  return <group ref={pivot} rotation={[.37,.46,.09,'YXZ']}>
    <group ref={transform} position={[0,-.57,0]}>
      <primitive object={scene}/>
      <mesh position={[0,-.003,0]} rotation={[-Math.PI/2,0,0]}>
        <planeGeometry args={[4,2.4]} />
        <shaderMaterial ref={floorMaterial} transparent depthWrite={false} uniforms={floor}
          vertexShader={groundVertex} fragmentShader={groundFragment}/>
      </mesh>
    </group>
  </group>
}

export default function Model({ref, lost, ...props}) {
  const controls = useRef({pitch:0,yaw:0,zoom:1,draw:null})
  const drag = useRef(null)
  const c = controls.current

  useImperativeHandle(ref, () => ({
    zoom(by) { c.zoom = clamp(c.zoom * 1.24**by, .65, 2.7); c.draw?.() },
    reset() { c.yaw = c.pitch = 0; c.zoom = 1; c.draw?.() },
    redraw() { c.draw?.() }
  }),[c])

  function down(e) {
    if (!e.isPrimary || e.button !== 0) return
    e.currentTarget.setPointerCapture(e.pointerId)
    drag.current = {x:e.clientX, y:e.clientY, pitch:c.pitch, yaw:c.yaw}
  }
  function move(e) {
    const d = drag.current
    if (!e.isPrimary || !d) return
    c.yaw = d.yaw + (e.clientX-d.x)*.012
    c.pitch = clamp(d.pitch + (e.clientY-d.y)*.009,-1.95,1.5)
    c.draw?.()
  }
  function keys(e) {
    const key = e.key
    if (!['ArrowLeft','ArrowUp','ArrowDown','ArrowRight'].includes(key)) return
    e.preventDefault()
    if (key === 'ArrowLeft' || key === 'ArrowRight') c.yaw += key === 'ArrowRight' ? .3 : -.3
    else c.pitch = clamp(c.pitch+(key==='ArrowDown' ? .22 : -.22),-1.95,1.5)
    c.draw?.()
  }
  return <div onPointerDown={down} onPointerMove={move} onLostPointerCapture={() => {drag.current = null}}
    className="drag-zone" role="group" aria-label="3D shoe. Drag or use arrow keys to rotate." tabIndex={0} onKeyDown={keys}>
    <Canvas frameloop="demand" dpr={[1,1.65]} camera={{position:[0,0,5], fov:30}}
      onCreated={({gl}) => gl.domElement.addEventListener('webglcontextlost', lost, {once:true})}>
      <hemisphereLight args={['#fffafa','#aba098', .87]}/>
      <directionalLight position={[-3,5,3]} color="#fff4e8" intensity={2.25}/>
      <directionalLight position={[3,3,-4]} color="#eef4ff" intensity={3.65}/>
      <directionalLight position={[4,-1,1]} color="#ffebe4" intensity={.58}/>
      <Suspense fallback={null}><Product {...props} controls={controls}/></Suspense>
    </Canvas>
  </div>
}
