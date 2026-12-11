/* Pick a spot on the home page route by clicking the picture, with a live preview.
 * The shape imitates Explore.jsx; keep them in step. */
document.addEventListener("DOMContentLoaded", () => {
  const input = document.querySelector("input[data-route-stops]");
  if (!input) return;

  const WIDTH = 1217;
  const HEIGHT = 621;
  const ROUTE = [
    [250, 510], [233, 468], [250, 465], [368, 472], [398, 428], [430, 413],
    [466, 422], [472, 452], [490, 455], [502, 430], [535, 426], [538, 408],
    [495, 375], [491, 352], [505, 338], [553, 362], [590, 332], [598, 288],
    [622, 272], [678, 262], [694, 283], [710, 298], [718, 326], [740, 342],
    [724, 368], [735, 385], [765, 377], [783, 345], [774, 325], [797, 321],
    [798, 343], [828, 332], [826, 303], [838, 287], [875, 268], [897, 266],
    [912, 287], [933, 293], [952, 284], [960, 260], [975, 253], [990, 264],
    [975, 284], [990, 322], [1008, 314], [997, 301], [1013, 298], [1030, 315],
    [1046, 287],
  ];
  const SEGMENTS = ROUTE.slice(1).map(([x, y], i) => {
    const [fromX, fromY] = ROUTE[i];
    return { fromX, fromY, x, y, length: Math.hypot(x - fromX, y - fromY) };
  });
  const LENGTH = SEGMENTS.reduce((sum, segment) => sum + segment.length, 0);

  function pointOnRoute(fraction) {
    let remaining = fraction * LENGTH;
    let segment = SEGMENTS[0];
    for (segment of SEGMENTS) {
      if (remaining <= segment.length) break;
      remaining -= segment.length;
    }
    const part = Math.min(remaining / segment.length, 1);
    return [
      segment.fromX + (segment.x - segment.fromX) * part,
      segment.fromY + (segment.y - segment.fromY) * part,
    ];
  }

  const form = input.closest("form");
  const field = (name) => form.querySelector(`[name="${name}"]`);
  const { routeStops, routeCurrent, routeImage } = input.dataset;
  const others = JSON.parse(routeStops).filter((stop) => String(stop.id) !== routeCurrent);
  const isTrail = Boolean(field("on_route")); // the Trail page, not Places we've been

  const svg = (tag, attributes, text) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attributes).forEach(([key, value]) => node.setAttribute(key, value));
    if (text) node.textContent = text; // textContent, so typed HTML is never run
    return node;
  };

  /** How far along the route (0 to 1) is the point closest to x, y. */
  function nearestFraction(x, y) {
    let best = { distance: Infinity, along: 0 };
    let travelled = 0;
    for (const segment of SEGMENTS) {
      const dx = segment.x - segment.fromX;
      const dy = segment.y - segment.fromY;
      const part = Math.min(Math.max(((x - segment.fromX) * dx + (y - segment.fromY) * dy) / segment.length ** 2, 0), 1);
      const distance = Math.hypot(segment.fromX + dx * part - x, segment.fromY + dy * part - y);
      if (distance < best.distance) best = { distance, along: travelled + part * segment.length };
      travelled += segment.length;
    }
    return best.along / LENGTH;
  }

  const picker = document.createElement("section");
  picker.className = "route-picker";
  const heading = document.createElement("h2");
  heading.className = "card-preview__heading";
  heading.textContent = "Home page route: click where this place should be";
  const picture = svg("svg", { viewBox: `0 0 ${WIDTH} ${HEIGHT}`, class: "route-preview" });
  const position = field(isTrail ? "route_position" : "position");
  const note = document.createElement("p");
  note.className = "card-preview__note";
  picker.append(heading, picture, note);
  form.append(picker);

  picture.addEventListener("click", (event) => {
    const point = new DOMPoint(event.clientX, event.clientY).matrixTransform(picture.getScreenCTM().inverse());
    position.value = (nearestFraction(point.x, point.y) * 100).toFixed(1);
    if (isTrail) field("on_route").checked = true; // choosing a spot means "show it"
    render();
  });

  function currentName() {
    if (isTrail) return field("title").value.trim();
    const adventure = field("trail");
    return field("name").value.trim() || (adventure.value ? adventure.selectedOptions[0].textContent : "");
  }

  function render() {
    const shown = field("is_published")?.checked && (!isTrail || field("on_route").checked);
    const placed = position.value !== "";
    const current = { id: routeCurrent, name: currentName() || "This place", position: Number(position.value) };
    const stops = (shown && placed ? [...others, current] : others).sort((a, b) => a.position - b.position);

    picture.replaceChildren(
      svg("image", { href: routeImage, width: WIDTH, height: HEIGHT }),
      svg("polyline", { points: ROUTE.join(" "), class: "route-preview__line" }),
    );
    stops.forEach((stop, index) => {
      const [x, y] = pointOnRoute(stop.position / 100);
      const mine = stop === current;
      const kind = mine ? " route-preview__mine" : "";
      picture.append(
        svg("circle", { cx: x, cy: y, r: mine ? 18 : 12, class: `route-preview__dot${kind}` }),
        svg("text", {
          x: Math.min(Math.max(x, 100), WIDTH - 100),
          y: index % 2 === 0 ? y + 46 : y - 28,
          class: `route-preview__name${kind}`,
        }, stop.name),
      );
    });
    if (!shown) note.textContent = "Not on the route.";
    else note.textContent = placed ? "Shown in orange. Save to keep it." : "Click the picture to place it.";
  }

  form.addEventListener("input", render);
  form.addEventListener("change", render);
  render();
});
