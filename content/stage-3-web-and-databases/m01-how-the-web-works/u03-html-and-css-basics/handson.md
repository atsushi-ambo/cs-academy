# Hands-on lab: inspect HTML and CSS in a local page

Create a temporary folder with a minimal HTML page and serve it locally:

```sh
lab=$(mktemp -d)
cat > "$lab/index.html" <<'EOF'
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Box Model Demo</title>
  <style>
    .box { width: 200px; padding: 16px; border: 4px solid #333; margin: 12px; }
    .border-box { box-sizing: border-box; }
    #highlight { color: crimson; }
    .note { color: navy; }
  </style>
</head>
<body>
  <main>
    <h1 id="highlight" class="note">HTML &amp; CSS Lab</h1>
    <div class="box">content-box (rendered border width = 240px)</div>
    <div class="box border-box">border-box (rendered border width = 200px)</div>
  </main>
</body>
</html>
EOF
python3 -m http.server 8083 --bind 127.0.0.1 --directory "$lab"
```

Open `http://127.0.0.1:8083/` in your browser or fetch it with `curl -i http://127.0.0.1:8083/`.
In DevTools, inspect the `<h1>` (confirm `#highlight` beats `.note`) and compare the computed box sizes of the two `.box` elements. Stop the server with Ctrl+C.
