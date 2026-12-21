// The document, including all examples and links, remains readable without scripting.
const device = document.getElementById('device');
const pages = document.querySelectorAll('.page');
function filterPages() {
  let count = 0;
  for (const page of pages) {
    page.hidden = !!device.value && page.dataset.device !== device.value;
    if (!page.hidden) count++;
  }
  document.getElementById('page-count').textContent = count + ' of ' + pages.length + ' examples';
}
if (device) {
  device.closest('.controls').hidden = false;
  device.addEventListener('change', filterPages);
  filterPages();
  // A link from a style, the index or browser history can point outside the current filter.
  function revealPage() {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.matches('.page[hidden]')) {
      device.value = '';
      filterPages();
      target.focus();
      target.scrollIntoView();
    }
  }
  window.addEventListener('hashchange', revealPage);
  // Selecting the current fragment again does not fire a hashchange.
  document.addEventListener('click', event => {
    if (event.target.closest('a')?.hash === location.hash) revealPage();
  });
  revealPage();
}

const search = document.getElementById('search');
if (search) {
  const rows = [...document.querySelectorAll('#coverage tbody tr')];
  function filterStyles() {
    const query = search.value.trim().toLowerCase();
    let count = 0;
    for (const row of rows) {
      row.hidden = !row.textContent.toLowerCase().includes(query);
      if (!row.hidden) count++;
    }
    document.getElementById('matches').textContent = count
      ? count + ' of ' + rows.length + ' styles' : 'No styles found. Try a different search.';
  }
  search.closest('.controls').hidden = false;
  search.addEventListener('input', filterStyles);
  filterStyles();
}

const dialog = document.querySelector('dialog');
const viewer = dialog.querySelector('.viewer');
const enlarged = viewer.querySelector('img');
const zoom = document.getElementById('zoom');
function resizeImage() {
  if (zoom.value === '0') enlarged.removeAttribute('width');
  else enlarged.width = enlarged.naturalWidth * Number(zoom.value);
}
if (dialog.showModal) {
  for (const button of document.querySelectorAll('.inspect')) {
    button.hidden = false;
    button.addEventListener('click', () => {
      const image = button.closest('figure').querySelector('img');
      document.getElementById('caption').textContent = image.alt;
      enlarged.alt = image.alt;
      enlarged.src = image.src;
      dialog.showModal();
      zoom.value = image.naturalWidth < viewer.clientWidth / 2 ? '2' : '0';
      resizeImage();
      viewer.scrollTo(0, 0);
    });
  }
  enlarged.addEventListener('load', resizeImage);
  zoom.addEventListener('change', resizeImage);
  document.getElementById('close').addEventListener('click', () => dialog.close());
}

const sections = [...document.querySelectorAll('nav a')].map(link => ({
  link, section: document.getElementById(link.hash.slice(1))
}));
function updateSection() {
  const atEnd = scrollY + innerHeight >= document.documentElement.scrollHeight - 1;
  let active = sections[0].link;
  for (const {link, section} of sections) {
    if (atEnd || section.getBoundingClientRect().top <= 80) active = link;
  }
  for (const {link} of sections) {
    if (link === active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}
window.addEventListener('scroll', updateSection);
window.addEventListener('resize', updateSection);
updateSection();
