(() => {
  const root = document.querySelector('#top');
  const all = selector => [...root.querySelectorAll(selector)];
  const get = selector => root.querySelector(selector);
  const slides = all('article'), audio = all('audio');
  const host = get('#host'), cast = get('#cast'), caption = get('#caption');
  const toggle = get('#toggle'), sound = get('#sound');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const lengths = [28.24,9.98,12.09,11.45];
  const levels = Object.values({"intro": "000000133331000233332133310000000000233332133102333210000012333233333311233323213200000000133233322233333312333322000000000000133113331112333313313213333212321332100000000033332333113333213331133322312322323333331001323202322210021100000000000000000000000000002333331000000133332133333131111333333331000000000001333101002333322333311000001233323332001333320000133333321003332333222333100000013333333101321123221000000000000000000011123331000000000000033233333133333332000000000013323111333123310233311133320000000000002331113311022210000000023331100232100000000000", "cases": "0000000002331332333333200000023310001330023331123321233233223323332100233320000001332200020110003333210000000000001333310013333331001000033210003310000033102332000000000000001232133323322333210002333220000000000013313210033212221000000000000", "projects": "0011332102333333103331331000000033333211033320131220013321232211232023333223320003333331000000000000233330333111333210000000000000013333111233222100000000000023332013310100233221000000000332200100000", "contact": "111001233313312332110133102332033221000000000000001312320013333112320332113331113332123331000023311133311233132333232110000111110100101332113333313333333321132211111111100001000000002333333333333201232233333210000122222210000000"});
  const speech = [levels[0],levels[2],levels[1],levels[3]];
  const lines = [
    [[0,'Hey, welcome! I’m Kumar Satyam Tanti.'],[2.8,'My journey started with aeronautical engineering,'],[6.4,'took me through artificial intelligence,'],[8.8,'and eventually brought me into the world of product management.'],[12.6,'I’ve always been curious about why people face certain problems'],[16.6,'and how technology can make their lives a little easier.'],[20,'Here, you’ll discover what I’ve built, how I think,'],[24.3,'and the problems I love solving.']],
    [[0,'Every project here started with a problem that made me curious.'],[6.1,'Let me show you what I built.']],
    [[0,'This is where I put myself in the user’s shoes'],[4.2,'and explore how a product could be better'],[8.3,'to the user and to the company.']],
    [[0,'Thanks for stopping by.'],[2.3,'If you think we could build something interesting together,'],[7.6,'I’d love to hear from you.']]
  ];
  let index = 0, t = 0, previous = performance.now(), muted = false, ended = false;
  let paused = motion.matches, away = false, pending = false, generation = 0;
  const progress = ['Introduction','Projects','Case studies','Contact'].map((title,i) => {
    const button = document.createElement('button');
    button.setAttribute('aria-label',title);
    button.onclick = () => jump(i);
    get('.tracks').append(button);
    return button;
  });
  function controls(){
    toggle.textContent = ended ? '↺' : paused ? '▶' : 'Ⅱ';
    toggle.setAttribute('aria-label', (ended ? 'Replay' : paused ? 'Play' : 'Pause')+' presentation');
    sound.textContent = muted ? 'Unmute' : 'Mute';
  }
  function stop(){
    generation++;
    pending = false;
    audio[index].pause();
  }
  function play(){
    controls();
    previous = performance.now();
    if (muted || paused || away || ended) return;
    const clip = audio[index], ticket = ++generation;
    pending = true;
    clip.currentTime = t;
    function silent(){
      if (ticket !== generation) return;
      stop();
      muted = true;
      controls();
    }
    clip.play().then(() => {
      if (ticket === generation) pending = false;
    }).catch(silent);
    setTimeout(() => { if (pending) silent(); }, 2200);
  }
  function jump(i){
    stop();
    index = i;
    t = 0;
    ended = paused = false;
    slides.forEach((slide,n) => {
      slide.inert = i !== n;
      slide.className = n === i ? 'current' : n < i ? 'past' : '';
    });
    root.dataset.scene = i;
    play();
    paint();
  }
  const intro = slides[0].querySelector('h1');
  const introCopy = slides[0].querySelector('p');
  const beats = [
    [0, intro.innerHTML, introCopy.textContent],
    [3.1, 'It began with <em>aircraft.</em>', 'I studied aeronautical engineering before moving into AI.'],
    [9.2, 'Why <em>product?</em>', 'I wanted to understand which problems were worth solving.'],
    [19.9, 'Inside <em>my work.</em>', 'Aircraft drawings, voice orders and the decisions behind them.']
  ];
  let activeBeat = -1;
  function paint(){
    if (index === 0) {
      const beat = beats.filter(row => row[0] <= t).length - 1;
      if (beat !== activeBeat) {
        activeBeat = beat;
        intro.innerHTML = beats[beat][1];
        introCopy.textContent = beats[beat][2];
        if (!motion.matches && beat) {
          [intro,introCopy].forEach(el => el.animate(
            [{opacity:0,transform:'translateX(28px)'},{opacity:1,transform:'translateX(0)'}],
            {duration:580,easing:'ease-out'}));
        }
      }
    }
    const elapsed = lengths[index] - t;
    const entrance = index === 0 ? 2 : 1.1;
    const moving = !motion.matches && (t < entrance || elapsed < 1.1);
    let pose = 35, x = 0;
    if (!motion.matches){
      if (moving){
        pose = Math.floor(t*16)%16;
        const distance = (root.clientWidth < 761 ? .54 : .36) * root.clientWidth;
        x = t < entrance ? (1-t/entrance)*distance : (1-elapsed/1.1)*distance;
      } else if (index === 0 && t < 2.85) pose = 22+Math.floor((t-2)*15);
      else pose = t%3.7 < .11 ? 39 : [36,35,37,38][Number(speech[index][Math.floor(t*20)] || 0)];
    }
    host.style.transform = 'translateX(calc(-50% + '+x+'px)) scaleX('+(moving && elapsed < 1.1 ? -1 : 1)+')';
    cast.style.transform = 'translate('+(-(pose%8)*12.5)+'%,'+(-Math.floor(pose/8)*20)+'%)';
    const line = lines[index].filter(c => c[0] <= t).at(-1)?.[1] ?? lines[index][0][1];
    if(caption.textContent !== line) caption.textContent = line;
    progress.forEach((el,i) => el.style.setProperty('--done',(i < index ? 100 : i > index ? 0 : 100*t/lengths[i])+'%'));
  }
  function frame(now){
    const dt = Math.max(0,Math.min(.2,(now-previous)/1000));
    previous = now;
    if (!paused && !away && !ended && !pending){
      const clip = audio[index];
      if (muted) t += dt;
      else t = clip.ended ? lengths[index] : clip.currentTime;
      if (t >= lengths[index]){
        if (index < slides.length-1) jump(index+1);
        else { stop(); ended = true; t = lengths[index]; controls(); }
      }
      paint();
    }
    requestAnimationFrame(frame);
  }
  toggle.onclick = () => {
    if (ended) return jump(0);
    paused = !paused;
    if (paused) stop(); else play();
    controls();
  };
  sound.onclick = () => {
    muted = !muted;
    if(muted) stop();
    else if(ended) return jump(0);
    else { paused = false; play(); }
    controls();
  };
  function visibility(){
    const outside = root.getBoundingClientRect().bottom < root.offsetHeight*.5;
    document.body.classList.toggle('browsing',outside);
    const hidden = document.hidden || outside;
    if (hidden === away) return;
    away = hidden;
    if (away) stop(); else play();
  }
  document.addEventListener('visibilitychange',visibility);
  addEventListener('scroll',visibility,{passive:true});
  addEventListener('pagehide',stop);
  addEventListener('pageshow',e => { if(e.persisted) play(); });
  audio.forEach(clip => clip.addEventListener('error',() => {
    if(clip === audio[index]) { stop(); muted = true; controls(); }
  }));
  motion.addEventListener('change',() => { paused=true; stop(); controls(); paint(); });
  visibility();
  if(paused) muted = true;
  paint();
  play();
  requestAnimationFrame(frame);
})();
