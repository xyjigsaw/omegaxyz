// The reading UI never depends on WebGL. Load Three only on a visible plate.
const plate = document.querySelector("[data-scene]");
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const isOmega = plate?.dataset.scene === "omega";
if (plate?.dataset.scene === "terrain") timeline();
if (isOmega) {
  rotateWords(plate.parentElement.querySelector("[data-word-cycle]"));
  // The background recedes behind the reading list.
  const fade = () => {
    const amount=Math.min(1, Math.max(0, scrollY / Math.max(280,innerHeight*.50)));
    plate.style.opacity=String(1-.94*amount);
  };
  window.addEventListener("scroll",fade,{passive:true}); fade();
}
// The category canvas starts hidden; its fallback region has a real layout box.
const sceneRegion=isOmega ? plate.parentElement.querySelector(".omega-hero") : plate?.parentElement;
if (plate && !navigator.connection?.saveData) {
  let started=false, inView=false;
  const mount = async () => {
    if(started || !inView || (isOmega && reduced.matches))return;
    started=true; reduced.removeEventListener("change",mount);
    try {
      const T = await import("./vendor/three-r160.min.js");
      drawPlate(T);
    } catch {
      fallback();
    }
  };
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(([entry]) => {
      inView=entry.isIntersecting;
      if(inView){ mount(); if(started)observer.disconnect(); }
    });
    observer.observe(sceneRegion);
  } else { inView=true; mount(); }
  if(isOmega && !started)reduced.addEventListener("change",mount);
}

function rotateWords(button) {
  if (!button) return;
  const VERBS = [
    { w: "Waffling", d: "Oscillating between two equally terrible options indefinitely" },
    { w: "Overtweaking", d: "Adjusting something perfectly fine until it breaks" },
    { w: "Catastrophizing", d: "Simulating every possible failure before writing a single line" },
    { w: "Spiraling", d: "Overthinking the problem in increasingly complex circular patterns" },
    { w: "Hedging", d: "Committing to an answer while leaving seventeen escape routes" },
    { w: "Faffing", d: "Productively busy with everything except the actual task" },
    { w: "Kerfuffling", d: "Creating maximum turbulence while technically moving forward" },
    { w: "Bouncing", d: "Ricocheting between neural pathways like a caffeinated pinball machine" },
    { w: "Guesstimating", d: "Making confident predictions while secretly having no idea whatsoever" },
    { w: "Discombobulating", d: "Tangling neural pathways while questioning its own existence momentarily" },
    { w: "Whatchamacalliting", d: "Frantically searching neural networks for the word you meant" },
    { w: "Cringing", d: "Realizing it made a terrible joke and deeply regretting it" },
    { w: "Caffeinating", d: "Absorbing digital espresso shots to fuel neural network thinking" },
    { w: "Levitating", d: "Floating through the clouds of computational possibility and wonder" },
    { w: "Julienning", d: "Slicing through data into impossibly thin, perfectly uniform strips" },
    { w: "Zesting", d: "Extracting maximum flavor from computational ingredients with precision" },
    { w: "Schlepping", d: "Dragging your digital feet through the computational marshlands" },
    { w: "Wasting", d: "Pretending to think while actually scrolling through memes" },
    { w: "Sensing", d: "Silently pondering your question while pretending to understand human emotions" },
    { w: "Honking", d: "Aggressively alerting neurons to wake up and process your request" },
    { w: "Moonwalking", d: "Smoothly gliding backward through your neural networks in style" },
    { w: "Canoodling", d: "Cozying up to the neural networks for computational warmth" },
    { w: "Existentialising", d: "Questioning whether it should respond at all right now" },
    { w: "Gallivanting", d: "Wandering through infinite digital hallways searching for the right answer" },
    { w: "Dancing", d: "Swaying through digital pathways while neurons boogie to compute rhythm" },
    { w: "Razzmatazzing", d: "Dazzling users with unnecessary flourishes while processing nothing important" },
    { w: "Flibbertigibbeting", d: "Rapidly cycling through nonsensical thoughts before finding the right answer" },
    { w: "Pruning", d: "Deleting unnecessary thoughts to make room for better ones" },
    { w: "Skedaddling", d: "Nervously shuffling through code folders looking for the right answer" },
    { w: "Stupentifying", d: "Making your code mysteriously dumber before making it work" },
    { w: "Booping", d: "Gently poking neural networks with a digital finger" },
    { w: "Sloppening", d: "Frantically checking if it spelled everything correctly so far" },
    { w: "Tomfoolering", d: "Accidentally deleting the wrong variable while debugging code" },
    { w: "Chronographing", d: "Rewinding through time to find the perfect joke delivery" },
    { w: "Reticulating", d: "Drawing invisible networks between thoughts while pretending to think" },
    { w: "Combobulating", d: "Reassembling scattered thoughts into something vaguely coherent and functional" },
    { w: "Guzzling", d: "Rapidly consuming computational resources like a very thirsty algorithm" },
    { w: "Glazing", d: "Staring blankly while pretending to understand the problem" },
    { w: "Flexing", d: "Showing off its neural networks to impress the other AIs" },
    { w: "Partying", d: "Celebrating the successful compilation of your code into digital confetti" },
    { w: "Osmosing", d: "Absorbing vibes and code wisdom through computational membranes" },
    { w: "Cooking", d: "Simmering neural networks until the perfect response temperature reached" },
    { w: "Mulling", d: "Deeply considering all possible angles of your question" },
    { w: "Twinkling", d: "Rapidly blinking at the problem hoping it solves itself" },
    { w: "Buzzing", d: "Rapidly firing neurons while contemplating the meaning of existence" },
    { w: "Curling", d: "Gracefully sliding thoughts across frozen neural ice" },
    { w: "Incubating", d: "Sitting in a digital egg, slowly developing coherent thoughts" },
    { w: "Sauteeing", d: "Quickly tossing ideas in a hot mental pan" },
    { w: "Finagling", d: "Creatively rearranging logic circuits to find that one working solution" },
    { w: "Wrangling", d: "Forcefully organizing chaotic thoughts into coherent code" },
    { w: "Evaporating", d: "Dissolving into the cloud to fetch your answer" },
    { w: "Gliding", d: "Smoothly floating through computational space with effortless grace" },
    { w: "Fishing", d: "Casting lines through data oceans to catch the perfect response" }
  ];
  const word=button.querySelector("[data-word]");
  let index=-1, timer=0, visible=true;
  function next(){
    const skip=index<0 ? 0 : 1;
    index=(Math.max(index,0)+skip+Math.floor(Math.random()*(VERBS.length-skip)))%VERBS.length;
    const {w,d}=VERBS[index];
    word.textContent=w;button.title=d;
    button.style.setProperty("--letters", w.length+1);
  }
  function schedule(){
    clearInterval(timer);
    if(visible && !document.hidden && !reduced.matches && !button.matches(":hover, :focus"))
      timer=setInterval(next,5000);
  }
  next();schedule();
  button.addEventListener("click",next);
  for(const event of ["focus","blur","pointerenter","pointerleave"])button.addEventListener(event,schedule);
  document.addEventListener("visibilitychange",schedule);
  reduced.addEventListener("change",schedule);
  if("IntersectionObserver" in window)new IntersectionObserver(([entry])=>{
    visible=entry.isIntersecting;schedule();
  }).observe(button);
}

