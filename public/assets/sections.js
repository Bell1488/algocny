'use strict';

(() => {
  const requestForm = document.querySelector('[data-request]');

  function chooseService(key) {
    if (!requestForm) return;
    const select = requestForm.elements.service;
    if (select.value === key) return;
    select.value = key;
    select.dispatchEvent(new Event('change', {bubbles: true}));
  }

  for (const group of document.querySelectorAll('[data-tabs]')) {
    const tablist = group.querySelector('[role=tablist]');
    const tabs = [...tablist.querySelectorAll('[role=tab]')];
    const panels = tabs.map(tab => document.getElementById(tab.getAttribute('aria-controls')));

    function activate(index, animate) {
      for (const [position, tab] of tabs.entries()) {
        const active = index === position;
        tab.tabIndex = active ? 0 : -1;
        tab.setAttribute('aria-selected', String(active));
        panels[position].hidden = !active;
        panels[position].toggleAttribute('data-entering', active && animate);
      }
    }

    for (const [index, tab] of tabs.entries()) {
      tab.addEventListener('click', () => activate(index, true));
      tab.addEventListener('keydown', event => {
        const next = {
          ArrowLeft: (index + tabs.length - 1) % tabs.length,
          ArrowRight: (index + 1) % tabs.length,
          Home: 0,
          End: tabs.length - 1
        }[event.key];
        if (next === undefined) return;
        event.preventDefault();
        activate(next, true);
        tabs[next].focus();
      });
    }
    for (const link of group.querySelectorAll('[data-preset-service]')) {
      link.addEventListener('click', () => chooseService(link.dataset.presetService));
    }
    activate(0, false);
    group.classList.add('has-tab-behavior');
    tablist.hidden = false;
  }

  const rubles = new Intl.NumberFormat('ru-RU', {
    style: 'currency', currency: 'RUB', maximumFractionDigits: 2,
  });
  const cubicMeters = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 6});

  for (const form of document.querySelectorAll('[data-calculator]')) {
    const volumeTool = form.dataset.calculator === 'volume';
    const result = form.querySelector('.tool-result');
    const output = result.querySelector('output');
    const useVolume = form.querySelector('[data-use-volume]');
    let formattedVolume = '';

    form.addEventListener('input', () => {
      output.value = '—';
      result.removeAttribute('data-entering');
      if (useVolume) useVolume.hidden = true;
    });
    form.addEventListener('submit', event => {
      event.preventDefault();
      const num = name => form.elements.namedItem(name).valueAsNumber;
      if (volumeTool) {
        const volume = num('length') * num('width') * num('height') * num('quantity') / 1000000;
        formattedVolume = cubicMeters.format(volume);
        output.value = formattedVolume + ' м³';
        useVolume.hidden = false;
      } else {
        output.value = rubles.format(num('yuan') * num('rate'));
      }
      result.setAttribute('data-entering', '');
    });
    if (useVolume && requestForm) {
      useVolume.addEventListener('click', () => {
        chooseService('cargo');
        const volume = requestForm.elements.volume;
        volume.value = formattedVolume;
        volume.dispatchEvent(new Event('input', {bubbles: true}));
      });
    }
    form.hidden = false;
  }

  const photo = document.querySelector('.hero-visual');
  if (photo && matchMedia('(pointer: fine) and (prefers-reduced-motion: no-preference)').matches) {
    photo.classList.add('photo-follow');
    photo.addEventListener('pointermove', event => {
      const box = photo.getBoundingClientRect();
      const x = (event.clientX - box.left) / box.width - .5;
      const y = (event.clientY - box.top) / box.height - .5;
      photo.style.setProperty('--photo-x', (x * -12).toFixed(2) + 'px');
      photo.style.setProperty('--photo-y', (y * -10).toFixed(2) + 'px');
    }, {passive: true});
    photo.addEventListener('pointerleave', () => {
      photo.style.removeProperty('--photo-x');
      photo.style.removeProperty('--photo-y');
    });
  }
})();
