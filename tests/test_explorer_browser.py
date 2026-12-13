"""Drive the built explorer in a real browser to catch slider interaction bugs.

The calculation tests run the model functions directly, so they cannot see a slider
that loses its drag when the table re-sorts, or a range step that rounds a source
value. These tests use an actual pointer drag and keyboard input in Chromium.

They need Node with Playwright and network access to load React from cdnjs, and are
skipped when either is missing.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXPLORER = ROOT / "tam_explorer.html"

SCRIPT = r"""
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  try {
    await page.goto('file://' + process.argv[1]);
    await page.waitForSelector('table', { timeout: 15000 });
  } catch (e) {
    process.stdout.write(JSON.stringify({ skip: 'explorer did not load: ' + e.message }));
    await browser.close();
    return;
  }
  const order = () => page.locator('tbody th.indication-cell').evaluateAll(
    cells => cells.map(c => c.firstChild.textContent));
  const label = (name, text) => page.locator(
    `section.lineinputs[aria-label="Inputs for ${name}"] label`, { hasText: text }).textContent();

  // Drag Breast's price from $175,000 to the minimum. Breast falls in rank on the way.
  const breast = 'Breast, high risk';
  await page.getByRole('button', { name: 'Show inputs and math for ' + breast }).click();
  const before = await order();
  const slider = page.locator(`section.lineinputs[aria-label="Inputs for ${breast}"] input[id$="-yearOnePrice"]`);
  await slider.scrollIntoViewIfNeeded();
  const box = await slider.boundingBox();
  const y = box.y + box.height / 2, x0 = box.x + box.width * (125000 / 350000);
  await page.mouse.move(x0, y);
  await page.mouse.down();
  for (let i = 1; i <= 30; i++) await page.mouse.move(x0 - (x0 - box.x + 2) * i / 30, y);
  const during = await order();
  await page.mouse.up();
  const after = await order();
  const dragged = await label(breast, 'Year-one price');

  // Step a share slider right then left: it must return to the exact source value.
  const shares = {};
  for (const name of ['Ovarian, serous', 'Mesothelioma, pleural', 'Renal cell, clear cell']) {
    await page.getByRole('button', { name: 'Show inputs and math for ' + name }).click();
    const share = page.locator(`section.lineinputs[aria-label="Inputs for ${name}"] input[id$="-share"]`);
    await share.focus();
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('ArrowLeft');
    shares[name] = await label(name, 'Share reaching setting');
  }
  process.stdout.write(JSON.stringify({ before, during, after, dragged, shares, errors }));
  await browser.close();
})();
"""


def _has_playwright() -> bool:
    if shutil.which("node") is None:
        return False
    return subprocess.run(["node", "-e", "require('playwright')"],
                          capture_output=True).returncode == 0


@pytest.fixture(scope="module")
def browser_run() -> dict:
    if not EXPLORER.exists():
        pytest.skip("explorer not built")
    if not _has_playwright():
        pytest.skip("Node with Playwright is needed to drive the explorer")
    done = subprocess.run(["node", "-e", SCRIPT, str(EXPLORER)], capture_output=True,
                          text=True, timeout=120, check=True)
    result = json.loads(done.stdout)
    if "skip" in result:
        pytest.skip(result["skip"])
    assert result["errors"] == []
    return result


def test_row_slider_drag_reaches_its_end_while_the_row_changes_rank(browser_run):
    assert browser_run["dragged"].endswith("$50,000")
    # Order is held for the whole drag, then re-sorts on release.
    assert browser_run["during"] == browser_run["before"]
    assert browser_run["after"] != browser_run["before"]


def test_share_slider_keeps_source_precision(browser_run):
    assert browser_run["shares"] == {
        "Ovarian, serous": "Share reaching setting 28.08%",
        "Mesothelioma, pleural": "Share reaching setting 10.2%",
        "Renal cell, clear cell": "Share reaching setting 11.9%",
    }
