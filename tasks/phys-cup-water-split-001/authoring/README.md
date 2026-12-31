# Two-cup water split

Give the model only `instruction.md` and `environment/assets/input.mp4`. WBChe filmed all four rounds and supplied the final left–right splits before the reference solver was written. The video preserves the recording order and round numbers.

## Video and answer key

Frame numbers start at zero and include both endpoints. Each title lasts 60 frames. The final two columns show the fitted share of the pouring cup before quantization and the contributor's labels in viewer order.

| Title | Source in water-test/ | Title frames | Footage frames | Last pour sampled | Source share | Left, right |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| round1 | round-1.mp4 | 0–59 | 60–726 | 641–645 | 0.536 (right) | 1/2, 1/2 |
| round2 | round-2.mp4 | 727–786 | 787–1642 | 1564–1568 | 0.348 (right) | 2/3, 1/3 |
| round3 | round-3.mp4 | 1643–1702 | 1703–2002 | 1929–1933 | 0.450 (left) | 1/2, 1/2 |
| round4 | round-4.mp4 | 2003–2062 | 2063–2648 | 2566–2570 | 0.318 (left) | 1/3, 2/3 |

To rebuild, run `authoring/build_video.sh /path/to/water-test /path/to/new/input.mp4` from this task directory. The script uses FFmpeg with libx264, drawtext and DejaVu Sans Bold. It removes audio and source tags, preserves all 2,409 recorded frames and inserts four black title cards with white lettering. The result has 2,649 frames at 30 fps, or 88.3 seconds.

## Visual inference

This task asks for the final distribution of a conserved volume after repeated transfers in both directions. The last pouring cup's rim and the stream against the red background give a way to estimate how much remains in it. Fit a tapered cup to the upright profile, measure its tilt and the height of the stream at the lip, and integrate the volume below the estimated water surface. Normalize by the initial volume, choose the nearest of the five fractions and assign the complement to the receiving cup.

The reference code in `solution/predict.py` uses hand-marked frame numbers and rim endpoints. It approximates the cup's top diameter as 0.95 times its height and the bottom diameter as 0.75 times its top diameter. The first visible flow near frames 119, 843, 1742 and 2102 gives an approximate starting tilt of 27 degrees. The code measures the bright stream in three columns just beyond the lip over five frames and extrapolates its upper edge back to the rim. This correction matters in round3, where water still flows strongly as the cup starts to turn upright.

The contributor's labels in `tests/gt.json` determine grading. The geometric estimates are a consistency check developed with those labels available. Sloshing, perspective and uncertainty in the rim position can affect the estimates. The task does not include independent volume measurements.

## Frontier Model Failure

On 1 January 2027 (UTC+8), OpenAI GPT-6.3 Astra (xhigh, Codex 0.180.0) submitted one answer in each of two independent sessions. Neither session inherited the authoring conversation or received verifier feedback. Both submissions were valid JSON. The unchanged `tests/test.sh` requires all four ordered pairs to match.

| Input | Elapsed | Correct rounds | Reward |
| --- | ---: | ---: | ---: |
| Instruction and video | 591.7 s | 3/4 | 0 |
| Instruction alone | 22.3 s | 0/4 | 0 |

The video solver used FFmpeg to inspect the pours, estimated cup tilt and geometry, and simulated outflow. It correctly identified that the last pour in rounds 3 and 4 went from left to right. It predicted `["1/3", "2/3"]` for both. This matched round 4 but underestimated the left cup's share in round 3 by one sixth of the starting volume. The contributor labeled round 3 `["1/2", "1/2"]`.

The model reported the most uncertainty in round 3. The paper walls obscure the settled levels. In frames 1929–1933, water is still flowing as the left cup tilts. The reference estimate of 0.450 remaining is only about 0.033 above the midpoint between one third and one half. This illustrates why the choice is sensitive to the flow estimate. The midpoint is a diagnostic for the reference method. Grading uses exact labels.

All solver commands ran in separate Bubblewrap network namespaces with only loopback available. The outer Codex host had network access. A review of tool calls confirmed no web searches (`web_search = 0`), external lookups or access to the solutions, labels or verifier during either run. See [frontier.json](frontier.json) for the predictions, input hashes and scores. One trial per condition documents this error without estimating a general failure rate.

The hashes in `frontier.json` identify the files at evaluation time. After the trials, the contributor confirmed original authorship of the footage. Only the provenance fields in `task.toml` changed among the hashed files. With no auxiliary JSON, CSV or text files in the workspace, the instruction-only control also covers the metadata-only baseline in §4.1 of the task design guide.

## Verification

Run `python3 authoring/test_verifier.py` to exercise the shell verifier on all 625 conserving submissions and malformed inputs. Only one valid submission passes. Independent uniform guesses over the five possible splits have a 1/625 (0.16%) chance of success. Always choosing equal shares scores zero.
