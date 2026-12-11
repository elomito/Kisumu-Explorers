import { useApiList } from "../lib/useApi";

// Size of the background picture, which the route coordinates below refer to
const WIDTH = 1217;
const HEIGHT = 621;

// The shape of the snake, from the first stop to the last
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
const ROUTE_LENGTH = SEGMENTS.reduce((sum, segment) => sum + segment.length, 0);

/** The point a fraction (0 to 1) of the way along the route, in % of the picture. */
function pointOnRoute(fraction) {
  let remaining = fraction * ROUTE_LENGTH;
  let segment = SEGMENTS[0];
  for (segment of SEGMENTS) {
    if (remaining <= segment.length) break;
    remaining -= segment.length;
  }
  const part = Math.min(remaining / segment.length, 1);
  return {
    x: ((segment.fromX + (segment.x - segment.fromX) * part) / WIDTH) * 100,
    y: ((segment.fromY + (segment.y - segment.fromY) * part) / HEIGHT) * 100,
  };
}

function formatVisit(date) {
  if (!date) return "";
  return new Date(date).toLocaleDateString("en-GB", { month: "short", year: "numeric" });
}

export default function Explore() {
  // Places the team has visited, in route order. Empty/failed request = line only.
  const { data: visited } = useApiList("/visited/");

  return (
    <section
      id="explore"
      className="relative overflow-hidden bg-[#f5f1e8] px-6 pt-12 pb-20 sm:px-10 lg:px-12 text-[#262216]"
    >
      <div className="mx-auto max-w-6xl">
        {/* Heading and introduction */}
        <div className="max-w-xl mb-10">
          <h2 className="text-4xl sm:text-5xl lg:text-[56px] font-extrabold leading-[1.02] tracking-tight text-[#332d1b]">
            Go places
            <br />
            with us, have
            <br />
            the best
          </h2>

          <p className="mt-6 max-w-[420px] text-sm sm:text-base leading-relaxed text-[#635e4e]">
            Fresh air, new places, good people. You don't need to be an expert adventurer or have everything figured out. Just bring your curiosity. We'll take it from there.
          </p>
        </div>

        {/* Landscape composition */}
        <div className="relative w-full max-w-5xl mx-auto">
          <img
            src="/images/trails-background.png"
            alt="Landscape around Kisumu with a route through the places we have visited"
            className="w-full h-auto drop-shadow-xl"
          />

          <svg
            viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
            className="pointer-events-none absolute inset-0 h-full w-full"
            aria-hidden="true"
          >
            <polyline
              points={ROUTE.map((point) => point.join(",")).join(" ")}
              fill="none"
              stroke="#22e3f0"
              strokeWidth="6"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>

          {visited.map((place, index) => {
            // Spread the stops evenly, so any number of places fits the route
            const { x, y } = pointOnRoute(visited.length > 1 ? index / (visited.length - 1) : 0);
            // Neighbouring names alternate above and below to avoid overlapping
            const nameBelow = index % 2 === 0;
            const cardBelow = y < 50;
            const align = x < 25 ? "left-0" : x > 75 ? "right-0" : "left-1/2 -translate-x-1/2";

            return (
              <button
                key={place.id}
                type="button"
                aria-label={place.name}
                style={{ left: `${x}%`, top: `${y}%` }}
                className="group absolute z-10 h-3.5 w-3.5 -translate-x-1/2 -translate-y-1/2 cursor-pointer rounded-full bg-white shadow outline-none hover:z-20 focus:z-20 focus-visible:ring-2 focus-visible:ring-[#e75606] sm:h-5 sm:w-5"
              >
                <span
                  className={`absolute left-1/2 hidden -translate-x-1/2 whitespace-nowrap text-[11px] font-medium text-white [text-shadow:0_1px_4px_rgba(0,0,0,0.9)] md:block ${
                    nameBelow ? "top-full mt-1" : "bottom-full mb-1"
                  }`}
                >
                  {place.name}
                </span>
                <span
                  role="tooltip"
                  className={`pointer-events-none absolute z-20 w-48 rounded-xl bg-[#332d1b] px-3 py-2 text-left text-xs text-white opacity-0 shadow-lg transition-opacity group-hover:opacity-100 group-focus:opacity-100 ${align} ${
                    cardBelow ? "top-full mt-6" : "bottom-full mb-6"
                  }`}
                >
                  {place.photo && (
                    <img src={place.photo} alt="" className="mb-2 h-24 w-full rounded-lg object-cover" />
                  )}
                  <span className="block font-bold">{place.name}</span>
                  {place.date_visited && (
                    <span className="block text-white/70">
                      Visited {formatVisit(place.date_visited)}
                    </span>
                  )}
                  {place.description && (
                    <span className="mt-1 block text-white/90">{place.description}</span>
                  )}
                </span>
              </button>
            );
          })}
        </div>
      </div>
    </section>
  );
}
