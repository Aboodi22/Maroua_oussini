const bar = document.getElementById('progress');
const track = document.getElementById('track');
const hscroll = document.querySelector('.hscroll');

// Hauteur de la section galerie = distance horizontale à parcourir + 1 écran
function sizeGallery() {
  if (!hscroll || !track) return;
  const dist = Math.max(0, track.scrollWidth - innerWidth);
  hscroll.style.height = (dist + innerHeight * 1.2) + 'px';
}

function onScroll() {
  const max = document.documentElement.scrollHeight - innerHeight;
  bar.style.width = (max > 0 ? (scrollY / max) * 100 : 0) + '%';

  if (hscroll && track) {
    const r = hscroll.getBoundingClientRect();
    const total = hscroll.offsetHeight - innerHeight;
    const p = Math.min(1, Math.max(0, -r.top / total));
    const dist = Math.max(0, track.scrollWidth - innerWidth);
    track.style.transform = `translateX(${-p * dist}px)`;
  }

  document.querySelectorAll('.reveal-words').forEach(el => {
    const r = el.getBoundingClientRect();
    const p = Math.min(1, Math.max(0, (innerHeight * 0.9 - r.top) / (innerHeight * 0.55)));
    const words = el.querySelectorAll('.w');
    const n = Math.round(p * words.length);
    words.forEach((w, i) => w.classList.toggle('on', i < n));
  });
}

// Texte "À propos" mot par mot
document.querySelectorAll('.reveal-words').forEach(el => {
  el.innerHTML = el.textContent.trim().split(/\s+/).map(w => `<span class="w">${w}</span>`).join(' ');
});

// Apparition douce
const io = new IntersectionObserver(entries => {
  entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); } });
}, { threshold: 0.15 });
document.querySelectorAll('.reveal').forEach(el => io.observe(el));

// Lightbox
const lb = document.getElementById('lightbox');
const lbImg = document.getElementById('lbImg');
const lbCap = document.getElementById('lbCap');
document.querySelectorAll('.card').forEach(card => {
  card.addEventListener('click', () => {
    lbImg.src = card.querySelector('img').src;
    lbImg.alt = card.dataset.title;
    lbCap.textContent = `${card.dataset.title} — ${card.dataset.tag}`;
    lb.hidden = false;
    document.body.style.overflow = 'hidden';
  });
});
function closeLb() { lb.hidden = true; document.body.style.overflow = ''; }
lb.addEventListener('click', closeLb);
addEventListener('keydown', e => { if (e.key === 'Escape') closeLb(); });

document.querySelectorAll('.card img').forEach(img => img.addEventListener('load', () => { sizeGallery(); onScroll(); }));
addEventListener('scroll', onScroll, { passive: true });
addEventListener('resize', () => { sizeGallery(); onScroll(); });
addEventListener('load', () => { sizeGallery(); onScroll(); });
sizeGallery();
onScroll();
