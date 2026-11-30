# Optional home lab: switch views in one document

Save index.html in a new practice folder. This page stores one practice pin in localStorage.

```html
<!doctype html>
<meta charset="utf-8">
<title>Pin board</title>
<button id="pin">Pin web</button>
<button id="notes">Open Notes</button>
<p id="view"></p>
<p id="pins"></p>
<script>
const key = "cs-academy-lab-pins";
const view = document.querySelector("#view");
const pins = document.querySelector("#pins");

function render() {
  view.textContent = location.hash === "#notes" ? "Notes" : "Status";
  const saved = localStorage.getItem(key);
  pins.textContent = saved === null ? "No pins" : JSON.parse(saved).join(", ");
}

document.querySelector("#pin").addEventListener("click", () => {
  localStorage.setItem(key, JSON.stringify(["web"]));
  render();
});
document.querySelector("#notes").addEventListener("click", () => {
  history.pushState(null, "", "#notes");
  render();
});
window.addEventListener("popstate", render);
render();
</script>
```

In the same folder, run:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Visit http://127.0.0.1:8000/. Press Pin web, then Open Notes once. Expect Notes and web.
Press Back once. Expect Status and web. Reload. The same pin should remain.
Try clearing only this lab's key in the browser Console. Then reload.

```javascript
localStorage.removeItem("cs-academy-lab-pins");
console.log(localStorage.getItem("cs-academy-lab-pins") === null);
```

The log shows true. The page now says No pins. Stop the server with Ctrl+C.
Check that the view followed the URL, while the pin followed storage.
If you keep a home lab log, record both observations in your own practice repository.
