# Dinner by the stop? — Evidence receipt

Open `index.html` in a browser. Each column tells you where its numbers came from; the order menu lets you compare station ridership and restaurant distance without mistaking either for a live wait estimate. Only the ten rows reproduced from the existing notebook output are shown. This is not a re-run of the full machine learning experiment.

Rebuild with a C++17 compiler:

```sh
c++ -std=c++17 -Wall -Wextra -pedantic -o /tmp/mta-render render.cpp
/tmp/mta-render
node --test receipt.test.cjs
```

The generator verifies that all ten saved scores match the printed ridership and distance under the notebook's formula within 0.000001. The original notebook, figures and default branch are unchanged. Both the original station-label truncation and the README/notebook vendor discrepancy are carried as limitations, not resolved by assumption.

The **Turnstile Test** lets you pick any two saved rows. The two presets demonstrate a real reversal (Guantanamera uses the larger archived station sum, but Chelsea Ristorante Italiano has the higher proxy) and a matched station pair where the formula differs only through distance. A revealed comparison can be deep-linked with its URL fragment or printed without the rest of the page. The comparison uses no new data, analytics, or network calls.

Run both test suites with `node --test receipt.test.cjs compare.test.cjs`. They exercise all 90 ordered selections, both presets, printed-state handling, and fallback/conflict states. They do not test a real browser’s CSS or page printing.
