#!/usr/bin/env bash
# Builds self-contained mockups that use the project's own CSS and fonts.
# Usage: build-mock-frames.sh <repo Jolly.Eventleaf dir> <mock dir> name:height[:fixed] ...
#   <mock dir>/<name>_body.html  = <body class="..."> + real view markup (input)
#   <mock dir>/<name>.html       = mockup block to put inside a plan item (output)
#   <mock dir>/frames-assets.html = CSS + fonts (base64) + builder script, include ONCE per report (output)
# ":fixed" is for a full-page dialog whose layout is position: fixed (no auto height).
# Never Read the outputs into context; splice them with perl/cat.
set -e
WEB="$1"; DIR="$2"; shift 2

# One CSS text: the files _Head.cshtml loads, fonts embedded, unused @font-face blocks dropped.
WEB="$WEB" perl -0e '
  use MIME::Base64;
  my $web = $ENV{WEB};
  my @css = ("Content/bootstrap.min.css", "Content/bootstrap-select.min.css",
             "Content/awesome-bootstrap-checkbox.css", "Content/fontawesome/all.min.css",
             "Content/portal-styles.css");
  # fonts that are embedded (Avenir* from /fonts, these icon sets under the "Font Awesome 7 Pro"
  # family the icon classes use); every other @font-face is removed to keep the report small
  my %keep = map { $_ => 1 } qw(fa-solid-900.woff2 fa-regular-400.woff2 fa-light-300.woff2);
  sub font_uri {
    my ($path) = @_;
    return undef unless -f $path;
    open my $f, "<:raw", $path or return undef; local $/; my $d = <$f>; close $f;
    return undef unless length $d;
    return "url(data:font/woff2;base64," . encode_base64($d, "") . ") format(\"woff2\")";
  }
  my $out = "";
  for my $rel (@css) {
    open my $fh, "<", "$web/$rel" or next; local $/; my $c = <$fh>; close $fh;
    $c =~ s/^\x{FEFF}|^\xEF\xBB\xBF//;
    $c =~ s/\@import[^;]*;//g;
    $c =~ s{\@font-face\s*\{(.*?)\}}{
      my $b = $1; my $r = "";
      if ($b =~ m{url\(\s*"?/fonts/(Avenir[^")]*\.woff2)}) {
        my $u = font_uri("$web/fonts/$1");
        if ($u) { $b =~ s{src\s*:[^;]*(;|\z)}{src: $u;}s; $r = "\@font-face {$b}"; }
      } elsif ($b =~ m{url\(\s*"?\.\./webfonts/([^")]*\.woff2)} && (my $fa = $1) && $keep{$1} && $b =~ /"Font Awesome 7 Pro"/) {
        my $u = font_uri("$web/Content/webfonts/$fa");
        if ($u) { $b =~ s{src\s*:[^;]*(;|\z)}{src: $u;}s; $r = "\@font-face {$b}"; }
      }
      $r;
    }gse;
    $out .= "/* $rel */\n$c\n";
  }
  $out .= "body { min-width: 0 !important; margin-bottom: 0 !important; }\n";
  open my $o, ">", "$ARGV[0]" or die; print $o $out; close $o;
' "$DIR/.mock.css"

{
  printf '<template id="el-mock-css"><style>\n'
  cat "$DIR/.mock.css"
  printf '</style></template>\n'
  cat <<'EOF'
<style>.el-mock-box { width: 100%; overflow: hidden; border-radius: 6px; box-shadow: 0 0 0 1px var(--rule, #ddd); }
.el-mock-open { display: inline-block; margin: 0 0 6px; font-size: 13px; cursor: pointer; }</style>
<script>
(function () {
  var mockPages = {};
  function openInNewTab(id) {
    var url = URL.createObjectURL(new Blob([mockPages[id]], { type: 'text/html' }));
    window.open(url, '_blank');
  }
  function addOpenLink(box, id) {
    var link = document.createElement('a');
    link.href = '#';
    link.className = 'el-mock-open';
    link.textContent = 'Open full screen in a new tab';
    link.addEventListener('click', function (e) { e.preventDefault(); openInNewTab(id); });
    box.parentNode.insertBefore(link, box);
  }
  function fit() {
    document.querySelectorAll('.el-mock-box').forEach(function (box) {
      var f = box.querySelector('iframe'), s = box.clientWidth / 1200;
      f.style.transform = 'scale(' + s + ')';
      box.style.height = (parseFloat(f.style.height) * s) + 'px';
    });
  }
  function build() {
    var css = document.getElementById('el-mock-css').innerHTML;
    document.querySelectorAll('.el-mock-box').forEach(function (box) {
      var id = box.dataset.mock, body = box.querySelector('template').innerHTML;
      var post = box.dataset.fixed === '1' ? '' :
        '<script>window.addEventListener("load",function(){parent.postMessage({mockId:"' + id +
        '",h:document.documentElement.scrollHeight},"*");});<\/script>';
      var head = '<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">' + css +
        '</head><body class="' + (box.dataset.bodyClass || '') + '">' + body;
      mockPages[id] = head + '</body></html>';
      box.querySelector('iframe').srcdoc = head + post + '</body></html>';
      addOpenLink(box, id);
    });
    fit();
  }
  window.addEventListener('message', function (e) {
    if (!e.data || !e.data.mockId) return;
    var box = document.querySelector('.el-mock-box[data-mock="' + e.data.mockId + '"]');
    if (box) { box.querySelector('iframe').style.height = e.data.h + 'px'; fit(); }
  });
  window.addEventListener('resize', fit);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
</script>
EOF
} > "$DIR/frames-assets.html"
rm -f "$DIR/.mock.css"

for spec in "$@"; do
  IFS=: read -r NAME H FIXED <<< "$spec"
  F=0; [ "$FIXED" = "fixed" ] && F=1
  CLS=$(perl -0ne 'print $1 if /<body[^>]*class="([^"]*)"/' "$DIR/${NAME}_body.html")
  {
    printf '<div class="el-mock-box" data-mock="%s" data-fixed="%s" data-body-class="%s">' "$NAME" "$F" "$CLS"
    printf '<iframe scrolling="no" style="width:1200px;height:%spx;border:0;display:block;transform-origin:0 0"></iframe><template>' "$H"
    perl -0pe 's/^.*?<body[^>]*>//s; s{</body>.*$}{}s' "$DIR/${NAME}_body.html"
    printf '</template></div>\n'
  } > "$DIR/$NAME.html"
done
