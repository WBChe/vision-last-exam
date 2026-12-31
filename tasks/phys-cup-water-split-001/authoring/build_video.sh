#!/usr/bin/env bash
# Rebuild from the four original phone videos. Never overwrite an existing file.
set -euo pipefail
src="${1:?supply the directory containing round-1.mp4 through round-4.mp4}"
out="${2:?supply a new output MP4 path}"
font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

inputs=()
filters=""
sequence=""
for n in 1 2 3 4; do
    inputs+=(-threads 1 -i "$src/round-$n.mp4")
    filters+="color=black:s=1280x720:r=30:d=2,drawtext=fontfile=$font:text=round$n:fontcolor=white:fontsize=88:x=(w-tw)/2:y=(h-th)/2[title$n];"
    filters+="[$((n-1)):v:0]setsar=1,settb=1/30,setpts=N[clip$n];"
    sequence+="[title$n][clip$n]"
done

# Keep one output frame per source frame, including the end of each pour.
exec ffmpeg -nostdin -n -v error "${inputs[@]}" -filter_complex_threads 1 \
    -filter_complex "${filters}${sequence}concat=n=8:v=1:a=0,settb=1/30,setpts=N[v]" \
    -map '[v]' -an -sn -dn -map_metadata -1 -map_chapters -1 \
    -r 30 -c:v libx264 -threads 3 -preset medium -crf 16 -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
    -movflags +faststart -fflags +bitexact "$out"