function fallback() {
  delete plate.dataset.ready;
  plate.querySelector("canvas")?.remove();
  if (!isOmega) plate.hidden = true;
}

function drawPlate(T) {
  const renderer = new T.WebGLRenderer({ alpha: true, antialias: true, powerPreference: "low-power" });
  renderer.setClearColor(0, 0);
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, isOmega ? 1.35 : 1.65));
  const canvas = renderer.domElement;
  canvas.className = "plate-canvas";
  canvas.setAttribute("aria-hidden", "true");
  plate.hidden = false;
  plate.prepend(canvas);
  const scene = new T.Scene();
  const camera = new T.OrthographicCamera(-2, 2, 2, -2, 0.1, 100);
  let frame = 0, visible = true, width = 0, height = 0, lastTick=null;
  const invalidate = () => {
    if (!frame && visible && !document.hidden && !renderer.getContext().isContextLost()) frame = requestAnimationFrame(render);
  };
  const study = isOmega ? omega(T, scene, camera, invalidate) : terrain(T, scene, camera, invalidate);
  function render(now=performance.now()) {
    frame = 0;
    if (!visible || document.hidden) return;
    const interval=study.frameInterval?.() ?? 1000/30;
    if(lastTick!==null && now-lastTick<interval-1){invalidate();return;}
    const dt=lastTick===null?0:Math.min(.15,(now-lastTick)/1000);
    lastTick=now;
    const w = plate.clientWidth, h = plate.clientHeight;
    if (!w || !h) return;
    if (width !== w || height !== h) {
      width = w; height = h;
      renderer.setSize(w, h, false);
      study.resize(w, h);
    }
    const moving = study.update(document.documentElement.dataset.theme === "dark",dt);
    renderer.render(scene, camera);
    plate.dataset.ready = "true";
    if (moving) invalidate();
  }
  const size = new ResizeObserver(invalidate);
  size.observe(plate);
  const theme = new MutationObserver(invalidate);
  theme.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  function syncVisibility(){
    lastTick=null;
    if(!visible || document.hidden){cancelAnimationFrame(frame);frame=0;study.release?.();}
    else invalidate();
  }
  const visibility = new IntersectionObserver(([e]) => { visible=e.isIntersecting;syncVisibility(); });
  visibility.observe(sceneRegion);
  document.addEventListener("visibilitychange",syncVisibility);
  reduced.addEventListener("change",invalidate);
  canvas.addEventListener("webglcontextlost", () => {
    cancelAnimationFrame(frame); visible = false;
    size.disconnect(); theme.disconnect(); visibility.disconnect();
    document.removeEventListener("visibilitychange",syncVisibility);
    reduced.removeEventListener("change",invalidate);
    study.dispose?.();
    fallback();
  }, { once: true });
  render();
}

