# Dinner by the stop? — Evidence receipt

Open `index.html` in a browser. Each column tells you where its numbers came from; the order menu lets you compare station ridership and restaurant distance without mistaking either for a live wait estimate. Only the ten rows reproduced from the existing notebook output are shown. This is not a re-run of the full machine learning experiment.

Rebuild with a C++17 compiler:

```sh
c++ -std=c++17 -Wall -Wextra -pedantic -o /tmp/mta-render render.cpp
/tmp/mta-render
node --test receipt.test.cjs
```

The generator verifies that all ten saved scores match the printed ridership and distance under the notebook's formula within 0.000001. The original notebook, figures and default branch are unchanged. Both the original station-label truncation and the README/notebook vendor discrepancy are carried as limitations, not resolved by assumption.
