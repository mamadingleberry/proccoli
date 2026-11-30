# Bug 41: A graphs-fit test fails at random on CI

Plan: [plan/bugs/bug-41-a-graphs-fit-test-fails-at-random.md](../../plan/bugs/bug-41-a-graphs-fit-test-fails-at-random.md)

*Fixed; in Unreleased.*

**Cause in the code:** `GraphsFillThePageTest` in `tests/test_ui_pages.py` pumped the main loop for a fixed 1.5 s after changing the page. `ScrollingPage.refit()` runs the fit on idle after the layout that shows the change, and the graphs' new `content-height` takes effect only on the next frame. On the headless Broadway display, frames come about 1 s apart once it's idle, so the second frame can land after 1.5 s. The app itself is right: the page always settles inside the viewport.

**Fix:** `assert_settles_to_fit(page, laid_out)` waits until `laid_out()` (the row around the graph got taller; the new graph is mapped), then until the graphs fit, each for at most 5 s, then asserts. A wait on a condition keeps the test honest about when it checks, rather than guessing how long frames take.
