'use strict';
const root = document.documentElement;
const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
if ('IntersectionObserver' in window && !calm.matches) {
root.classList.add('js');
const seen = new IntersectionObserver(entries => {
for (const entry of entries) {
if (!entry.isIntersecting) continue;
entry.target.classList.add('in');
seen.unobserve(entry.target);
}
}, { rootMargin: '0px 0px -8% 0px' });
const sideways = el => /auto|scroll/.test(getComputedStyle(el.parentElement).overflowX);
const items = [...document.querySelectorAll('.reveal')].filter(item => !sideways(item) || !item.classList.add('in'));
items.forEach((item, i) => {
item.style.transitionDelay = (i % 5) * 60 + 'ms';
seen.observe(item);
});
setTimeout(() => items.forEach(item => item.getBoundingClientRect().top < window.innerHeight && item.classList.add('in')), 2500);
}
const hero = document.querySelector('.hero');
const clip = document.getElementById('hero-video');
const toggle = document.querySelector('.video-toggle');
if (hero && clip && toggle) {
let wanted = !root.classList.contains('still');
let onScreen = true;
const label = () => { toggle.textContent = clip.paused ? 'Play clip' : 'Pause clip'; };
const settle = () => {
const run = wanted && onScreen && !document.hidden;
if (run && clip.held) { clip.held.forEach(source => clip.appendChild(source)); clip.held = null; clip.load(); }
if (run && clip.paused) { const p = clip.play(); if (p && p.catch) p.catch(() => {}); }
if (!run && !clip.paused) clip.pause();
hero.classList.toggle('paused', !run);
};
toggle.hidden = false;
toggle.addEventListener('click', () => { wanted = clip.paused; settle(); });
clip.addEventListener('play', label);
clip.addEventListener('pause', label);
if ('IntersectionObserver' in window) new IntersectionObserver(entries => { onScreen = entries[0].isIntersecting; settle(); }).observe(hero);
document.addEventListener('visibilitychange', settle);
label();
settle();
}
const shots = document.getElementById('shots');
const shotsNav = document.querySelector('.shots-nav');
if (shots && shotsNav) {
const buttons = shotsNav.querySelectorAll('.shots-btn');
const update = () => {
const max = shots.scrollWidth - shots.clientWidth - 2;
buttons[0].disabled = shots.scrollLeft <= 2;
buttons[1].disabled = shots.scrollLeft >= max;
};
buttons.forEach(button => button.addEventListener('click', () => {
shots.scrollBy({ left: Number(button.dataset.dir) * Math.max(320, shots.clientWidth * .7), behavior: calm.matches ? 'auto' : 'smooth' });
}));
shots.addEventListener('scroll', update, { passive: true });
window.addEventListener('resize', update);
shotsNav.hidden = false;
update();
}
const scrollers = document.querySelectorAll('[data-scroll]');
const labelScrollers = () => scrollers.forEach(el => {
const cut = el.scrollWidth > el.clientWidth + 2 && /auto|scroll/.test(getComputedStyle(el).overflowX);
if (cut) {
el.tabIndex = 0;
el.setAttribute('aria-label', el.dataset.scroll);
if (!/^(UL|OL)$/.test(el.tagName)) el.setAttribute('role', 'region');
} else {
el.removeAttribute('tabindex');
el.removeAttribute('aria-label');
if (!/^(UL|OL)$/.test(el.tagName)) el.removeAttribute('role');
}
});
if (scrollers.length) {
labelScrollers();
window.addEventListener('resize', labelScrollers);
window.addEventListener('load', labelScrollers);
}
const questions = document.querySelectorAll('.faq-list details');
questions.forEach(item => item.addEventListener('toggle', () => {
if (item.open) questions.forEach(other => { if (other !== item) other.open = false; });
}));
const contents = document.querySelector('details.contents');
if (contents && window.matchMedia('(max-width: 860px)').matches) {
contents.open = false;
contents.addEventListener('click', event => { if (event.target.closest('a')) contents.open = false; });
}
