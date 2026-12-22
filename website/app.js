const $ = selector => document.querySelector(selector);
const dialog = $('dialog');
const views = [
  ['tre_quarti', 'Three-quarter', 'Tre quarti'],
  ['frontale', 'Front', 'Frontale'],
  ['laterale', 'Side', 'Laterale'],
  ['posteriore', 'Rear', 'Posteriore']
];
let slide = 0;
// Pages versions the entry script. Carry its revision into lazy asset requests.
const revision = new URL(import.meta.url).search;
const src = index => 'renders/noglass_' + views[index][0] + '.webp' + revision;
function show(index) {
  slide = (index + views.length) % views.length;
  $('dialog img').src = src(slide);
  $('dialog span').textContent = views[slide][document.documentElement.lang === 'it' ? 2 : 1];
  if (!dialog.open) dialog.showModal();
}
views.forEach(([,en,it],index) => {
  const card = document.createElement('button');
  card.innerHTML = `<img alt="" src="${src(index)}"><b>0${index+1}</b><span data-it="${it}">${en}</span>`;
  card.onclick = () => show(index);
  $('.strip').append(card);
});
$('#next').onclick = () => show(slide+1);
$('#prev').onclick = () => show(slide-1);
$('#close').onclick = () => dialog.close();
dialog.onkeydown = e => {
  if (e.key === 'ArrowRight') show(slide+1);
  if (e.key === 'ArrowLeft') show(slide-1);
};
function language(lang) {
  document.documentElement.lang = lang;
  document.querySelectorAll('[data-it]').forEach(node => {
    node.dataset.en ??= node.textContent;
    node.textContent = node.dataset[lang];
  });
  for (const id of ['it','en']) $('#'+id).setAttribute('aria-pressed',id === lang);
}
for (const id of ['it','en']) $('#'+id).onclick = () => {
  language(id);
  const url = new URL(location.href);
  url.searchParams.set('lang',id);
  history.replaceState(null,'',url);
};
language((new URLSearchParams(location.search).get('lang') || navigator.language).startsWith('it') ? 'it' : 'en');

let timer, sequence = '';
function access() {
  $('pre').hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => $('pre').hidden = true, 5000);
}
$('#year').onclick = access;
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey || dialog.open) return;
  sequence = (sequence + e.key).slice(-4);
  if (sequence === '1964') access();
  if (e.key === 'Escape') $('pre').hidden = true;
});

function fallback() {
  $('#stage')?.remove();
  $('#bar').hidden = true;
  $('#hint').dataset.it = '3D non disponibile. Sfoglia i render dello stesso modello.';
  $('#hint').dataset.en = '3D unavailable. Browse the renders of this model.';
  language(document.documentElement.lang);
  const gallery = $('#gallery');
  gallery.replaceChildren($('.strip'));
  gallery.className = '';
  $('#model').append(gallery);
  if (location.hash === '#model' || location.hash === '#gallery') $('#model').scrollIntoView();
}
new IntersectionObserver(([entry], observer) => {
  if (!entry.isIntersecting) return;
  observer.disconnect();
  if (!document.createElement('canvas').getContext('webgl2')) return fallback();
  import('./viewer.js' + revision).then(module => module.start(fallback)).catch(fallback);
}, {rootMargin:'500px'}).observe($('#stage'));
const menu = $('.menu');
menu.onclick = () => menu.setAttribute('aria-expanded',menu.getAttribute('aria-expanded') !== 'true');
$('nav').onclick = () => menu.setAttribute('aria-expanded','false');
