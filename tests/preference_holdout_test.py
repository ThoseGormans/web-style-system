"""Independent transit desk holdout. One bounded fragment per stable instance ID.
Keep the expected tuple fixed even when the detector misses a tag. The fragments test
static categorization only, not visibility, reachability, behavior or design consent.
"""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/web-style-system/scripts'))
from preference_discovery import inventory

# Stable ID, family, expected native/custom candidate, static HTML.
TRANSIT=(
    ('journey','01','h1','<H1>Journeys</H1>'),
    ('connections','01','h4','<h4>Connections</h4>'),
    ('routes','01','h5','<h5>Direct routes</h5>'),
    ('notes','01','h6','<h6>Notes</h6>'),
    ('mast','02','header','<header>Transit desk</header>'),
    ('crumb','02','nav','<nav aria-label="Breadcrumbs">Routes</nav>'),
    ('feed','02','main','<main id="today"></main>'),
    ('rail','02','aside','<aside>Service notes</aside>'),
    ('end','02','footer','<footer>Desk 8</footer>'),
    ('trip','03','article','<article>Route 80</article>'),
    ('map','03','figure','<figure><figcaption>Route diagram</figcaption></figure>'),
    ('fare','03','section','<section aria-label="Fare">€15</section>'),
    ('stops','04','details','<details open>Terminal B</details>'),
    ('title','04','summary','<summary>Track changes</summary>'),
    ('earlier','05','button','<button type="button" disabled>Earlier</button>'),
    ('link','05','a','<a href="#today">Today ›</a>'),
    ('print','05','button','<button aria-label="Print">⎙</button>'),
    ('refresh','05','button','<button type="button">Refresh</button>'),
    ('ordered','06','ol','<ol reversed><li>Desk 1</li></ol>'),
    ('unordered','06','ul','<ul><li>Desk 2</li></ul>'),
    ('grid','06','table','<table><caption>Stops</caption></table>'),
    ('entry','07','form','<form autocomplete="off"></form>'),
    ('destination','07','label','<label for="stop">Destination (required)</label>'),
    ('stop','07','input','<input type="search" id="stop" required>'),
    ('date','07','input','<input type="date" aria-label="Departure">'),
    ('platform','07','select','<select><option>All platforms</option></select>'),
    ('comment','07','textarea','<textarea readonly>Closed</textarea>'),
    ('tickets','07','fieldset','<fieldset><legend>Tickets</legend></fieldset>'),
    ('load','08','meter','<meter value=".6">60%</meter>'),
    ('busy','08','progress','<progress>Loading</progress>'),
    ('result','08','output','<output>9 journeys</output>'),
    ('notice','08','span','<span role="status">Updated</span>'),
    ('late','08','p','<p role="alert">Late</p>'),
    ('confirm','09','dialog','<dialog open>Confirm changes</dialog>'),
    ('warning','09','div','<div role="alertdialog" aria-modal="true">Delay</div>'),
    ('hint','09','div','<div popover id="tip">Changes</div>'),
    ('audio','10','audio','<audio controls>Announcement</audio>'),
    ('station','10','img','<img alt="Transit stop">'),
    ('sign','10','video','<video controls>Boarding signs</video>'),
    ('departure','11','time','<time datetime="08:41">08:41</time>'),
    ('minutes','11','data','<data value="12">12 minutes</data>'),
    ('direction','12','html','<html dir="rtl" lang="ar"></html>'),
    ('language','12','html','<html lang="de"></html>'),
    ('paper','13','iframe','<iframe title="PRINT"></iframe>'),
    ('preview','13','iframe','<iframe title="Print preview"></iframe>'),
    ('gauge','14','fare-gauge','<fare-gauge></fare-gauge>'),
    ('switch','14','span','<span role="button" tabindex="0">Jump</span>'),
    ('custom','14','div','<div aria-expanded="true">Line status</div>'),
)


class Holdout(unittest.TestCase):
    def test_transit_inventory(self):
        self.assertEqual(len({entry[0] for entry in TRANSIT}),len(TRANSIT))
        self.assertEqual({entry[1] for entry in TRANSIT},{f'{i:02d}' for i in range(1,15)})
        misses=[]
        wrong=[]
        for key,family,tag,fragment in TRANSIT:
            rows=inventory(fragment)
            if not rows:
                misses.append(key)
            elif rows!=[dict(family=family,tag=tag,occurrence=1)]:
                wrong.append((key,rows))
        print('Transit source instances',len(TRANSIT),'missed',misses,'wrong or duplicate',wrong)
        self.assertEqual(wrong,[])
        self.assertGreaterEqual((len(TRANSIT)-len(misses))/len(TRANSIT),.95,misses)
