import { useState, useEffect, useRef } from "react";
import {
  ArrowRight,
  Check,
  Shield,
  Search,
  X,
  SlidersHorizontal,
} from "lucide-react";
import { Button } from "./ui/button";
import { useApiList } from "../lib/useApi";

// "boat-riding" -> "Boat Riding"
function categoryLabel(slug) {
  return slug
    .split("-")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

/* Card */
function TrailCard({ trail, highlighted, onReserve }) {
  return (
    <article
      id={`trail-${trail.id}`}
      className={`group relative flex flex-col overflow-hidden rounded-2xl bg-white transition-all duration-300 cursor-pointer
        ${highlighted
          ? "ring-2 ring-[#332d1b] shadow-xl"
          : "shadow-sm hover:shadow-xl"
        }`}
    >
      {/* Image */}
      <div className="relative h-56 sm:h-64 overflow-hidden">
        {trail.image ? (
          <img
            src={trail.thumbnail ?? trail.image}
            alt={trail.title}
            className="h-full w-full object-cover transition-transform duration-700 group-hover:scale-105"
          />
        ) : (
          <div className="h-full w-full bg-gradient-to-br from-[#d9e6df] via-[#b7d1c2] to-[#8cb5f5]" />
        )}

        {/* gradient overlay */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-black/10 to-transparent" />

        {/* title over image */}
        <div className="absolute bottom-0 left-0 right-0 p-4">
          <h2 className="text-xl font-extrabold text-white leading-tight drop-shadow-sm">
            {trail.title}
          </h2>
        </div>

        {/* hover CTA overlay */}
        <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300 bg-black/30">
          <button
            onClick={() => onReserve(trail)}
            className="flex items-center gap-2 rounded-full bg-white px-6 py-2.5 text-sm font-semibold text-[#332d1b] shadow-lg hover:bg-[#f5f1e8] transition-colors"
          >
            Reserve <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* ── Body ── */}
      <div className="flex flex-col flex-1 p-4 gap-3">
        {/* highlights */}
        <div className="flex flex-wrap content-start gap-1.5 flex-1">
          {trail.highlights.map((h, i) => (
            <span
              key={i}
              className="text-[10px] font-medium text-[#635e4e] bg-[#f5f1e8] border border-[#e2d9cb] px-2 py-0.5 rounded-full"
            >
              ✓ {h}
            </span>
          ))}
        </div>

        {/* footer: price + button */}
        <div className="flex items-center justify-between pt-3 border-t border-[#e2d9cb]">
          <div>
            <p className="text-[10px] text-[#9e9685]">From</p>
            <p className="text-lg font-black text-[#332d1b] leading-none">
              {trail.price}
            </p>
            <p className="text-[10px] text-[#9e9685]">{trail.priceLabel}</p>
          </div>
          <button
            onClick={() => onReserve(trail)}
            className="rounded-full bg-[#332d1b] hover:bg-[#242013] text-white px-4 py-2 text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-sm"
          >
            Reserve <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </article>
  );
}

/* Page */
export default function DiscoverPage({ initialTrailId, onOpenContact }) {
  const { data, loading, error } = useApiList("/trails/");
  // The slug is the stable id used for deep links from the home page
  const trails = data.map((trail) => ({ ...trail, id: trail.slug }));
  const categories = [
    { id: "all", label: "All" },
    ...[...new Set(trails.map((trail) => trail.category))].map((id) => ({
      id,
      label: categoryLabel(id),
    })),
  ];
  const [selectedCategory, setSelectedCategory] = useState("all");
  const [search, setSearch] = useState("");
  const [bookedTrail, setBookedTrail] = useState(null);
  const [highlightedId, setHighlightedId] = useState(null);
  const bannerRef = useRef(null);

  useEffect(() => {
    if (initialTrailId) {
      setHighlightedId(initialTrailId);
      setSelectedCategory("all");
      const timer = setTimeout(() => {
        const el = document.getElementById(`trail-${initialTrailId}`);
        if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
      }, 150);
      return () => clearTimeout(timer);
    }
  }, [initialTrailId, trails.length]);

  const filtered = trails.filter((t) => {
    const matchCat =
      selectedCategory === "all" || t.category === selectedCategory;
    const matchSearch =
      t.title.toLowerCase().includes(search.toLowerCase()) ||
      t.location.toLowerCase().includes(search.toLowerCase()) ||
      t.subtitle.toLowerCase().includes(search.toLowerCase());
    return matchCat && matchSearch;
  });

  const handleReserve = (trail) => {
    setBookedTrail(trail.title);
    setHighlightedId(null);
    bannerRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  return (
    <div
      id="discover"
      className="w-full min-h-screen bg-[#f5f1e8] text-[#262216]"
    >
      {/* Hero banner */}
      <div
        className="relative w-full overflow-hidden"
        style={{ minHeight: "320px" }}
      >
        <img
          src="/images/kajulu-falls.jpg"
          alt="Kisumu landscape"
          className="absolute inset-0 w-full h-full object-cover"
          onError={(e) => { e.target.style.display = "none"; }}
        />
        <div className="absolute inset-0 bg-gradient-to-b from-[#332d1b]/70 via-[#332d1b]/50 to-[#f5f1e8]" />
        <div className="relative z-10 flex flex-col items-start justify-end h-full px-5 pb-10 pt-32 sm:px-10 md:px-16 lg:px-24 max-w-6xl mx-auto">
          <p className="text-xs font-semibold uppercase tracking-widest text-white/70 mb-2">
            Kisumu Explorers
          </p>
          <h1 className="text-4xl sm:text-5xl lg:text-[56px] font-extrabold leading-tight tracking-tight text-white mb-3 drop-shadow-md">
            Upcoming Adventures
          </h1>
          <p className="max-w-lg text-sm sm:text-base text-white/85 leading-relaxed">
            Handpicked expeditions around Kisumu, from sunrise
            hikes and lake cruises to sky cycling and overnight camping escapes.
          </p>
        </div>
      </div>

      {/* Filter bar (sticky) */}
      <div className="sticky top-16 md:top-20 z-30 bg-[#f5f1e8]/95 backdrop-blur-md border-b border-[#d6ccb9] shadow-sm">
        <div className="mx-auto max-w-6xl px-5 sm:px-10 md:px-16 lg:px-24 py-3 flex flex-col sm:flex-row items-start sm:items-center gap-3">
          {/* search */}
          <div className="flex h-10 items-center gap-2 rounded-full bg-white border border-[#d6ccb9] px-3.5 shadow-sm w-full sm:w-auto sm:min-w-[220px]">
            <Search className="h-4 w-4 shrink-0 text-[#9e9685]" strokeWidth={2} />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search adventures…"
              className="bg-transparent flex-1 text-xs text-[#332d1b] placeholder:text-[#9e9685] outline-none"
            />
            {search && (
              <button onClick={() => setSearch("")} className="text-[#9e9685] hover:text-[#332d1b]">
                <X className="h-3.5 w-3.5" />
              </button>
            )}
          </div>

          {/* divider */}
          <div className="hidden sm:block h-6 w-px bg-[#d6ccb9]" />

          {/* category pills */}
          <div className="flex items-center gap-2 overflow-x-auto pb-0.5 sm:pb-0 no-scrollbar">
            {categories.map((cat) => (
              <button
                key={cat.id}
                onClick={() => setSelectedCategory(cat.id)}
                className={`whitespace-nowrap px-4 py-1.5 rounded-full text-xs font-medium transition-all cursor-pointer ${
                  selectedCategory === cat.id
                    ? "bg-[#332d1b] text-white shadow-sm"
                    : "bg-white text-[#635e4e] border border-[#d6ccb9] hover:border-[#332d1b] hover:text-[#332d1b]"
                }`}
              >
                {cat.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="mx-auto max-w-6xl px-5 sm:px-10 md:px-16 lg:px-24 py-10">

        {/* Booking confirmation banner */}
        <div ref={bannerRef} />
        {bookedTrail && (
          <div className="mb-8 p-6 flex flex-col sm:flex-row items-center gap-4 bg-[#eae3d5] border border-[#d6ccb9] rounded-2xl animate-in slide-in-from-top-4 duration-300">
            <div className="w-12 h-12 shrink-0 rounded-full bg-[#332d1b]/10 text-[#332d1b] flex items-center justify-center">
              <Check className="w-6 h-6 stroke-[2.5]" />
            </div>
            <div className="flex-1 text-center sm:text-left">
              <h3 className="text-base font-bold text-[#332d1b]">Reservation Started!</h3>
              <p className="text-sm text-[#635e4e]">
                You selected <strong className="text-[#332d1b]">{bookedTrail}</strong>. Our team will reach out shortly with details.
              </p>
            </div>
            <div className="flex gap-2 shrink-0">
              <button
                onClick={() => setBookedTrail(null)}
                className="rounded-full border border-[#332d1b] text-[#332d1b] px-4 py-2 text-xs font-semibold hover:bg-[#332d1b] hover:text-white transition-colors"
              >
                View More
              </button>
              <button
                onClick={() => onOpenContact?.()}
                className="rounded-full bg-[#332d1b] text-white px-4 py-2 text-xs font-semibold hover:bg-[#242013] transition-colors"
              >
                Contact Us
              </button>
            </div>
          </div>
        )}

        {/* Result count on mobile */}
        <p className="lg:hidden text-xs text-[#9e9685] mb-5">
          {filtered.length} adventure{filtered.length !== 1 ? "s" : ""} found
        </p>

        {/* Card grid */}
        {loading ? (
          <p className="py-20 text-center text-sm text-[#635e4e] animate-pulse">
            Loading adventures...
          </p>
        ) : error ? (
          <p className="py-20 text-center text-sm text-[#635e4e]">
            We couldn't load the adventures. Please refresh the page.
          </p>
        ) : filtered.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {filtered.map((trail) => (
              <TrailCard
                key={trail.id}
                trail={trail}
                highlighted={highlightedId === trail.id}
                onReserve={handleReserve}
              />
            ))}
          </div>
        ) : (
          <div className="rounded-2xl bg-[#eae3d5]/40 border border-[#d6ccb9] px-6 py-20 text-center">
            <Search className="mx-auto mb-3 h-8 w-8 text-[#9e9685]" />
            <h3 className="font-semibold text-[#332d1b]">No adventures found</h3>
            <p className="mt-2 text-sm text-[#635e4e]">
              Try a different search or category.
            </p>
            <button
              onClick={() => { setSearch(""); setSelectedCategory("all"); }}
              className="mt-4 rounded-full border border-[#332d1b] text-[#332d1b] px-6 py-2 text-xs font-semibold hover:bg-[#332d1b] hover:text-white transition-colors"
            >
              Clear filters
            </button>
          </div>
        )}

        {/* Trust strip */}
        <div className="mt-12 flex flex-wrap items-center justify-center gap-6 py-6 border-t border-[#d6ccb9] text-xs text-[#9e9685]">
          <span className="flex items-center gap-2">
            <Shield className="w-4 h-4 text-[#635e4e]" />
            Experienced local guides on every trip
          </span>
          <span className="hidden sm:block w-px h-4 bg-[#d6ccb9]" />
          <span className="flex items-center gap-2">
            <Check className="w-4 h-4 text-[#635e4e]" />
            Free cancellation up to 48 hrs before
          </span>
        </div>
      </div>
    </div>
  );
}
