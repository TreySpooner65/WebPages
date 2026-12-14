'use strict';

const search = document.querySelector('.search');
const input = document.querySelector('#firmware-search');
const clear = document.querySelector('#clear-search');
const count = document.querySelector('#result-count');
const empty = document.querySelector('#empty');
const modelLinks = [...document.querySelectorAll('.models a')];

function normalize(text) {
  return text.toLowerCase().replace(/[^a-z0-9]/g, '');
}

const models = [...document.querySelectorAll('.model')].map(section => {
  const heading = section.querySelector('h2').textContent;
  return {
    section,
    cards: [...section.querySelectorAll('.card')].map(card => ({
      card,
      searchable: normalize(`${heading} ${card.textContent} ${card.dataset.keywords ?? ''}`),
    })),
  };
});

function filter() {
  const terms = input.value.trim().split(/\s+/).map(normalize).filter(Boolean);
  let visibleCards = 0;
  let visibleModels = 0;

  for (const { section, cards } of models) {
    for (const { card, searchable } of cards) {
      card.hidden = !terms.every(term => searchable.includes(term));
      visibleCards += Number(!card.hidden);
    }
    section.hidden = cards.every(({ card }) => card.hidden);
    visibleModels += Number(!section.hidden);
  }

  const listings = visibleCards === 1 ? 'listing' : 'listings';
  const radios = visibleModels === 1 ? 'model' : 'models';
  count.textContent = `${visibleCards} ${listings} across ${visibleModels} radio ${radios}`;
  empty.hidden = visibleCards !== 0;
  clear.hidden = input.value === '';
}

function resetSearch() {
  input.value = '';
  filter();
}

input.addEventListener('input', filter);
clear.addEventListener('click', () => {
  resetSearch();
  input.focus();
});

for (const link of modelLinks) {
  link.addEventListener('click', resetSearch);
}

search.hidden = false;
filter();
