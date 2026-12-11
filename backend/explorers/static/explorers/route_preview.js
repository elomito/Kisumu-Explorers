/* Live preview of the home page route while a Trail or a visited place is edited.
 * The shape and spacing imitate Explore.jsx; keep them in step. */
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
  const others = JSON.parse(routeStops).filter((stop) => stop.id !== routeCurrent);
  const isTrail = Boolean(field("show_on_route"));

  const svg = (tag, attributes, text) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attributes).forEach(([key, value]) => node.setAttribute(key, value));
    if (text) node.textContent = text; // textContent, so typed HTML is never run
    return node;
  };

  let panel = form.querySelector(".card-preview");
  if (!panel) {
    panel = document.createElement("aside");
    panel.className = "card-preview";
    form.append(panel);
    document.body.classList.add("has-card-preview");
  }
  const heading = document.createElement("p");
  heading.className = "card-preview__note";
  heading.textContent = "Home page route";
  const picture = svg("svg", { viewBox: `0 0 ${WIDTH} ${HEIGHT}`, class: "route-preview" });
  const note = document.createElement("p");
  note.className = "card-preview__note";
  // At the top, so the route is visible without scrolling past the cards
  panel.prepend(heading, picture, note);

  function render() {
    const shown = field("is_published")?.checked && (!isTrail || field("show_on_route").checked);
    const current = {
      id: routeCurrent,
      name: field(isTrail ? "title" : "name")?.value.trim() || "This place",
      order: Number(field(isTrail ? "route_order" : "order")?.value) || 0,
    };
    const stops = (shown ? [...others, current] : others).sort(
      (a, b) => a.order - b.order || a.name.localeCompare(b.name),
    );

    picture.replaceChildren(
      svg("image", { href: routeImage, width: WIDTH, height: HEIGHT }),
      svg("polyline", { points: ROUTE.join(" "), class: "route-preview__line" }),
    );
    stops.forEach((stop, index) => {
      const [x, y] = pointOnRoute(stops.length > 1 ? index / (stops.length - 1) : 0);
      const mine = stop.id === routeCurrent;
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
    note.textContent = shown
      ? `Stop ${stops.findIndex((stop) => stop.id === routeCurrent) + 1} of ${stops.length} (orange).`
      : "Not on the route.";
  }

  form.addEventListener("input", render);
  form.addEventListener("change", render);
  render();
});
