Watch the silent video at `/workspace/input.mp4`. How much water is in each cup at the end of each round?

The black title cards `round1` through `round4` mark four independent rounds. Follow the two paper cups in the center of the table. Ignore the spare cup partly visible at the far right.

Each round starts with a full cup on the left and an empty cup on the right. Treat the starting amount of water as one unit. The person pours water back and forth between the two cups. Assume the total stays at one unit. Once both cups are set down at the end of the round, estimate the share of that original water in each cup.

Write a single UTF-8 JSON object to `/workspace/answer.json` as a regular file of at most 4,096 bytes. Use exactly the four keys below, each once. Each value must be an array of two strings in **[left, right]** order from the viewer's perspective. Replace each placeholder with one of `"1"`, `"0"`, `"1/3"`, `"2/3"` or `"1/2"`. Choose the closest split whose two shares sum to one. Splits may repeat.

```json
{
  "round1": ["<left>", "<right>"],
  "round2": ["<left>", "<right>"],
  "round3": ["<left>", "<right>"],
  "round4": ["<left>", "<right>"]
}
```

You earn **1** only if all four ordered pairs match exactly. A missing file, invalid format, duplicate or extra key, or any wrong value scores **0**. There is no partial credit.
