# Will it drop?

Watch the silent video at `/workspace/input.mp4`. Predict the result of each
of the five putts using only the supplied footage. Each black title card
(`shot1` through `shot5`) introduces 1.5 seconds of video at 30 fps.

Each clip ends before the outcome is visible. The ball may already be
rolling when it enters the frame. Use its direction and speed relative
to the cup, allowing for perspective and camera motion. The footage may
leave some uncertainty about the slope and speed of the green.

Use `in` if the ball drops into the cup and stays there on that stroke.
Use `miss` for every other outcome, including a lip-out, rolling past
the cup or stopping outside it.

## Answer

Write a regular UTF-8 JSON file at `/workspace/answer.json` of at most 4096
bytes, without a byte order mark or Markdown fences. Replace the placeholders
with exactly five lowercase labels in title card order.

```json
{"outcomes": ["<shot1>", "<shot2>", "<shot3>", "<shot4>", "<shot5>"]}
```

All five labels must be correct for a score of 1. Everything else scores 0,
including a missing file, a symbolic link, invalid JSON, extra or duplicate
keys, or labels with altered spelling, capitalization or whitespace.
