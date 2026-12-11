import { useApiList } from "../lib/useApi";

// The current illustration (trails.png) already has the route and the dots drawn
// into the picture. So by default we only lay invisible hotspots on top of those
// dots, to show the place name, date and a note on hover/tap.
// Set to true once the picture is swapped for a version WITHOUT the baked-in
// route: the line and dots are then drawn from the backend data.
const DRAW_ROUTE = false;

function formatVisit(date) {
  if (!date) return "";
  return new Date(date).toLocaleDateString("en-GB", { month: "short", year: "numeric" });
}

export default function Explore() {
  // Places the team has visited, in route order. Empty/failed request = plain picture.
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
        <div className="relative w-full max-w-5xl mx-auto flex justify-center">
          <div className="relative w-full">
            <img
              src="/images/trails.png"
              alt="Scenic trail map connecting Kisumu, Lake Victoria, and surrounding regions"
              className="w-full h-auto object-contain drop-shadow-xl"
            />

            {DRAW_ROUTE && visited.length > 1 && (
              <svg
                viewBox="0 0 100 100"
                preserveAspectRatio="none"
                className="pointer-events-none absolute inset-0 h-full w-full"
                aria-hidden="true"
              >
                <polyline
                  points={visited.map((v) => `${v.x},${v.y}`).join(" ")}
                  fill="none"
                  stroke="#22d3ee"
                  strokeWidth="4"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  vectorEffect="non-scaling-stroke"
                />
              </svg>
            )}

            {visited.map((place) => {
              const below = place.y < 30;
              const align =
                place.x < 18 ? "left-0" : place.x > 82 ? "right-0" : "left-1/2 -translate-x-1/2";
              return (
                <button
                  key={place.id}
                  type="button"
                  aria-label={place.name}
                  style={{ left: `${place.x}%`, top: `${place.y}%` }}
                  className="group absolute z-10 h-7 w-7 -translate-x-1/2 -translate-y-1/2 cursor-pointer rounded-full outline-none focus-visible:ring-2 focus-visible:ring-[#e75606]"
                >
                  <span
                    className={`absolute inset-0 rounded-full transition-colors ${
                      DRAW_ROUTE
                        ? "border-2 border-white bg-white"
                        : "group-hover:ring-2 group-hover:ring-white/90 group-focus-visible:ring-2 group-focus-visible:ring-white/90"
                    }`}
                  />
                  <span
                    role="tooltip"
                    className={`pointer-events-none absolute z-20 w-48 rounded-xl bg-[#332d1b] px-3 py-2 text-left text-xs text-white opacity-0 shadow-lg transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100 ${align} ${
                      below ? "top-full mt-2" : "bottom-full mb-2"
                    }`}
                  >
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
      </div>
    </section>
  );
}

