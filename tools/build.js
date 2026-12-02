// Builds what search engines and link previews read from index.html:
//   1. the head of index.html (title, description, social tags, structured data, language links);
//   2. uk/index.html: the same page with the Ukrainian texts written into the markup, at its own address.
// Run from the site's root after any change to index.html or i18n.js:  node tools/build.js
'use strict';
const fs = require('fs');
global.window = {};
require('../i18n.js');
const D = window.SITE_I18N;
const SITE = 'https://ultimatefixdp.github.io/';
const IMG = SITE + 'og-image.jpg?v=0912';
const META = {
  en: {
    url: SITE, locale: 'en_US', other: 'uk_UA',
    title: 'Deadly Premonition PC fix: crashes, resolution, FPS, controller | UltimateFIXDP',
    desc: "Free fix for Deadly Premonition: The Director's Cut on PC (Steam and GOG). Stops crashes, unlocks resolution and frame rate, adds controller options. Windows, Steam Deck, Linux.",
    social: 'Deadly Premonition, repaired for the PC',
    keywords: "Deadly Premonition PC fix, Deadly Premonition Director's Cut fix, Deadly Premonition crash fix, Deadly Premonition resolution fix, Deadly Premonition 60 fps, Deadly Premonition widescreen, Deadly Premonition controller fix, Deadly Premonition DualSense, Deadly Premonition Steam Deck, Deadly Premonition GOG fix, Deadly Premonition mod, Deadly Premonition multiplayer, DPfix alternative, UltimateFIXDP, Greenvale, Little Bit",
  },
  uk: {
    url: SITE + 'uk/', locale: 'uk_UA', other: 'en_US',
    title: 'Фікс Deadly Premonition для ПК: вильоти, роздільність, FPS, ґеймпад | UltimateFIXDP',
    desc: "Безкоштовний фікс для Deadly Premonition: The Director's Cut на ПК (Steam і GOG). Прибирає вильоти, знімає обмеження роздільності й частоти кадрів, додає налаштування ґеймпада. Windows, Steam Deck, Linux.",
    social: 'Deadly Premonition, полагоджена для ПК',
    keywords: "фікс Deadly Premonition, Deadly Premonition виліт, Deadly Premonition не запускається, Deadly Premonition роздільність, Deadly Premonition 60 fps, Deadly Premonition геймпад, Deadly Premonition DualSense, Deadly Premonition Steam Deck, Deadly Premonition GOG, Deadly Premonition українізатор, Deadly Premonition мультиплеєр, моди Deadly Premonition, UltimateFIXDP, Ґрінвейл, Little Bit",
  },
};
const esc = s => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
const plain = s => s.replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');

function head(lang, version) {
  const m = META[lang], t = D[lang];
  const faq = [1, 2, 3, 4, 5, 6, 7].filter(i => t['q' + i] && t['a' + i]).map(i => ({
    '@type': 'Question', name: plain(t['q' + i]), acceptedAnswer: { '@type': 'Answer', text: plain(t['a' + i]) } }));
  const app = {
    '@context': 'https://schema.org', '@type': 'SoftwareApplication', name: 'UltimateFIXDP',
    alternateName: lang === 'uk' ? 'Фікс Deadly Premonition для ПК' : 'Deadly Premonition PC fix',
    description: m.desc, applicationCategory: 'GameApplication', applicationSubCategory: 'Game mod',
    operatingSystem: 'Windows, SteamOS, Linux (Proton)', url: m.url, inLanguage: lang,
    downloadUrl: 'https://github.com/LittleBitUA/UltimateFIXDP/releases/latest', softwareVersion: version,
    license: 'https://opensource.org/licenses/MIT', isAccessibleForFree: true, image: IMG,
    offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' },
    author: { '@type': 'Person', name: 'Dmytro Bidlov' },
    publisher: { '@type': 'Organization', name: 'Little Bit', url: 'https://t.me/LittleBitUA' },
    about: { '@type': 'VideoGame', name: "Deadly Premonition: The Director's Cut", gamePlatform: 'PC' },
  };
  return `  <title>${esc(m.title)}</title>
  <meta name="description" content="${esc(m.desc)}">
  <meta name="keywords" content="${esc(m.keywords)}">
  <meta name="author" content="Dmytro Bidlov (Little Bit)">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#0d0c0b">
  <link rel="canonical" href="${m.url}">
  <link rel="alternate" hreflang="en" href="${SITE}">
  <link rel="alternate" hreflang="uk" href="${SITE}uk/">
  <link rel="alternate" hreflang="x-default" href="${SITE}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="${m.url}">
  <meta property="og:site_name" content="UltimateFIXDP">
  <meta property="og:title" content="${esc(m.social)}">
  <meta property="og:description" content="${esc(m.desc)}">
  <meta property="og:image" content="${IMG}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="UltimateFIXDP: Deadly Premonition, repaired for the PC">
  <meta property="og:locale" content="${m.locale}">
  <meta property="og:locale:alternate" content="${m.other}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${esc(m.social)}">
  <meta name="twitter:description" content="${esc(m.desc)}">
  <meta name="twitter:image" content="${IMG}">
  <script type="application/ld+json">${JSON.stringify(app)}</script>
  <script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@type': 'FAQPage', inLanguage: lang, mainEntity: faq })}</script>
`;
}

