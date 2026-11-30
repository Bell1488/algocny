'use strict';

const contacts = window.palladaContacts;
const menu = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.main-nav');

function reachGoal(name, parameters = {}) {
  if (typeof window.ym !== 'function') return;
  window.ym(114783833, 'reachGoal', name, parameters);
}

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
  navigation.classList.toggle('open', open);
}

menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    menu.focus();
  }
});
document.addEventListener('click', event => {
  if (!event.target.closest('.header-inner') && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
  }
});
navigation.addEventListener('click', event => {
  if (event.target.closest('a')) setMenu(false);
});
window.matchMedia('(max-width: 880px)').addEventListener('change', () => setMenu(false));

for (const link of document.querySelectorAll('[data-telegram]')) {
  link.href = contacts.telegram;
  link.addEventListener('click', () => {
    reachGoal('telegram_click', {
      page: window.location.pathname,
      placement: link.textContent.trim()
    });
  });
}
if (contacts.max) {
  for (const link of document.querySelectorAll('[data-max]')) {
    link.href = contacts.max;
    link.hidden = false;
  }
}

const form = document.querySelector('[data-request]');
if (form) {
  const service = form.elements.service;
  const status = form.querySelector('[data-status]');
  const submit = form.querySelector('[data-lead-submit]');
  const fallback = document.querySelector('[data-request-fallback]');
  const submitLabel = submit.innerHTML;
  const currencyFormat = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 2});
  let formStartTracked = false;

  function clearFeedback() {
    status.hidden = true;
    status.removeAttribute('data-error');
  }

  function showFeedback(message, error = false) {
    status.textContent = message;
    status.toggleAttribute('data-error', error);
    status.hidden = false;
  }

  function selectFields() {
    for (const section of form.querySelectorAll('[data-fields]')) {
      const active = section.dataset.fields === service.value;
      section.hidden = !active;
      for (const input of section.querySelectorAll('input, select')) input.disabled = !active;
    }
    clearFeedback();
  }

  service.addEventListener('change', selectFields);
  form.addEventListener('input', () => {
    clearFeedback();
    if (formStartTracked) return;
    formStartTracked = true;
    reachGoal('form_start', {
      page: window.location.pathname,
      service: service.value
    });
  });
  selectFields();
  form.hidden = false;
  fetch('/api/leads', {cache: 'no-store'})
    .then(response => response.json())
    .then(status => {
      submit.disabled = status.available !== true;
      fallback.hidden = !submit.disabled;
    })
    .catch(() => { fallback.hidden = false; });

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (submit.disabled || !form.elements.consent.checked) return;
    const data = new FormData(form);
    const payment = service.value !== 'cargo';
    const amountInput = form.querySelector('input[name="amount"]:not(:disabled)');
    const rawAmount = (data.get('amount') || '').replace(/\s/g, '').replace(',', '.');
    if (payment && (!/^\d{1,12}(?:\.\d{1,2})?$/.test(rawAmount) || Number(rawAmount) <= 0)) {
      showFeedback('Укажите сумму больше нуля в юанях, например 5000 или 5000,50.', true);
      amountInput.focus();
      return;
    }
    if (payment && Number(rawAmount) < 350) {
      showFeedback('Минимальная сумма заявки — 350 CNY.', true);
      amountInput.focus();
      return;
    }
    const comment = data.get('comment').trim();
    const destinations = [
      ['cityFrom', 'Город отправления'], ['cityTo', 'Город назначения'],
      ['goods', 'Груз'], ['size', 'Вес брутто'], ['volume', 'Объём, м³']
    ];
    const cargoDetails = destinations
      .filter(([key]) => String(data.get(key) || '').trim())
      .map(([key, label]) => label + ': ' + data.get(key).trim());
    if (!payment && !cargoDetails.length && !comment) {
      showFeedback('Укажите хотя бы один параметр груза или напишите, что нужно доставить.', true);
      form.elements.goods.focus();
      return;
    }

    const title = service.selectedOptions[0].textContent;
    const details = payment
      ? [(data.get('method') || data.get('wallet')), 'Сумма: ' + currencyFormat.format(Number(rawAmount)) + ' CNY']
      : cargoDetails;
    const message = ['Здравствуйте! Интересует услуга «' + title + '».', ...details, comment && 'Комментарий: ' + comment]
      .filter(Boolean)
      .join('\n');

    submit.disabled = true;
    submit.textContent = 'Отправляем…';
    try {
      const response = await fetch('/api/leads', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          message,
          contact: data.get('contact'),
          consent: form.elements.consent.checked,
          service: service.value,
          amount: payment ? Number(rawAmount) : null
        })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'Не удалось отправить заявку.');
      reachGoal('lead_success', {
        page: window.location.pathname,
        service: service.value
      });
      form.reset();
      selectFields();
      showFeedback('Заявка отправлена. Менеджер свяжется с вами по указанному контакту.');
    } catch (error) {
      showFeedback(error.message || 'Не удалось отправить заявку. Попробуйте позже.', true);
    } finally {
      submit.disabled = false;
      submit.innerHTML = submitLabel;
    }
  });
}

if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    }
  }, {threshold: .12});

  for (const group of document.querySelectorAll('.service-grid, .process-grid, .option-grid, [data-reveal-group]')) {
    [...group.children].forEach((item, index) => {
      if (item.getBoundingClientRect().top <= innerHeight - 20) return;
      item.style.setProperty('--reveal-delay', (index % 3) * 65 + 'ms');
      item.classList.add('reveal');
      observer.observe(item);
    });
  }
}