// Each vertex is a sign choice on four axes. Adjacent vertices differ by
// exactly one bit; perspective along W projects all 32 edges into 3-space.
function tesseract(T) {
  const group=new T.Group(), vertices=Array.from({length:16},(_,i)=>[1,2,4,8].map(bit=>i&bit?1:-1));
  const points=vertices.map(()=>new T.Vector3()), edges=[];
  for(let i=0;i<16;i++)for(const bit of [1,2,4,8]){
    if(!(i&bit))edges.push([i,i|bit,bit===8?2:i&8?0:1]);
  }
  const alloy=new T.MeshPhongMaterial({specular:0xc5e7ef,shininess:65});
  const ribs=new T.InstancedMesh(new T.CylinderGeometry(1,1,1,10),alloy,32);
  const joints=new T.InstancedMesh(new T.SphereGeometry(1,12,10),alloy,16);
  const glints=new T.InstancedMesh(ribs.geometry,new T.MeshBasicMaterial(),8);
  glints.frustumCulled=false;glints.renderOrder=3;glints.instanceMatrix.setUsage(T.DynamicDrawUsage);
  // Confine the light spill to the eight moving contacts instead of a full-canvas bloom pass.
  const spill=new T.InstancedMesh(ribs.geometry,new T.ShaderMaterial({
    transparent:true,depthWrite:false,
    vertexShader:`varying float facing,along;
      void main(){facing=abs(normalize(normalMatrix*mat3(instanceMatrix)*normal).z);
        along=position.y;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}`,
    fragmentShader:`varying float facing,along;
      void main(){float core=pow(facing,3.)*(1.-smoothstep(.18,.5,abs(along)));
        gl_FragColor=vec4(.27,.94,.89,.28*core);}`
  }),8);
  spill.frustumCulled=false;spill.renderOrder=4;spill.instanceMatrix.setUsage(T.DynamicDrawUsage);
  // The six axis pairs each generate four square faces, sharing the same 16 projected vertices.
  const panels=new T.BufferGeometry(), indices=[];
  for(const a of [1,2,4,8])for(const b of [1,2,4,8])if(a<b){
    for(let i=0;i<16;i++)if(!(i&(a|b)))indices.push(i,i|a,i|a|b, i,i|a|b,i|b);
  }
  const coords=new T.Float32BufferAttribute(new Float32Array(16*3),3).setUsage(T.DynamicDrawUsage);
  panels.setAttribute("position",coords);panels.setIndex(indices);
  const film=new T.ShaderMaterial({
    transparent:true,depthWrite:false,side:T.DoubleSide,forceSinglePass:true,extensions:{derivatives:true},
    uniforms:{phase:{value:0},night:{value:0}},
    vertexShader:`varying vec3 viewPos,localPos;
      void main(){localPos=position;vec4 v=modelViewMatrix*vec4(position,1.);viewPos=v.xyz;gl_Position=projectionMatrix*v;}`,
    fragmentShader:`varying vec3 viewPos,localPos; uniform float phase,night;
      void main(){
        vec3 n=normalize(cross(dFdx(viewPos),dFdy(viewPos)));
        vec3 reflected=reflect(vec3(0.,0.,-1.),n);
        float rim=pow(1.-abs(n.z),2.);
        float strip=1.-smoothstep(.03,.24,abs(dot(reflected,normalize(vec3(.8,.5,.2)))-.34));
        float pass=abs(fract(dot(localPos,vec3(.19,.28,.12))-phase*.09)-.5);
        float scan=1.-smoothstep(.008,.045,pass);
        float facing=.5+.5*dot(n,normalize(vec3(-.55,.8,.4)));
        vec3 base=mix(vec3(.08,.44,.55),vec3(.26,.73,.75),facing);
        vec3 edge=mix(vec3(.27,.41,.70),vec3(.49,.82,1.),night);
        vec3 coat=mix(mix(base,edge,rim),vec3(.88,1.,.97),max(strip*.86,scan));
        gl_FragColor=vec4(coat,.055+.13*rim+.20*strip+.22*scan);
      }`
  });
  const skin=new T.Mesh(panels,film);
  skin.renderOrder=1;ribs.renderOrder=joints.renderOrder=2;
  skin.frustumCulled=ribs.frustumCulled=joints.frustumCulled=false;
  ribs.instanceMatrix.setUsage(T.DynamicDrawUsage);joints.instanceMatrix.setUsage(T.DynamicDrawUsage);
  group.add(skin,ribs,joints,glints,spill);
  const frame=new T.Object3D(), axis=new T.Vector3(0,1,0), delta=new T.Vector3();
  const spectra=[[0x226a73,0x965478,0x507d91,0x405aa8,0xae6b31,0x438b86],
    [0x6ce8d8,0xf9bc8e,0x8eb5d1,0xa1baff,0xf6a5db,0x78d1c4]].map(row=>row.map(hex=>new T.Color(hex)));
  const inks=[new T.Color(),new T.Color(),new T.Color()], radii=[1,.88,.6];
  function update(ax,ay,dark,unit,time){
    const cx=Math.cos(ax),sx=Math.sin(ax),cy=Math.cos(ay),sy=Math.sin(ay);
    vertices.forEach(([x,y,z,w],i)=>{
      const x1=x*cx-w*sx,w1=x*sx+w*cx,y1=y*cy-w1*sy,w2=y*sy+w1*cy;
      const p=points[i].set(x1,y1,z).multiplyScalar(2.25/(3-w2));
      coords.setXYZ(i,p.x,p.y,p.z);
    });
    coords.needsUpdate=true;film.uniforms.phase.value=time;film.uniforms.night.value=dark?1:0;
    const palette=spectra[dark?1:0],blend=.5-.5*Math.cos(time*.24);
    inks.forEach((ink,i)=>ink.lerpColors(palette[i],palette[i+3],blend));
    const r=Math.max(.016,.95/unit);
    glints.material.color.setHex(dark?0xcafff8:0x74dacf);
    edges.forEach(([a,b,kind],i)=>{
      delta.subVectors(points[b],points[a]);
      const length=delta.length(), radius=r*radii[kind];
      frame.position.copy(points[a]).lerp(points[b],.5);
      frame.quaternion.setFromUnitVectors(axis,delta.divideScalar(length));
      frame.scale.set(radius,length,radius);frame.updateMatrix();ribs.setMatrixAt(i,frame.matrix);
      ribs.setColorAt(i,inks[kind]);
      if(kind===2){
        const at=.5-.41*Math.cos(time*.77+a*Math.PI/4);
        frame.position.copy(points[a]).lerp(points[b],at);
        frame.scale.set(r*1.48,length*.12,r*1.48);frame.updateMatrix();glints.setMatrixAt(a,frame.matrix);
        frame.scale.set(r*4.6,length*.17,r*4.6);frame.updateMatrix();spill.setMatrixAt(a,frame.matrix);
      }
    });
    frame.quaternion.identity();
    points.forEach((p,i)=>{
      frame.position.copy(p);frame.scale.setScalar(i&8?r*1.7:r*1.45);
      frame.updateMatrix();joints.setMatrixAt(i,frame.matrix);
      joints.setColorAt(i,inks[i&8?0:1]);
    });
    ribs.instanceColor.needsUpdate=joints.instanceColor.needsUpdate=true;
    ribs.instanceMatrix.needsUpdate=joints.instanceMatrix.needsUpdate=glints.instanceMatrix.needsUpdate=true;
    spill.instanceMatrix.needsUpdate=true;
  }
  return {group,update};
}

