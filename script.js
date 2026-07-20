'use strict';

const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.site-nav');
const header = document.querySelector('[data-header]');
const navLinks = [...document.querySelectorAll('.site-nav a[href^="#"]')];

function closeMenu({ restoreFocus = false } = {}) {
  if (!menuButton || !navigation) return;
  menuButton.setAttribute('aria-expanded', 'false');
  menuButton.setAttribute('aria-label', '메뉴 열기');
  navigation.classList.remove('is-open');
  document.body.classList.remove('menu-open');
  if (restoreFocus) menuButton.focus();
}

menuButton?.addEventListener('click', () => {
  const willOpen = menuButton.getAttribute('aria-expanded') !== 'true';
  menuButton.setAttribute('aria-expanded', String(willOpen));
  menuButton.setAttribute('aria-label', willOpen ? '메뉴 닫기' : '메뉴 열기');
  navigation.classList.toggle('is-open', willOpen);
  document.body.classList.toggle('menu-open', willOpen);
});

navLinks.forEach((link) => link.addEventListener('click', () => closeMenu()));

document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && navigation?.classList.contains('is-open')) {
    closeMenu({ restoreFocus: true });
  }
});

document.addEventListener('pointerdown', (event) => {
  if (!navigation?.classList.contains('is-open')) return;
  if (!header.contains(event.target)) closeMenu();
});

window.addEventListener('resize', () => {
  if (window.innerWidth > 920) closeMenu();
});

const sections = navLinks
  .map((link) => document.querySelector(link.getAttribute('href')))
  .filter(Boolean);

if ('IntersectionObserver' in window) {
  const sectionObserver = new IntersectionObserver((entries) => {
    const visible = entries
      .filter((entry) => entry.isIntersecting)
      .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
    if (!visible) return;
    navLinks.forEach((link) => {
      if (link.getAttribute('href') === `#${visible.target.id}`) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
  }, { rootMargin: '-25% 0px -60%', threshold: [0.05, 0.3, 0.6] });
  sections.forEach((section) => sectionObserver.observe(section));
}

const styleData = {
  warm: { title: '웜 미니멀', description: '아이보리 벽면과 월넛 가구, 부드러운 패브릭을 조합해 오래 머물고 싶은 차분한 분위기를 표현합니다.' },
  natural: { title: '모던 내추럴', description: '은은한 베이지와 올리브, 밝은 목재의 조합으로 실용적이면서 자연스러운 생활 공간을 표현합니다.' },
  classic: { title: '소프트 클래식', description: '크림 톤 바탕에 차분한 브라운과 테라코타 포인트를 더해 정돈된 우아함을 표현합니다.' }
};
const tabs = [...document.querySelectorAll('[role="tab"]')];
const stylePreview = document.querySelector('#style-preview');

function selectStyle(tab, focus = false) {
  const style = tab.dataset.style;
  tabs.forEach((item) => {
    const selected = item === tab;
    item.setAttribute('aria-selected', String(selected));
    item.tabIndex = selected ? 0 : -1;
  });
  if (stylePreview && styleData[style]) {
    stylePreview.className = `style-preview theme-${style}`;
    stylePreview.setAttribute('aria-labelledby', tab.id);
    stylePreview.querySelector('h3').textContent = styleData[style].title;
    stylePreview.querySelector('.preview-copy p').textContent = styleData[style].description;
  }
  if (focus) tab.focus();
}

tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => selectStyle(tab));
  tab.addEventListener('keydown', (event) => {
    let targetIndex = index;
    if (event.key === 'ArrowRight' || event.key === 'ArrowDown') targetIndex = (index + 1) % tabs.length;
    else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') targetIndex = (index - 1 + tabs.length) % tabs.length;
    else if (event.key === 'Home') targetIndex = 0;
    else if (event.key === 'End') targetIndex = tabs.length - 1;
    else return;
    event.preventDefault();
    selectStyle(tabs[targetIndex], true);
  });
});

document.querySelectorAll('.faq-item button').forEach((button) => {
  button.addEventListener('click', () => {
    const expanded = button.getAttribute('aria-expanded') === 'true';
    const answer = document.getElementById(button.getAttribute('aria-controls'));
    button.setAttribute('aria-expanded', String(!expanded));
    answer.hidden = expanded;
  });
});
