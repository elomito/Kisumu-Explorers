/* Pick a spot on the home page route by clicking the picture. Clicking away from
 * the line extends it. Nothing changes on the website until the form is saved. */
document.addEventListener("DOMContentLoaded", () => {
  const spot = document.querySelector("input[data-route]");
  if (!spot) return;

  const WIDTH = 1217;
  const HEIGHT = 621;
  const SNAP = 35; // clicks this close to the line count as "on the line"

  const form = spot.closest("form");
  const field = (name) => form.querySelector(`[name="${name}"]`);
  const route = JSON.parse(spot.dataset.route);
  const current = spot.dataset.routeCurrent;
  const others = route.stops.filter((stop) => String(stop.id) !== current);
  const isTrail = Boolean(field("on_route")); // the Trail page, not Places we've been
  let change = {}; // { extend: [[x, y], ...] } and/or { shorten: true }

  const changeInput = document.createElement("input");
  changeInput.type = "hidden";
  changeInput.name = "route_change";

  const element = (tag, className, text) => {
    const node = document.createElement(tag);
    node.className = className;
    node.textContent = text;
    return node;
  };
  const svg = (tag, attributes, text) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attributes).forEach(([key, value]) => node.setAttribute(key, value));
    if (text) node.textContent = text; // textContent, so typed HTML is never run
    return node;
  };

  /** The saved line, without its last extension if "shorten" was pressed. */
  function keptPath() {
    const last = route.extensions[route.extensions.length - 1] || 0;
    return change.shorten ? route.path.slice(0, route.path.length - last) : route.path;
  }

  function project(x, y, path) {
    let best = { distance: Infinity };
    let travelled = 0;
    path.slice(1).forEach(([bx, by], index) => {
      const [ax, ay] = path[index];
      const dx = bx - ax;
      const dy = by - ay;
      const part = Math.min(Math.max(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1), 0), 1);
      const px = ax + dx * part;
      const py = ay + dy * part;
      const distance = Math.hypot(px - x, py - y);
      const length = Math.hypot(dx, dy);
      if (distance < best.distance) best = { x: px, y: py, distance, along: travelled + part * length };
      travelled += length;
    });
    return best;
  }

  /** A zigzag from the end of the line to the clicked spot, like the rest of it. */
  function snake([fromX, fromY], x, y) {
    const length = Math.hypot(x - fromX, y - fromY);
    const steps = Math.min(Math.max(Math.round(length / 45), 1), 30);
    const points = [];
    for (let i = 1; i < steps; i += 1) {
      const swing = (i % 2 ? 16 : -16) / length;
      points.push([
        Math.min(Math.max(fromX + ((x - fromX) * i) / steps - (y - fromY) * swing, 0), WIDTH),
        Math.min(Math.max(fromY + ((y - fromY) * i) / steps + (x - fromX) * swing, 0), HEIGHT),
      ]);
    }
    return [...points, [x, y]].map((pair) => pair.map((n) => Math.round(n * 10) / 10));
  }

  const picker = element("section", "route-picker", "");
  const heading = element("h2", "card-preview__heading",
    "Home page route: click where this place should be. Click away from the line to extend it.");
  const picture = svg("svg", { viewBox: `0 0 ${WIDTH} ${HEIGHT}`, class: "route-preview" });
  const note = element("p", "card-preview__note", "");
  const shorten = element("button", "route-picker__button", "Remove the last extension");
  shorten.type = "button";
  picker.append(heading, picture, note, shorten, changeInput);
  form.append(picker);

  const currentName = () => {
    if (isTrail) return field("title").value.trim();
    const adventure = field("trail");
    return field("name").value.trim() || (adventure.value ? adventure.selectedOptions[0].textContent : "");
  };

  function render() {
    const shown = field("is_published")?.checked && (!isTrail || field("on_route").checked);
    const path = [...keptPath(), ...(change.extend || [])];
    changeInput.value = JSON.stringify(change);
    shorten.hidden = !route.extensions.length || Boolean(change.shorten);

    const stops = others.map((stop) => ({ name: stop.name, ...project(stop.x, stop.y, path) }));
    if (shown && spot.value) {
      const [x, y] = spot.value.split(",").map(Number);
      stops.push({ name: currentName() || "This place", ...project(x, y, path), mine: true });
    }

    picture.replaceChildren(
      svg("image", { href: spot.dataset.routeImage, width: WIDTH, height: HEIGHT }),
      svg("polyline", { points: path.join(" "), class: "route-preview__line" }),
    );
    stops.sort((a, b) => a.along - b.along).forEach((stop, index) => {
      const kind = stop.mine ? " route-preview__mine" : "";
      picture.append(
        svg("circle", { cx: stop.x, cy: stop.y, r: stop.mine ? 18 : 12, class: `route-preview__dot${kind}` }),
        svg("text", {
          x: Math.min(Math.max(stop.x, 100), WIDTH - 100),
          y: index % 2 === 0 ? stop.y + 46 : stop.y - 28,
          class: `route-preview__name${kind}`,
        }, stop.name),
      );
    });
    if (!shown) note.textContent = "Not on the route.";
    else note.textContent = spot.value ? "Shown in orange. Save to keep it." : "Click the picture to place it.";
  }

  picture.addEventListener("click", (event) => {
    const { x, y } = new DOMPoint(event.clientX, event.clientY).matrixTransform(picture.getScreenCTM().inverse());
    if (x < 0 || x > WIDTH || y < 0 || y > HEIGHT) return;
    const path = keptPath();
    const nearest = project(x, y, path);
    delete change.extend; // a new click replaces an unsaved extension
    if (nearest.distance > SNAP) change.extend = snake(path[path.length - 1], x, y);
    const chosen = change.extend ? change.extend[change.extend.length - 1] : [nearest.x, nearest.y];
    spot.value = chosen.map((n) => n.toFixed(1)).join(",");
    if (isTrail) field("on_route").checked = true; // choosing a spot means "show it"
    render();
  });
  shorten.addEventListener("click", () => {
    change = { shorten: true }; // stops beyond the new end move back onto it
    render();
  });
  form.addEventListener("input", render);
  form.addEventListener("change", render);
  render();
});