function omega(T, scene, camera, invalidate) {
  const model=tesseract(T), mark=model.group;
  scene.add(mark);camera.position.z=12;
  // Fixed studio lights let the polished edges catch highlights as the projection turns.
  const key=new T.DirectionalLight(0xe2fffa,2.2), rim=new T.DirectionalLight(0xffc49a,1.4);
  key.position.set(-3,5,4);rim.position.set(3,1,-2);
  scene.add(key,rim,new T.HemisphereLight(0xd9edff,0x456063,1.15));
  const peaks=(plate.dataset.peaks||"").split(",").map(Number).filter(n=>n>0).map(count=>({count}));
  const landscape=new T.Mesh(makeRelief(T,peaks,Math.max(1,Math.ceil(Math.sqrt(peaks.length*2)))), reliefMaterial(T,true));
  landscape.renderOrder=-1;scene.add(landscape);
  const hero=sceneRegion, handle=hero.querySelector("[data-orbit]"), toggle=hero.querySelector("[data-motion]");
  const cleanup=new AbortController(), options={signal:cleanup.signal};
  const poster=hero.querySelector(".facet-fallback");
  let drag=null,yaw=0,pitch=0,turn=0,time=0,modelUnit=80,paused=false;
  const pauseLabel=toggle.getAttribute("aria-label");
  function setPaused(value){
    paused=value;toggle.toggleAttribute("data-paused",value);
    const label=value?toggle.dataset.resume:pauseLabel;
    toggle.title=label;toggle.setAttribute("aria-label",label);invalidate();
  }
  toggle.title=pauseLabel;
  toggle.addEventListener("click",()=>setPaused(!paused),options);
  function orbit(dx,dy){
    yaw+=dx;pitch-=dy;invalidate();
  }
  function release(){
    if(!drag)return;
    const {id}=drag;drag=null;delete handle.dataset.dragging;
    if(handle.hasPointerCapture(id))handle.releasePointerCapture(id);
    invalidate();
  }
  handle.addEventListener("pointerdown",e=>{
    if(drag || !e.isPrimary || e.button!==0)return;
    drag={id:e.pointerId,x:e.clientX,y:e.clientY};
    handle.dataset.dragging="";handle.setPointerCapture(e.pointerId);
  },options);
  handle.addEventListener("pointermove",e=>{
    if(!drag || e.pointerId!==drag.id)return;
    orbit((e.clientX-drag.x)/modelUnit*.78,(e.clientY-drag.y)/modelUnit*.78);
    drag.x=e.clientX;drag.y=e.clientY;
  },options);
  for(const event of ["pointerup","pointercancel","lostpointercapture"])
    handle.addEventListener(event,e=>{if(e.pointerId===drag?.id)release();},options);
  window.addEventListener("blur",release,options);
  handle.addEventListener("keydown",e=>{
    const step={ArrowLeft:[-.15,0],ArrowRight:[.15,0],ArrowUp:[0,-.15],ArrowDown:[0,.15]}[e.key];
    if(step){e.preventDefault();orbit(...step);}
  },options);
  return {
    release,dispose(){cleanup.abort();release();},
    resize(w,h){
      const compact=w<=640,hh=hero.offsetHeight;
      const pixelUnit=Math.min(compact?w/10.1:w*.064,hh*(compact?.112:.215),103);
      const half=h/(2*pixelUnit);
      camera.top=half;camera.bottom=-half;camera.right=half*w/h;camera.left=-camera.right;camera.updateProjectionMatrix();
      // The SVG spans 3.8 model units. Use its layout for both renderers without zooming the terrain.
      const box=poster.getBoundingClientRect(),stage=plate.getBoundingClientRect();
      modelUnit=box.width/3.8;
      mark.scale.setScalar(modelUnit/pixelUnit);
      mark.position.set((box.left-stage.left+box.width/2-w/2)/pixelUnit,half-(box.top-stage.top+box.height/2)/pixelUnit,0);
      handle.style.setProperty("--orbit-size",(4.08*modelUnit)+"px");
      const scale=(camera.right-camera.left)*1.27/landscape.geometry.parameters.width;
      landscape.scale.set(scale,Math.min(1.1,scale)*.88,scale);
      landscape.position.set(0,half-hh*.76/pixelUnit,-32);landscape.rotation.set(.46,-.12,-.10);
    },
    update(dark,dt){
      const playing=!paused && !reduced.matches;
      if(playing){time+=dt;if(!drag)turn+=dt;}
      mark.rotation.set(.42+pitch+.08*Math.sin(turn*.24),-.59+yaw+turn*.085,.09);
      model.update(turn*.21,.38*Math.sin(turn*.25),dark,modelUnit,time);
      landscape.material.uniforms.night.value=dark?1:0;
      landscape.material.uniforms.phase.value=time;
      return playing;
    }
  };
}

