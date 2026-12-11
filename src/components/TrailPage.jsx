import { useCallback, useEffect, useState } from "react";
import { ArrowLeft, CheckCircle2, MapPin } from "lucide-react";
import { Button } from "./ui/button";
import { getJSON, postJSON } from "../lib/api";

const INPUT =
  "w-full px-4 py-2.5 rounded-xl bg-white border border-[#d6ccb9] text-sm text-[#332d1b] focus:outline-none focus:border-[#332d1b]";

const EMPTY_FORM = { departure: "", name: "", email: "", phone: "", seats: 1, message: "", website: "" };

function formatDate({ date, startTime }) {
  const day = new Date(`${date}T00:00:00`).toLocaleDateString("en-GB", {
    weekday: "short",
    day: "numeric",
    month: "long",
    year: "numeric",
  });
  return startTime ? `${day}, ${startTime}` : day;
}

/** Turn the backend's field errors into one readable line. */
function errorText(error) {
  if (error.status === 429) return "You've sent a few requests already. Please try again in a while.";
  const first = Object.values(error.details ?? {}).flat()[0];
  return first ?? "Something went wrong. Please try again.";
}

function Field({ label, children }) {
  return (
    <label className="block">
      <span className="block text-xs font-semibold text-[#332d1b] mb-1.5">{label}</span>
      {children}
    </label>
  );
}

function BookingForm({ departures, onBooked }) {
  const [form, setForm] = useState(EMPTY_FORM);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [booked, setBooked] = useState(false);

  const set = (name) => (event) => setForm({ ...form, [name]: event.target.value });
  const chosen = departures.find((departure) => String(departure.id) === form.departure);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setSending(true);
    setError("");
    try {
      await postJSON("/bookings/", form);
      setBooked(true);
    } catch (err) {
      setError(errorText(err));
    } finally {
      setSending(false);
      onBooked(); // seat numbers may have changed either way
    }
  };

  if (booked) {
    return (
      <div className="py-6 text-center space-y-3">
        <CheckCircle2 className="w-10 h-10 mx-auto" />
        <h3 className="text-lg font-bold text-[#332d1b]">Booking request received</h3>
        <p className="text-sm text-[#635e4e]">
          Our team will contact you to confirm. No payment has been taken.
        </p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <fieldset className="space-y-2">
        <legend className="text-xs font-semibold text-[#332d1b] mb-1.5">Choose a date</legend>
        {departures.map((departure) => (
          <label
            key={departure.id}
            className="flex items-center justify-between gap-3 rounded-xl border border-[#d6ccb9] bg-white px-4 py-2.5 text-sm cursor-pointer has-checked:border-[#332d1b] has-disabled:opacity-50"
          >
            <span className="flex items-center gap-2">
              <input
                type="radio"
                name="departure"
                required
                value={departure.id}
                checked={form.departure === String(departure.id)}
                disabled={!departure.seatsLeft}
                onChange={set("departure")}
              />
              {formatDate(departure)}
            </span>
            <span className="text-xs text-[#635e4e]">
              {departure.seatsLeft ? `${departure.seatsLeft} seats left` : "Full"}
            </span>
          </label>
        ))}
      </fieldset>

      <Field label="Full name">
        <input required value={form.name} onChange={set("name")} className={INPUT} />
      </Field>
      <Field label="Email">
        <input type="email" required value={form.email} onChange={set("email")} className={INPUT} />
      </Field>
      <Field label="Phone">
        <input type="tel" required placeholder="0712 345 678" value={form.phone} onChange={set("phone")} className={INPUT} />
      </Field>
      <Field label="Number of people">
        <input
          type="number"
          required
          min={1}
          max={chosen?.seatsLeft}
          value={form.seats}
          onChange={set("seats")}
          className={INPUT}
        />
      </Field>
      <Field label="Anything we should know? (optional)">
        <textarea rows={2} maxLength={1000} value={form.message} onChange={set("message")} className={`${INPUT} resize-none`} />
      </Field>

      {/* Honeypot: hidden from people, bots tend to fill it in */}
      <input
        type="text"
        name="website"
        tabIndex={-1}
        autoComplete="off"
        aria-hidden="true"
        value={form.website}
        onChange={set("website")}
        className="absolute -left-[9999px] h-0 w-0 opacity-0"
      />

      {error && <p role="alert" className="text-xs text-red-700">{error}</p>}

      <Button type="submit" disabled={sending} className="w-full rounded-full bg-[#332d1b] hover:bg-[#242013] text-white">
        {sending ? "Sending..." : "Request booking"}
      </Button>
      <p className="text-center text-xs text-[#9e9685]">No payment now. We confirm by email or phone.</p>
    </form>
  );
}

