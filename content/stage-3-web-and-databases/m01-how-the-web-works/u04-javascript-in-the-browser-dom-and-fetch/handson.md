# Optional home lab: a live DOM update

In a new practice folder, save this sample as index.html. The button has an id, and the status is a paragraph.

```html
<!doctype html>
<meta charset="utf-8">
<title>Server board</title>
<button id="refresh">Refresh</button>
<p id="status">Idle</p>
<script>
const button = document.querySelector("#refresh");
const label = document.querySelector("#status");

async function refresh() {
  label.textContent = "Loading";
  try {
    const response = await fetch("/status.json");
    if (!response.ok) {
      label.textContent = "HTTP " + response.status;
      return;
    }
    const data = await response.json();
    label.textContent = data.status;
  } catch (error) {
    label.textContent = "Could not load status";
  }
}

button.addEventListener("click", refresh);
</script>
```

In the same folder, create the data and serve the two files.

```sh
printf '%s\n' '{"status":"Up"}' > status.json
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/ in a browser and click Refresh once. The last text should be Up.
Loading may be quick on a local server. Open the browser developer tools and look at its Network tab.
Find status.json and check its status code. In the Console tab, try the same fetch against a missing file.

```javascript
fetch("/missing.json").then(r => console.log(r.status, r.ok));
```

The log line contains 404 false. The console may also report the failed request separately.
Change the fetch path in index.html to /missing.json. Reload and click again. The label should say HTTP 404.
Check that you can show a success and an error with the same button. Stop the server with Ctrl+C.
If you keep a separate practice repository, record what changed in the DOM and what appeared in the Network tab.