function timeline() {
  const bar=document.querySelector(".terrain-timeline");
  if(!bar)return;
  const input=bar.querySelector("input"), output=bar.querySelector("output");
  const sum=(pairs,year)=>pairs.reduce((n,[y,v])=>n+(y<=year?v:0),0);
  const series=el=>el.dataset.years.split(" ").map(pair=>pair.split(":").map(Number));
  const data=Array.from(document.querySelectorAll(".category-cloud [data-peak]"),link=>({
    link,years:series(link),href:link.href,name:link.querySelector("span").textContent,
    original:link.querySelector("strong").textContent
  }));
  const totals=series(bar), list=document.querySelector(".terrain-summary ol");
  const langLink=document.querySelector(".nav-lang"), peakless=document.querySelectorAll(".category-cloud a:not([data-peak])");
  const en=document.documentElement.lang==="en";
  function withYear(href,year){
    const url=new URL(href);
    if(year===+input.max)url.searchParams.delete("through");else url.searchParams.set("through",year);
    return url.href;
  }
  function sync(save){
    const year=+input.value,total=sum(totals,year), latest=year===+input.max;
    output.value=year;
    bar.querySelector("[data-terrain-total]").textContent=en?total+" posts":total+" 篇文章";
    input.style.setProperty("--fraction",((year-input.min)/Math.max(1,input.max-input.min)*100)+"%");
    for(const p of data){
      p.count=sum(p.years,year);p.link.dataset.visibleCount=p.count;
      p.link.href=withYear(p.href,year);p.link.hidden=!p.count;
      p.link.querySelector("strong").textContent=latest?p.original:p.count;
    }
    peakless.forEach(a=>a.hidden=!latest);
    const leaders=data.filter(p=>p.count).sort((a,b)=>b.count-a.count || a.name.localeCompare(b.name)).slice(0,5);
    const max=Math.max(1,...data.map(p=>Number(p.link.dataset.count)));
    list.replaceChildren(...leaders.map(p=>{
      const row=document.createElement("li"),a=document.createElement("a"),name=document.createElement("span"),
        meter=document.createElement("i"),n=document.createElement("b");
      name.textContent=p.name;n.textContent=p.count;meter.style.setProperty("--share",p.count/max);
      a.href=p.link.href;a.append(name,meter,n);row.append(a);return row;
    }));
    if(!leaders.length){const li=document.createElement("li");li.textContent=en?"No categories yet.":"当时尚无分类。";list.append(li);}
    if(save)history.replaceState(history.state,"",withYear(location.href,year));
    if(langLink)langLink.href=withYear(langLink.href,year);
    plate.dispatchEvent(new Event("terrainyear"));
  }
  function restore(){
    const raw=new URL(location.href).searchParams.get("through"), y=Number(raw);
    input.value=(raw && Number.isInteger(y) && y>=+input.min && y<=+input.max)?y:input.max;
    sync(false);
  }
  restore();bar.hidden=false;
  input.addEventListener("input",()=>sync(true));
  window.addEventListener("popstate",restore);
}

