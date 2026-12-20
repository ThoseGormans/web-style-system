"""Independent library checkout source expectations, authored before first execution.

Each ID names one isolated source candidate. This measures markup discovery only.
Do not change the expected labels to accommodate observed detector output.
"""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/web-style-system/scripts'))
from preference_discovery import inventory


LIBRARY = (
    # Family, stable identity, tag, bounded source fragment.
    ('01', 'library-title', 'h1', '<h1>North Pier Lending Library</h1>'),
    ('01', 'checkout-title', 'h2', '<H2 id="loans">Check out books</H2>'),
    ('01', 'returns-title', 'h3', '<h3>Returns and extensions</h3>'),
    ('01', 'hours-title', 'h4', '<h4 lang="fr">Heures d’ouverture</h4>'),
    ('02', 'masthead', 'header', '<header>North Pier</header>'),
    ('02', 'account-navigation', 'nav', '<nav aria-label="Account">Your shelf</nav>'),
    ('02', 'checkout-region', 'main', '<main tabindex="-1">Loan requests</main>'),
    ('02', 'branch-hours', 'aside', '<aside aria-label="Branch hours">Open until 7</aside>'),
    ('02', 'contact', 'footer', '<footer>Ask the librarian</footer>'),
    ('03', 'book-card', 'article', '<article lang="es">La biblioteca del puerto</article>'),
    ('03', 'shelf-map', 'figure', '<figure><figcaption>Floor 2 · Shelf 8</figcaption></figure>'),
    ('03', 'loan-policy', 'section', '<section aria-label="Loan terms">Two weeks</section>'),
    ('04', 'loan-conditions', 'details', '<details name="loan">Conditions apply</details>'),
    ('04', 'loan-trigger', 'summary', '<summary>Read conditions</summary>'),
    ('04', 'renewal-exceptions', 'details', '<details open>Some books cannot be renewed.</details>'),
    ('05', 'extend', 'button', '<button type="button" disabled>Renew</button>'),
    ('05', 'open-book', 'a', '<a href="#isbn-1">View title</a>'),
    ('05', 'add-volume', 'button', '<button aria-label="Add second volume">+</button>'),
    ('05', 'collection-link', 'a', '<a href="#queue" aria-current="page">Reservations</a>'),
    ('06', 'basket', 'ul', '<ul aria-label="Books in basket"><li>Blue water</li></ul>'),
    ('06', 'waitlist', 'ol', '<ol start="7"><li>Member seven</li></ol>'),
    ('06', 'return-schedule', 'table', '<table><caption>Due dates</caption></table>'),
    ('06', 'renewal-grid', 'div', '<div role="grid" aria-label="Renewals"></div>'),
    ('07', 'lending-form', 'form', '<form novalidate></form>'),
    ('07', 'account-label', 'label', '<label for="card">Card number (required)</label>'),
    ('07', 'account-card', 'input', '<input id="card" required autocomplete="off">'),
    ('07', 'book-search', 'input', '<input type="search" aria-label="Find a title">'),
    ('07', 'pickup-location', 'select', '<select><option>North Pier</option></select>'),
    ('07', 'delivery-instructions', 'textarea', '<textarea maxlength="140"></textarea>'),
    ('07', 'formats', 'fieldset', '<fieldset disabled><legend>Formats</legend></fieldset>'),
    ('08', 'renewal-message', 'div', '<div role="status">Renewed</div>'),
    ('08', 'reservation-timeout', 'span', '<span role="alert">Reservation expired</span>'),
    ('08', 'borrowing-limit', 'meter', '<meter min="0" max="8" value="4">Four of eight</meter>'),
    ('08', 'download-state', 'progress', '<progress aria-label="Preparing ebook"></progress>'),
    ('08', 'checkout-total', 'output', '<output aria-live="polite">Three loans</output>'),
    ('09', 'cancel-hold', 'dialog', '<dialog aria-label="Cancel reservation?"></dialog>'),
    ('09', 'fee-warning', 'section', '<section role="alertdialog" aria-modal="true">Fees due</section>'),
    ('09', 'barcode-overlay', 'div', '<div popover="manual" id="badge">Borrower badge</div>'),
    ('10', 'book-jacket', 'img', '<img alt="Cover unavailable" loading="lazy">'),
    ('10', 'audiobook-sample', 'audio', '<audio controls preload="none">No sample</audio>'),
    ('10', 'author-intro', 'video', '<video controls muted>Author reading</video>'),
    ('10', 'branch-picture', 'picture', '<picture></picture>'),
    ('11', 'return-date', 'time', '<time datetime="2031-05-11">11 May</time>'),
    ('11', 'penalty-amount', 'data', '<data value="0">No balance</data>'),
    ('11', 'loan-term', 'time', '<time datetime="P14D">14 days</time>'),
    ('12', 'arabic-catalog', 'html', '<html lang="ar" dir="rtl"></html>'),
    ('12', 'spanish-checkout', 'html', '<html lang="es-MX"></html>'),
    ('12', 'auto-direction', 'html', '<html dir="auto"></html>'),
    ('13', 'receipt-preview', 'iframe', '<iframe title="Print preview"></iframe>'),
    ('13', 'loan-slip', 'iframe', '<iframe title="Print"></iframe>'),
    ('13', 'print-receipt', 'iframe', '<iframe title="Print receipt"></iframe>'),
    ('14', 'barcode-reader', 'library-reader', '<library-reader></library-reader>'),
    ('14', 'pickup-switch', 'span', '<span role="switch" aria-checked="false">Curbside</span>'),
    ('14', 'shelf-tab', 'div', '<div role="tab" tabindex="0">Archived</div>'),
    ('14', 'star-picker', 'div', '<div role="slider" aria-label="Rating" aria-valuenow="3"></div>'),
)


class LibraryHoldout(unittest.TestCase):
    def test_all_checkout_instances(self):
        self.assertEqual(len({row[1] for row in LIBRARY}), len(LIBRARY))
        self.assertEqual({row[0] for row in LIBRARY}, {f'{n:02d}' for n in range(1, 15)})
        misses = []
        mismatches = []
        for family, identity, tag, html in LIBRARY:
            rows = inventory(html)
            if not rows:
                misses.append(identity)
            elif rows != [dict(family=family, tag=tag, occurrence=1)]:
                mismatches.append((identity, rows))
        correct = len(LIBRARY) - len(misses) - len(mismatches)
        print('Library checkout', correct, '/', len(LIBRARY), 'missing', misses,
              'incorrect or duplicate', mismatches)
        self.assertEqual(correct, len(LIBRARY), (misses, mismatches))