/** One adventure, with the form to book it. Give it key={slug} so each starts fresh. */
export default function TrailPage({ slug, onBack, onAsk }) {
  const [trail, setTrail] = useState(null);
  const [failed, setFailed] = useState(false);

  const load = useCallback(() => {
    getJSON(`/trails/${encodeURIComponent(slug)}/`).then(setTrail, () => setFailed(true));
  }, [slug]);
  useEffect(load, [load]);

  if (!trail) {
    return (
      <div className="min-h-screen px-6 pt-32 text-center text-sm text-[#635e4e]">
        {failed ? "We couldn't load this adventure." : "Loading..."}
        <div className="mt-4">
          <button onClick={onBack} className="underline cursor-pointer">See all adventures</button>
        </div>
      </div>
    );
  }

  const facts = [
    ["Duration", trail.duration],
    ["Difficulty", trail.difficulty],
    ["Elevation", trail.elevation],
    ["Group size", trail.groupSize],
  ].filter(([, value]) => value);

  return (
    <div data-nav-bg="light" className="mx-auto max-w-6xl px-5 pt-28 md:pt-32 pb-16 sm:px-10">
      <button onClick={onBack} className="mb-5 flex items-center gap-2 text-sm text-[#635e4e] hover:text-[#332d1b] cursor-pointer">
        <ArrowLeft className="w-4 h-4" /> All adventures
      </button>

      {trail.image && (
        <img src={trail.image} alt={trail.title} className="h-64 sm:h-96 w-full rounded-3xl object-cover" />
      )}

      <div className="mt-8 grid gap-10 lg:grid-cols-[1fr_380px] items-start">
        <div className="space-y-5">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-[#635e4e]">{trail.categoryName}</p>
            <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-[#332d1b]">{trail.title}</h1>
            {trail.location && (
              <p className="mt-2 flex items-center gap-1.5 text-sm text-[#635e4e]">
                <MapPin className="w-4 h-4" /> {trail.location}
              </p>
            )}
          </div>

          <p className="leading-relaxed text-[#635e4e] whitespace-pre-line">{trail.description}</p>

          <dl className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {facts.map(([label, value]) => (
              <div key={label}>
                <dt className="text-xs text-[#9e9685]">{label}</dt>
                <dd className="text-sm font-semibold text-[#332d1b]">{value}</dd>
              </div>
            ))}
          </dl>

          <ul className="flex flex-wrap gap-2">
            {trail.highlights.map((highlight) => (
              <li key={highlight} className="rounded-full border border-[#d6ccb9] bg-[#eae3d5] px-3 py-1 text-xs text-[#635e4e]">
                ✓ {highlight}
              </li>
            ))}
          </ul>
        </div>

        <aside className="rounded-3xl border border-[#d6ccb9] bg-[#eae3d5]/60 p-6">
          <h2 className="text-xl font-extrabold text-[#332d1b]">Book this adventure</h2>
          {trail.price && (
            <p className="mt-1 mb-4 text-sm text-[#635e4e]">
              <strong className="text-lg text-[#332d1b]">{trail.price}</strong> {trail.priceLabel}
            </p>
          )}
          {trail.departures.length ? (
            <BookingForm departures={trail.departures} onBooked={load} />
          ) : (
            <div className="mt-3 space-y-3 text-sm text-[#635e4e]">
              <p>No dates are open yet.</p>
              <Button
                onClick={() => onAsk({ slug: trail.slug, title: trail.title })}
                className="rounded-full bg-[#332d1b] hover:bg-[#242013] text-white"
              >
                Ask us about dates
              </Button>
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}