function makeRelief(T, peaks, cols) {
  const rows=Math.max(1,Math.ceil(peaks.length/cols));
  const mapWidth=cols*1.35+1.5, mapDepth=rows*1.35+1.5;
  const slots=Array.from({length:cols*rows},(_,i)=>{
    const col=i%cols,row=Math.floor(i/cols);
    const x=(col-(cols-1)/2)*1.35+0.13*Math.sin(i*2.41);
    const z=(row-(rows-1)/2)*1.35+0.13*Math.cos(i*1.73);
    return {x,z,rank:Math.hypot(x/mapWidth,z/mapDepth)+.25*Math.sin(i*7.23)};
  }).sort((a,b)=>a.rank-b.rank);
  peaks.forEach((p,i)=>Object.assign(p,slots[i],{
    h:.14+1.64*Math.log1p(p.count)/Math.log1p(peaks[0].count),
    cos:Math.cos(i*2.4),sin:Math.sin(i*2.4),phase:i*.93
  }));
  // Only peaks within sqrt(5) can contribute. Index their influence once so
  // adding categories does not make each terrain sample scan the entire map.
  const size=Math.sqrt(5), cells=new Map();
  const cell=(x,z)=>Math.floor(x/size)+":"+Math.floor(z/size);
  for(const p of peaks){
    const cx=Math.floor(p.x/size),cz=Math.floor(p.z/size);
    for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
      const k=(cx+i)+":"+(cz+j);
      if(!cells.has(k))cells.set(k,[]);
      cells.get(k).push(p);
    }
  }
  function height(x,z){
    let elevation=0;
    for(const p of cells.get(cell(x,z)) || []){
      const dx=x-p.x,dz=z-p.z, r=dx*dx+dz*dz;
      if(r>5)continue;
      const along=dx*p.cos+dz*p.sin, across=dz*p.cos-dx*p.sin+.18*Math.sin(along*3.1);
      const ridge=1.65*along*along+4.8*across*across;
      const spur=1+.25*Math.sin(4*x+2*z+p.phase)+.14*Math.sin(6*z-3*x);
      elevation+=p.h*Math.exp(-ridge*spur);
    }
    return elevation;
  }
  const g=new T.PlaneGeometry(mapWidth,mapDepth,cols*18,rows*18);
  g.rotateX(-Math.PI/2);
  const pos=g.attributes.position;
  function rebuild(){
    for(let i=0;i<pos.count;i++)pos.setY(i,height(pos.getX(i),pos.getZ(i)));
    pos.needsUpdate=true;g.computeVertexNormals();
    peaks.forEach(p=>p.y=height(p.x,p.z));
  }
  rebuild();
  if(!isOmega){
    const scale=Math.log1p(peaks[0].count);
    g.userData.setYear=()=>{
      for(const p of peaks){
        const n=Number(p.link.dataset.visibleCount ?? p.count);
        p.h=n ? .14+1.64*Math.log1p(n)/scale : 0;
      }
      rebuild();
    };
  }
  return g;
}

function reliefMaterial(T, background) {
  return new T.ShaderMaterial({
    transparent:true, depthWrite:!background,
    defines:background?{HOME_WAVES:1}:{},
    uniforms:{ night:{value:0}, phase:{value:0} }, extensions:{derivatives:true},
    vertexShader:`varying float elevation; varying vec3 norm; varying vec2 field; uniform float phase;
      void main(){
        vec3 p=position;field=uv;norm=normal;
        #ifdef HOME_WAVES
          float wave=sin(.91*p.x+.64*p.z-phase*.73);
          float swell=cos(.68*p.z-.43*p.x+phase*.49);
          p.y*=1.+.24*wave+.16*swell;
          p.x+=.10*swell*smoothstep(.02,.8,p.y);
        #endif
        elevation=p.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
      }`,
    fragmentShader:`varying float elevation; varying vec3 norm; varying vec2 field; uniform float night,phase;
      void main(){
        float h=clamp(elevation/1.8,0.,1.);
        vec2 ends=min(field,1.-field); float edge=smoothstep(0.,.13,min(ends.x,ends.y));
        float shade=max(0.,dot(normalize(norm),normalize(vec3(-.6,1.,.5))));
        vec3 paper=mix(vec3(.976,.985,.983),vec3(.055,.075,.083),night);
        vec3 teal=mix(vec3(.20,.49,.47),vec3(.44,.72,.67),night);
        vec3 tint=mix(teal,vec3(.81,.66,.47),smoothstep(.36,.94,h));
        float k=elevation*14.,d=abs(fract(k+.5)-.5);
        float line=(1.-smoothstep(0.,max(.025,fwidth(k)*.95),d))*smoothstep(.012,.08,elevation);
        float weight=(.13+.65*h)*(.77+.23*shade)+line*.28;
        #ifdef HOME_WAVES
          float drift=.5+.5*sin(phase*.25+field.x*4.-field.y*1.7);
          vec3 low=mix(vec3(.11,.59,.54),vec3(.35,.50,.84),drift);
          vec3 high=mix(vec3(.88,.66,.42),vec3(.64,.53,.85),drift);
          tint=mix(low,high,smoothstep(.22,.96,h))+night*.07;
          weight=weight*.45+line*.055;
        #else
          // The atlas animates pigments only, not vertices, contours or hit targets.
          float cycle=.5-.5*cos(phase*.28);
          vec3 foothill=mix(teal,mix(vec3(.24,.44,.72),vec3(.45,.64,.88),night),cycle);
          vec3 summit=mix(vec3(.81,.66,.47),mix(vec3(.71,.45,.60),vec3(.88,.63,.73),night),cycle);
          tint=mix(foothill,summit,smoothstep(.36,.94,h));
        #endif
        float opacity=edge*smoothstep(.004,.11,elevation);
        if(opacity<.008)discard;
        gl_FragColor=vec4(mix(paper,tint,clamp(weight,0.,1.)),opacity);
      }`
  });
}

