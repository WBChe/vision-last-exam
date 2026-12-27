The silent video at `/workspace/input.mp4` contains three NBA plays. Each play
starts with a one-second title card (`player1`, `player2`, or `player3`) followed
by five seconds of game footage. A solid gray silhouette covers one player's
visible body in each play. The three players are different.

Who is the player shown in gray in each play?

Use only the supplied video and your existing knowledge. Write one UTF-8 JSON
object to `/workspace/answer.json`. Use the three title card labels as keys.
For each key, give the full English roster name of the player in the clip
immediately following that card.

```json
{
  "player1": "<full name for the first play>",
  "player2": "<full name for the second play>",
  "player3": "<full name for the third play>"
}
```

You earn 1 point if all three names match their respective clips and 0 otherwise.
The official spelling and its standard unaccented English spelling are accepted.
The grader applies Unicode NFKC normalization, trims and collapses whitespace,
then ignores case. It rejects partial names, alternative guesses, extra fields,
duplicate keys, a byte order mark and text outside the JSON object.
