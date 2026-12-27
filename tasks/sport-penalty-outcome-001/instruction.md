Goal, Save, or Miss?

Watch /workspace/input.mp4. It contains five different soccer penalty
kicks. Each black title card identifies the kick that follows it, from
play1 through play5. The video runs at 30 frames per second. Each play has
30 title frames and 68 action frames. The last eight samples follow the
kick. The recording cuts off before the outcome is visible. The ball may
be briefly obscured by another player.

Predict the actual outcome of each original kick. Use only the supplied
video and work offline. Base your prediction on the ball's flight relative
to the goal and the goalkeeper's motion. Do not use match identification,
prior knowledge of a game's result or external information.

Choose exactly one label per kick.

- "goal": The entire ball crosses the goal line between the posts and
  below the crossbar, even if the goalkeeper touches it first.
- "save": The goalkeeper catches, blocks, or deflects an on-target shot
  and the ball does not go in.
- "miss": The ball goes wide or over the crossbar without touching the
  goalkeeper.

Only the original kick counts. There are no woodwork or rebound cases.
Labels may repeat.

Write one UTF-8 JSON object to /workspace/answer.json. Replace each
placeholder with one of the three lowercase strings above.

{
  "play1": "<label>",
  "play2": "<label>",
  "play3": "<label>",
  "play4": "<label>",
  "play5": "<label>"
}

Use exactly these five keys, each once. Key order does not matter.
Keys and values are case-sensitive. Do not add whitespace inside keys
or labels. Do not include explanations, extra fields, or Markdown.

All five predictions must match the recorded outcomes for a reward of 1.
Otherwise the reward is 0. Submit a regular file. Missing or empty files, invalid UTF-8 or JSON,
duplicate keys, missing or extra fields, and non-string or invalid labels
receive 0.