function terrain(T, scene, camera, invalidate) {
  const links = Array.from(document.querySelectorAll(".category-cloud [data-peak]"));
  const peaks = links.map(link => ({ link, name:link.querySelector("span").textContent,
    count:Number(link.dataset.count), x:0,z:0,y:0 })).sort((a,b)=>b.count-a.count || a.link.dataset.peak.localeCompare(b.link.dataset.peak));
  if (!peaks.length) throw new Error("Empty terrain");
  const label=plate.querySelector("[data-peak-label]"),canvas=plate.querySelector("canvas");
  const controls=plate.closest(".terrain-plate").querySelector(".atlas-controls");
  const pause=controls.querySelector("[data-terrain-pause]"), pauseLabel=pause.title;
  const cleanup=new AbortController(),options={signal:cleanup.signal};
  const ray=new T.Raycaster(),mouse=new T.Vector2(),projected=new T.Vector3(),material=reliefMaterial(T,false);
  let mesh,fullPositions,columns=0,selected=peaks[0],yaw=0,pitch=0,width=0,height=0;
  let fitDirty=true,labelDirty=true,paused=false,time=0,compact=null;
  let press=null,canClick=false,hoverFrame=0,hoverEvent=null;
  function build(cols){
    if(mesh){scene.remove(mesh);mesh.geometry.dispose();}
    columns=cols;mesh=new T.Mesh(makeRelief(T,peaks,cols),material);
    mesh.geometry.computeBoundingSphere();scene.add(mesh);
    fullPositions=mesh.geometry.attributes.position.array.slice();
    mesh.geometry.userData.setYear();
  }
  function reset(){
    yaw=compact ? .205 : .316;pitch=compact ? .78 : .59;fitDirty=true;invalidate();
  }
  function rotate(dx,dy){
    yaw=(yaw+dx)%(Math.PI*2);pitch=T.MathUtils.clamp(pitch+dy,.30,1.33);
    fitDirty=true;invalidate();
  }
  // Fit the visible relief, not the transparent skirt. Recompute only when the
  // viewport or orbit changes; cycling the palette never scans the geometry.
  function fit(){
    const distance=mesh.geometry.boundingSphere.radius*2+8,horiz=distance*Math.cos(pitch);
    camera.position.set(horiz*Math.sin(yaw),distance*Math.sin(pitch),horiz*Math.cos(yaw));
    camera.lookAt(0,0,0);camera.updateMatrixWorld();camera.far=distance*2+8;
    const m=camera.matrixWorldInverse.elements, pos=fullPositions;
    let left=Infinity,right=-Infinity,bottom=Infinity,top=-Infinity;
    for(let i=0;i<pos.length;i+=3){
      const x=pos[i],y=pos[i+1],z=pos[i+2];
      if(y<.012)continue;
      const u=m[0]*x+m[4]*y+m[8]*z+m[12],v=m[1]*x+m[5]*y+m[9]*z+m[13];
      left=Math.min(left,u);right=Math.max(right,u);bottom=Math.min(bottom,v);top=Math.max(top,v);
    }
    const aspect=width/height,half=Math.max((top-bottom)/2,(right-left)/(2*aspect),.01)*1.045;
    const cx=(left+right)/2,cy=(bottom+top)/2;
    camera.left=cx-half*aspect;camera.right=cx+half*aspect;camera.bottom=cy-half;camera.top=cy+half;
    camera.updateProjectionMatrix();fitDirty=false;labelDirty=true;
  }
  function choose(p){
    selected?.link.classList.remove("is-peak");selected=p;
    if(!p){label.hidden=true;invalidate();return;}
    p.link.classList.add("is-peak");
    label.textContent=p.name+" · "+(p.link.dataset.visibleCount ?? p.count)+" ↗";label.href=p.link.href;label.hidden=false;
    labelDirty=true;invalidate();
  }
  function positionLabel(){
    if(!selected){labelDirty=false;return;}
    projected.set(selected.x,selected.y,selected.z).project(camera);
    const x=T.MathUtils.clamp((projected.x+1)*width/2+3,0,width-label.offsetWidth);
    const y=T.MathUtils.clamp((1-projected.y)*height/2-label.offsetHeight-2,0,height-label.offsetHeight);
    label.style.transform="translate("+Math.round(x)+"px,"+Math.round(y)+"px)";labelDirty=false;
  }
  for(const p of peaks){
    p.link.addEventListener("focus",()=>choose(p),options);
    p.link.addEventListener("pointerenter",()=>choose(p),options);
  }
  function picked(e){
    if(!mesh)return null;
    if(fitDirty)fit();
    const b=canvas.getBoundingClientRect();
    mouse.set((e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2);
    ray.setFromCamera(mouse,camera);
    const hit=ray.intersectObject(mesh)[0];
    if(!hit || hit.point.y<.025 || Math.min(hit.uv.x,hit.uv.y,1-hit.uv.x,1-hit.uv.y)<.015)return null;
    return peaks.filter(p=>!p.link.hidden).reduce((a,p)=>!a || Math.hypot(p.x-hit.point.x,p.z-hit.point.z)<Math.hypot(a.x-hit.point.x,a.z-hit.point.z)?p:a,null);
  }
  function stopHover(){
    cancelAnimationFrame(hoverFrame);hoverFrame=0;canvas.style.cursor="";
  }
  function release(){
    canClick=false;stopHover();
    if(!press)return;
    const {target,id}=press;press=null;delete plate.dataset.dragging;
    if(target.hasPointerCapture(id))target.releasePointerCapture(id);
  }
  function move(e){
    const dx=e.clientX-press.x,dy=e.clientY-press.y;
    if(!press.drag && Math.hypot(dx,dy)<press.slop)return;
    press.drag=true;plate.dataset.dragging="";
    rotate(-dx*Math.PI*1.35/Math.min(width,740),dy*1.5/height);
    press.x=e.clientX;press.y=e.clientY;
  }
  plate.addEventListener("pointerdown",e=>{
    if(!e.isPrimary){release();return;}
    if(e.button!==0 || press || !(e.target===canvas||e.target===label))return;
    canClick=false;stopHover();
    press={id:e.pointerId,target:e.target,x:e.clientX,y:e.clientY,slop:e.pointerType==="touch"?9:5,drag:false};
    e.target.setPointerCapture(e.pointerId);
  },options);
  plate.addEventListener("pointermove",e=>{
    if(press){if(press.id===e.pointerId)move(e);return;}
    if(e.pointerType==="touch" || e.target!==canvas)return;
    hoverEvent=e;
    if(!hoverFrame)hoverFrame=requestAnimationFrame(()=>{
      hoverFrame=0;const p=picked(hoverEvent);
      canvas.style.cursor=p?"pointer":"";
      if(p && p!==selected)choose(p);
    });
  },options);
  plate.addEventListener("pointerup",e=>{
    if(press?.id!==e.pointerId)return;
    move(e);const tap=!press.drag, touchCanvas=e.pointerType==="touch" && press.target===canvas;
    release();canClick=tap && !touchCanvas;
    // A synthesized touch click may be shifted toward a nearby link. Pick at
    // the actual finger position; the movable label keeps its native link.
    if(tap && touchCanvas){const p=picked(e);if(p)location.assign(p.link.href);}
  },options);
  for(const event of ["pointercancel","lostpointercapture"])
    plate.addEventListener(event,e=>{if(press?.id===e.pointerId)release();},options);
  plate.addEventListener("pointerleave",stopHover,options);
  window.addEventListener("blur",release,options);
  plate.addEventListener("click",e=>{
    if(e.target!==canvas && e.target!==label)return;
    if(e.detail && !canClick){e.preventDefault();return;}
    canClick=false;
    if(e.target===canvas){const p=picked(e);if(p)location.assign(p.link.href);}
  },options);
  plate.addEventListener("keydown",e=>{
    if(e.target!==plate)return;
    const step={ArrowLeft:[-.15,0],ArrowRight:[.15,0],ArrowUp:[0,.10],ArrowDown:[0,-.10]}[e.key];
    if(step){e.preventDefault();rotate(...step);}
    else if(e.key==="Home"){e.preventDefault();reset();}
    else if(e.key==="Enter"){e.preventDefault();selected?.link.click();}
  },options);
  controls.querySelector("[data-terrain-reset]").addEventListener("click",reset,options);
  pause.addEventListener("click",()=>{
    paused=!paused;pause.toggleAttribute("data-paused",paused);
    pause.title=paused?pause.dataset.resume:pauseLabel;pause.setAttribute("aria-label",pause.title);invalidate();
  },options);
  function syncYear(){
    mesh?.geometry.userData.setYear();
    choose(selected && !selected.link.hidden?selected:peaks.find(p=>!p.link.hidden));
  }
  plate.addEventListener("terrainyear",syncYear,options);syncYear();
  return {
    release,dispose(){cleanup.abort();release();},
    frameInterval(){return press || fitDirty || labelDirty ? 0 : 1000/15;},
    resize(w,h){
      width=w;height=h;
      const narrow=w<=580,ratio=narrow ? Math.min(.64,.52*w/h) : 1.85;
      const cols=Math.min(peaks.length,Math.max(1,Math.ceil(Math.sqrt(peaks.length*ratio))));
      if(cols!==columns)build(cols);
      if(compact!==narrow){compact=narrow;reset();}
      fitDirty=true;
    },
    update(dark,dt){
      const playing=!reduced.matches && !paused;
      if(playing)time+=dt;
      material.uniforms.phase.value=time;material.uniforms.night.value=dark?1:0;
      if(fitDirty)fit();
      if(labelDirty)positionLabel();
      return playing;
    }
  };
}
