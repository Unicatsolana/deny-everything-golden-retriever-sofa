# Test results

Gate from RULES.txt: `/output/entry.png` a whole PNG or JPEG, at most
1 MiB (1,048,576 bytes) and 1024 by 1024 pixels.

Runs (grader flags, `python3 -P -s main.py <dir>`):

- Output: `entry.png`, PNG, RGB, 1024x1024.
- Size: 318,257 bytes — under the 1,048,576-byte cap.
- Determinism: two runs produced identical sha256
  `4a43a524cd76fc12f5366fa356d0bad3325e86fc9bba50e4dcefdadbf25a3be4`.
- Runtime: about 1 s per run locally, well under the 60 s run budget.
- Visual check: rendered and inspected four times during the build.
  Round 1: speech text overflowed the bubble, ears read spaniel, the burst
  cushion was hidden behind the dog. Round 2: flying fabric shreds read as
  play buttons and the coral flap lining read as red tongues; both removed
  or reduced to a thin underside strip. Round 3: flaps read as balloons;
  given a jagged torn edge. Final image reads at a glance: golden retriever
  upright and proud in the exploded cushion, oath paw raised, fluff wig,
  side-eye, torn flaps and springs flanking him, fluff drifts burying the
  floor, caption fully inside the bubble.
