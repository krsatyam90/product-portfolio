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
  const rotate = (id, angle, x, y) => byId(id).setAttribute('transform', 'rotate('+angle+' '+x+' '+y+')');
  const move = (id, x, y) => byId(id).setAttribute('transform', 'translate('+x+' '+y+')');
  const stretch = (id, scale, y) => byId(id).setAttribute('transform','translate(0 '+y+') scale(1 '+scale+') translate(0 '+(-y)+')');
  let start = performance.now();
  let frame, entered = reduce.matches;
  function animate(now) {
    const still = reduce.matches;
    const elapsed = (now-start)/1000;
    if (elapsed >= 3.6 || still) entered = true;
    const walk = entered ? 0 : Math.max(0, Math.min(1,(2.5-elapsed)*2));
    const phase = Math.min(2.5,elapsed)*Math.PI*2;
    const swing = Math.sin(phase)*walk;
    const playing = !player.paused && !player.ended;
    const t = player.currentTime;
    const talk = playing && !still;
    const wave = entered ? 0 : Math.max(0, Math.min(1,(elapsed-2)*4,(3.6-elapsed)*3));
    move('walker', entered ? 0 : Math.max(0,2.5-elapsed)*138, -5*Math.abs(swing));
    rotate('legA',17*swing,124,280);
    rotate('legB',-17*swing,176,280);
    rotate('shinA',-23*Math.max(0,Math.cos(phase))*walk,123,381);
    rotate('shinB',-23*Math.max(0,-Math.cos(phase))*walk,177,381);
    rotate('armA',-13*swing,98,158);
    rotate('armB',13*swing-32*wave,200,158);
    rotate('foreB',wave*(-110+13*Math.sin(15*elapsed)),223,232);
    rotate('face',talk ? 2*Math.sin(t*2.7) : 3*wave,150,134);
    stretch('eyes',talk && t%3.3 < .12 ? .12 : 1,80);
    stretch('smile',talk ? .48 + Number(envelope[Math.floor(t*20)]||0)*.24 : 1,112);
    if (!entered || talk) frame = requestAnimationFrame(animate);
  }
  function refresh() {
    cancelAnimationFrame(frame);
    animate(performance.now());
  }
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
