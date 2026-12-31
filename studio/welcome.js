(() => {
  const byId = id => document.getElementById(id);
  const player = byId('greeting');
  const button = byId('listen');
  const subtitle = byId('spoken');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const captions = [
    [0, 'Hey, welcome! I’m Kumar Satyam Tanti.'],
    [2.8, 'My journey started with aeronautical engineering,'],
    [6.5, 'took me through artificial intelligence,'],
    [8.7, 'and eventually brought me into the world of product management.'],
    [12.6, 'I’ve always been curious about why people face certain problems'],
    [16.5, 'and how technology can make their lives a little easier.'],
    [20, 'Here, you’ll discover what I’ve built, how I think,'],
    [24.3, 'and the problems I love solving.']
  ];
  // One mouth pose for each 50 ms of recorded audio.
  const envelope = '000000133331000233332133310000000000233332133102333210000012333233333311233323213200000000133233322233333312333322000000000000133113331112333313313213333212321332100000000033332333113333213331133322312322323333331001323202322210021100000000000000000000000000002333331000000133332133333131111333333331000000000001333101002333322333311000001233323332001333320000133333321003332333222333100000013333333101321123221000000000000000000011123331000000000000033233333133333332000000000013323111333123310233311133320000000000002331113311022210000000023331100232100000000000';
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

  reduce.addEventListener('change',refresh);
  const dust = document.querySelector('.scene .dust');
  for(let i=0;i<40;i++) {
    const spark = document.createElement('i');
    spark.style.cssText = 'left:'+(38+i*37%60)+'%;top:'+(12+i*47%85)+'%;animation-delay:'+i*.04+'s';
    dust.append(spark);
  }
  const recordings = Array.from(document.querySelectorAll('audio'));
  for (const track of recordings) {
    track.addEventListener('play', () => {
      recordings.forEach(other => { if (other !== track) other.pause(); });
    });
  }
  document.querySelector('.choices a').addEventListener('click', () => player.pause());
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) recordings.forEach(track => track.pause());
  });
  button.disabled = false;
  refresh();
})();
