/* Home-page interactions; theme preferences remain in the shared theme.js. */
(() => {
  'use strict';
  const toast = document.querySelector('.toast');
  let toastTimer;
  document.querySelectorAll('.subject-card.pending').forEach((card) => {
    card.addEventListener('click', (event) => {
      event.preventDefault();
      toast.textContent = `${card.dataset.subject} notes are coming soon.`;
      toast.classList.add('visible');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => toast.classList.remove('visible'), 2600);
    });
  });

  const coffee = document.querySelector('.coffee-break');
  const steamToggle = document.querySelector('.steam-toggle');
  steamToggle.addEventListener('click', () => {
    const paused = coffee.classList.toggle('is-paused');
    steamToggle.setAttribute('aria-label', paused ? 'Resume steam animation' : 'Pause steam animation');
    steamToggle.title = paused ? 'Resume steam' : 'Pause steam';
    steamToggle.querySelector('[data-pause-icon]').toggleAttribute('hidden', paused);
    steamToggle.querySelector('[data-play-icon]').toggleAttribute('hidden', !paused);
  });
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const syncMotionControl = () => { steamToggle.hidden = reducedMotion.matches; };
  syncMotionControl();
  reducedMotion.addEventListener('change', syncMotionControl);

  const search = document.querySelector('#library-search');
  const cards = [...document.querySelectorAll('.subject-card')];
  const sections = [...document.querySelectorAll('.notes-directory > .section')];
  const counter = document.querySelector('.search-count');
  const empty = document.querySelector('.empty-state');

  function filterLibrary() {
    const query = search.value.trim().toLocaleLowerCase();
    let shownCards = 0;
    let shownNotes = 0;
    sections.forEach((section) => {
      const subjectMatches = section.querySelector('h3').textContent.toLocaleLowerCase().includes(query);
      const rows = [...section.querySelectorAll('.topic-list > li')];
      const hasMatchingRows = rows.some((row) => row.textContent.toLocaleLowerCase().includes(query));
      let shownRows = 0;
      rows.forEach((row) => {
        const matches = row.textContent.toLocaleLowerCase().includes(query) || (subjectMatches && !hasMatchingRows);
        row.hidden = !matches;
        if (matches) {
          shownRows++;
          if (row.querySelector('[data-note]')) shownNotes++;
        }
      });
      section.hidden = shownRows === 0;
    });
    cards.forEach((card) => {
      const section = document.getElementById(card.dataset.notes || '');
      const terms = `${card.dataset.subject || card.textContent} ${section ? section.textContent : ''}`;
      card.hidden = !terms.toLocaleLowerCase().includes(query);
      if (!card.hidden) shownCards++;
    });
    empty.hidden = shownCards > 0 || shownNotes > 0;
    counter.textContent = query
      ? `${shownCards} ${shownCards === 1 ? 'subject' : 'subjects'} · ${shownNotes} ${shownNotes === 1 ? 'note' : 'notes'} found`
      : '12 subjects · 8 with notes';
  }
  search.addEventListener('input', filterLibrary);
  document.querySelector('[data-clear-search]').addEventListener('click', () => {
    search.value = '';
    filterLibrary();
    search.focus();
  });
  // Browsers can restore the input when returning from a note page.
  window.addEventListener('pageshow', filterLibrary);
})();
