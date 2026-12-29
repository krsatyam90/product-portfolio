(() => {
  const byId = id => document.getElementById(id);
  const player = byId('greeting');
  const button = byId('listen');
  const subtitle = byId('spoken');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const captions = [
    [0, 'Welcome to my little corner of the world. I’m Satyam.'],
    [4, 'Here’s a puzzle for you.'],
    [5.3, 'How can more people start using a product, while every group does worse?'],
    [10.8, 'Open Mixcheck to find out.'],
    [12.6, 'Or pick a story below, and see how I think through a product decision.']
  ];
  // Speech energy sampled every 50 ms. No microphone or audio permissions needed.
  const envelope = '0000011430012221012222111011001211111100101210000000000000021101100000000000000000000002641200220000000000000000000000222101121122200010000000111000110010000021000000000000001210011001100012100002100133200000000000000000033002112000021001011110100000000001220011110012121111111000000121112211122210011000011100011100111110000000000000000000';
  const walker = byId('walker');
  const sheet = byId('poses');
  const stillPose = byId('portrait');
  let frame, start, entered = reduce.matches, ready = false;
  let last = -1;
  function pose(index) {
    if (index === last) return;
    sheet.style.transform = 'translate('+ (-(index%8)*12.5) +'%, '+ (-Math.floor(index/8)*20) +'%)';
    last = index;
  }
  function animate(now) {
    if (!ready) return;
    if (start === undefined) start = now;
    const elapsed = Math.max(0,(now-start)/1000);
    const still = reduce.matches;
    if (elapsed >= 3.2 || still) entered = true;
    const talk = !player.paused && !player.ended && !still;
    const t = player.currentTime;
    let index = 35;
    if (!entered) {
      const step = Math.floor(elapsed*16);
      if (step < 32) index = step % 16;
      else if (step < 38) index = step-16;
      else index = Math.min(34,22+Math.floor((elapsed-2.375)*15));
    } else if (talk) {
      const volume = Number(envelope[Math.floor(t*20)] || 0);
      index = t%3.3 < .115 ? 39 : volume === 0 ? 36 : volume === 1 ? 35 : volume === 2 ? 37 : 38;
    }
    pose(index);
    const offset = entered ? 0 : Math.max(0, 1-elapsed/2.34)*141;
    walker.style.transform = 'translateX('+offset+'%)';
    if (!entered || talk) frame = requestAnimationFrame(animate);
  }
  function refresh() {
    cancelAnimationFrame(frame);
    animate(performance.now());
  }
  function showGuide() {
    if (ready || !sheet.naturalWidth) return;
    ready = true;
    refresh();
    sheet.hidden = false;
    stillPose.hidden = true;
  }
  sheet.addEventListener('load',showGuide);
  if (sheet.complete) showGuide();
  const read = document.createElement('button');
  read.type = 'button';
  read.textContent = 'Read welcome';
  read.setAttribute('aria-controls', subtitle.id);
  read.setAttribute('aria-expanded', 'false');
  document.querySelector('.welcome .byline').append(read);
  let reading = false;
  function transcript(show) {
    reading = show;
    read.textContent = show ? 'Close transcript' : 'Read welcome';
    read.setAttribute('aria-expanded', String(show));
    subtitle.hidden = !show;
    subtitle.textContent = show ? captions.map(row => row[1]).join(' ') : '';
  }
  read.onclick = () => {
    player.pause();
    transcript(!reading);
  };
  function caption() {
    if (reading) return;
    const line = captions.filter(([time]) => time <= player.currentTime).pop()[1];
    if (subtitle.textContent !== line) subtitle.textContent = line;
  }
  function state() {
    const label = player.ended ? '▶ Replay welcome' : player.paused ? '▶ Resume welcome' : 'Ⅱ Pause welcome';
    button.textContent = label;
    if (reading && player.paused) return;
    subtitle.hidden = player.ended;
    caption();
    refresh();
  }
  function fallback() {
    transcript(true);
    button.hidden = true;
  }
  player.addEventListener('timeupdate', caption);
  for (const event of ['playing','pause','ended']) player.addEventListener(event,state);
  button.onclick = () => {
    if (!player.paused) player.pause();
    else {
      transcript(false);
      if (player.ended && !reduce.matches) {
        start = performance.now();
        entered = false;
      }
      player.play().catch(err => { if (err.name !== 'AbortError') fallback(); });
    }
  };
  document.addEventListener('visibilitychange', () => { if (document.hidden) player.pause(); });
  reduce.addEventListener('change',refresh);
  const dust = document.querySelector('.scene .dust');
  for(let i=0;i<40;i++) {
    const spark = document.createElement('i');
    spark.style.cssText = 'left:'+(38+i*37%60)+'%;top:'+(12+i*47%85)+'%;animation-delay:'+i*.04+'s';
    dust.append(spark);
  }
  button.disabled = false;
  refresh();
})();