// The text of every element marked data-i18n / data-i18n-html, written into the markup.
function translate(html, t) {
  const re = /<([a-z0-9]+)\b([^>]*?)\sdata-i18n(-html)?="([^"]+)"([^>]*)>/g;
  let out = '', pos = 0, m;
  while ((m = re.exec(html))) {
    const tag = m[1], key = m[4], open = m.index + m[0].length;
    let depth = 1, i = open;
    const step = new RegExp('<(/?)' + tag + '\\b[^>]*>', 'g');
    step.lastIndex = open;
    let s, close = -1;
    while ((s = step.exec(html))) {
      depth += s[1] ? -1 : 1;
      if (!depth) { close = s.index; break; }
    }
    if (close < 0 || t[key] === undefined) continue;
    out += html.slice(pos, open) + (m[3] ? t[key] : esc(t[key]).replace(/&quot;/g, '"'));
    pos = close;
    re.lastIndex = close;
  }
  return out + html.slice(pos);
}

let page = fs.readFileSync('index.html', 'utf8');
const version = (page.match(/"softwareVersion":\s*"([^"]+)"/) || [])[1] || '';
const a = page.indexOf('<title>'), b = page.indexOf('  <link rel="icon"');
if (a < 0 || b < 0 || !version) throw new Error('index.html: the head is not in the expected form');
page = page.slice(0, page.lastIndexOf('\n', a) + 1) + head('en', version) + page.slice(b);
page = page.replace(/<html lang="[^"]*"[^>]*>/, '<html lang="en" data-page-lang="en">');
fs.writeFileSync('index.html', page);

let uk = page.replace(head('en', version), head('uk', version));
uk = uk.replace('<html lang="en" data-page-lang="en">', '<html lang="uk" data-page-lang="uk">').replace('<body data-lang="en">', '<body data-lang="uk">');
uk = translate(uk, D.uk);
// relative addresses now start one folder up; links inside the page and whole addresses stay
uk = uk.replace(/\b(href|src)="(?!https?:|#|\/|mailto:|data:)([^"]*)"/g, '$1="../$2"');
uk = uk.replace('alt="Artwork of Deadly Premonition: the main characters under a tree"', 'alt="Ілюстрація до Deadly Premonition: головні герої під деревом"');
fs.mkdirSync('uk', { recursive: true });
fs.writeFileSync('uk/index.html', uk);
const day = new Date().toISOString().slice(0, 10);
fs.writeFileSync('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
<url><loc>${SITE}</loc><lastmod>${day}</lastmod><xhtml:link rel="alternate" hreflang="en" href="${SITE}"/><xhtml:link rel="alternate" hreflang="uk" href="${SITE}uk/"/></url>
<url><loc>${SITE}uk/</loc><lastmod>${day}</lastmod><xhtml:link rel="alternate" hreflang="en" href="${SITE}"/><xhtml:link rel="alternate" hreflang="uk" href="${SITE}uk/"/></url>
<url><loc>${SITE}analysis.html</loc><lastmod>${day}</lastmod></url>
</urlset>
`);
console.log('index.html head rebuilt, uk/index.html written (' + uk.length + ' bytes), version ' + version);
