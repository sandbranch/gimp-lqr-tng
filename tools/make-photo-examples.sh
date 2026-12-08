#!/bin/sh
# Makes the photo examples of the page with the plug-in itself:
#   tools/make-photo-examples.sh /path/to/gimp-lqr-tng [workdir]
# Downloads three CC0 photos from Wikimedia Commons (1280 px wide), draws
# the masks (masks.py), builds and installs the plug-in into the repo's
# throwaway test profile as tests/run.sh does, runs photo-examples.py in
# a headless, isolated GIMP and writes the JPEGs into img/.
set -e
here=$(cd "$(dirname "$0")" && pwd)
page=$(dirname "$here")
src=$(cd "$1" && pwd)
work=${2:-$(mktemp -d)}
mkdir -p "$work/out"
get () {
    [ -f "$work/$1.jpg" ] && return
    curl -sfL -A 'lqr-tng-page-examples' -o "$work/$1.jpg" \
      "https://commons.wikimedia.org/wiki/Special:FilePath/$2?width=1280"
    sleep 5
}
get tree 'In_the_shade_of_the_lone_tree_(Unsplash).jpg'
get boat 'Fishing_boats,_morning,_Beach,_Rincon_de_la_Victoria,_Andalusia,_Spain.jpg'
get lighthouse 'Wollongong_Breakwater_Lighthouse_(21351551761).jpg'
python3 "$here/masks.py" "$work"

out=$src/tests/output
GIMP_RUN_HOME=$out/gimp-home
export GIMP_RUN_HOME
# shellcheck source=/dev/null
. "$src/tests/isolate.sh"
"$devtools/gimp-build.sh" "$src" "ninja -C '$out/build' install" >/dev/null
gimp_run --timeout=900 --env=GIMP3_DIRECTORY="$out/profile" \
  --env=LQRT_EX_IN="$work" --env=LQRT_EX_OUT="$work/out" -- \
  gimp-console-3.2 --no-interface --no-data --no-fonts \
  --batch-interpreter python-fu-eval \
  -b "exec(open('$here/photo-examples.py').read())" --quit 2>&1 | grep '^LQRT-EX'
for f in "$work"/out/*.png; do
    convert "$f" -strip -quality 88 "$page/img/$(basename "$f" .png).jpg"
done
for n in tree boat lighthouse; do
    convert "$work/$n.jpg" -strip -quality 88 "$page/img/$n.jpg"
done
# the lighthouse's post, close up, before and after
for n in lighthouse lighthouse-carved; do
    convert "$page/img/$n.jpg" -crop 400x260+430+440 +repage -quality 88 \
      "$page/img/$n-detail.jpg"
done
echo "img/ updated from $work"
