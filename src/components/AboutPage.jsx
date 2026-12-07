import { ArrowRight, MapPin, DoorOpen, Users } from "lucide-react";
import { Button } from "./ui/button";

export default function AboutPage({ onOpenExplore }) {
  const scrollToStory = (event) => {
    event.preventDefault();
    document
      .getElementById("world-built")
      ?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <div className="bg-[#f5f1e8] text-[#262216] min-h-screen">
      {/* 1. Hero Section */}
      <section
        data-nav-bg="dark"
        className="relative min-h-[600px] sm:min-h-[660px] md:min-h-[720px] w-full flex flex-col justify-between overflow-hidden pt-28 md:pt-36 pb-20 sm:pb-24 px-6 sm:px-10 lg:px-12 bg-[#1c180f]"
      >
        {/* Background photo */}
        <div className="absolute inset-0 z-0 overflow-hidden">
          <img
            src="/images/about-hero.png"
            alt="Explorers group at Kit Mikayi rock"
            referrerPolicy="no-referrer"
            className="w-full h-full object-cover object-[center_20%] brightness-90"
          />
          <div className="pointer-events-none absolute inset-0 bg-gradient-to-r from-black/80 via-black/45 to-black/15" />
          <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-black/75 via-transparent to-black/30" />
        </div>

        {/* Content */}
        <div className="relative z-20 max-w-6xl mx-auto w-full my-auto py-10 md:py-16">
          <div className="max-w-xl text-left space-y-5">
            <h1
              className="text-4xl sm:text-6xl md:text-[68px] font-extrabold text-white tracking-tight leading-[1.05] [text-wrap:balance]"
              style={{
                textShadow:
                  "0 4px 20px rgba(0, 0, 0, 0.5), 0 2px 6px rgba(0, 0, 0, 0.7)",
              }}
            >
              About Us
            </h1>

            <p
              className="text-base sm:text-lg text-white/95 font-normal max-w-lg leading-relaxed"
              style={{ textShadow: "0 2px 8px rgba(0, 0, 0, 0.6)" }}
            >
              We&apos;re a community of curious people finding peace in the
              outdoors. From fresh air walks to making memories, and stories
              worth sharing.
            </p>

            <div className="pt-3">
              <a
                href="#world-built"
                onClick={scrollToStory}
                className="inline-flex items-center gap-2.5 px-7 py-3.5 rounded-full bg-white text-[#332d1b] font-semibold text-sm shadow-lg hover:bg-[#f5f1e8] active:scale-[0.98] transition-all duration-200 cursor-pointer whitespace-nowrap focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-300"
              >
                <span>Tell me more</span>
                <ArrowRight className="w-4 h-4 stroke-[2.5]" />
              </a>
            </div>
          </div>
        </div>

        <div className="relative z-20" />
      </section>

      {/* Torn paper transition into #f5f1e8 */}
      <div
        data-nav-bg="light"
        className="pointer-events-none relative z-30 -mt-[7.5vw] w-full leading-[0]"
      >
        <img
          src="/images/torn-edge-beige.svg"
          alt=""
          aria-hidden="true"
          draggable="false"
          className="block h-auto w-full select-none"
        />
        <div className="h-6 w-full bg-gradient-to-b from-[#f5f3e8] to-[#f5f1e8] -mt-px" />
      </div>

      {/* 2. A world built for curious explorers */}
      <section
        id="world-built"
        data-nav-bg="light"
        className="relative px-6 pt-10 pb-16 sm:px-10 lg:px-12 lg:py-20 max-w-6xl mx-auto scroll-mt-24"
      >
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-14 items-center">
          {/* Left Column */}
          <div className="lg:col-span-6 space-y-6 max-w-xl">
            <h2 className="text-3xl sm:text-4xl lg:text-[44px] font-extrabold leading-[1.08] tracking-tight text-[#332d1b] [text-wrap:balance]">
              A world built for
              <br />
              curious explorers.
            </h2>

            <div className="space-y-2.5">
              <h3 className="text-base sm:text-lg font-bold text-[#332d1b]">
                The world is much bigger outside
              </h3>
              <p className="text-[15px] sm:text-base leading-[1.7] text-[#635e4e]">
                A lot of us find ourselves indoors, stuck behind screens and
                trapped inside our routine. We believe that stepping outdoors
                and into nature brings a sense of wonder, connection with
                others, and joy in real life.
              </p>
            </div>

            <p className="text-[15px] sm:text-base leading-[1.7] text-[#635e4e]">
              Started in Kisumu and fed by curiosity, we make space for
              everyone to step into nature and enjoy the scenery. No need to
              be an expert. Just bring yourself.
            </p>
          </div>

          {/* Right Column: Cascading photos organized to match portrait + landscape aspect ratios */}
          <div className="lg:col-span-6 w-full max-w-[480px] mx-auto lg:ml-auto lg:mr-0">
            <div className="relative pb-24 sm:pb-28">
              {/* Top portrait photo */}
              <div className="ml-auto w-[66%] sm:w-[62%] aspect-[3/4] rounded-2xl overflow-hidden border-[3px] border-white shadow-lg bg-[#e2dcd0]">
                <img
                  src="/images/about-curious-top.png"
                  alt="Friends hiking under green trees"
                  referrerPolicy="no-referrer"
                  className="w-full h-full object-cover object-top"
                />
              </div>

              {/* Bottom overlapping landscape photo */}
              <div className="absolute left-0 bottom-0 z-20 w-[62%] sm:w-[58%] aspect-[4/3] rounded-2xl overflow-hidden border-[3px] border-[#f5f1e8] shadow-xl bg-[#e2dcd0]">
                <img
                  src="/images/about-curious-bottom.png"
                  alt="Hikers overlooking landscape summit"
                  referrerPolicy="no-referrer"
                  className="w-full h-full object-cover object-center"
                />
              </div>
            </div>
          </div>
        </div>

        {/* 3 Features row at bottom of section */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 lg:gap-10 pt-14 mt-14 border-t border-[#d8cfbe]">
          {/* Feature 1 */}
          <div className="flex flex-col items-start space-y-3">
            <div className="w-11 h-11 rounded-xl bg-[#fbece1] text-[#e75606] flex items-center justify-center">
              <MapPin className="w-5 h-5 stroke-[2]" />
            </div>
            <h4 className="text-base sm:text-lg font-bold text-[#332d1b]">
              Rooted in Kisumu
            </h4>
            <p className="text-sm text-[#635e4e] leading-relaxed">
              Born and inspired by Lake Victoria and its surrounding rocky
              hills.
            </p>
          </div>

          {/* Feature 2 */}
          <div className="flex flex-col items-start space-y-3">
            <div className="w-11 h-11 rounded-xl bg-[#fbece1] text-[#e75606] flex items-center justify-center">
              <DoorOpen className="w-5 h-5 stroke-[2]" />
            </div>
            <h4 className="text-base sm:text-lg font-bold text-[#332d1b]">
              Open to everyone
            </h4>
            <p className="text-sm text-[#635e4e] leading-relaxed">
              No experience needed, just curiosity and a pair of walking shoes.
            </p>
          </div>

          {/* Feature 3 */}
          <div className="flex flex-col items-start space-y-3">
            <div className="w-11 h-11 rounded-xl bg-[#fbece1] text-[#e75606] flex items-center justify-center">
              <Users className="w-5 h-5 stroke-[2]" />
            </div>
            <h4 className="text-base sm:text-lg font-bold text-[#332d1b]">
              Better together
            </h4>
            <p className="text-sm text-[#635e4e] leading-relaxed">
              New friends made on every trail, shared smiles and memories.
            </p>
          </div>
        </div>
      </section>

      {/* 3. More than a day out */}
      <section
        data-nav-bg="light"
        className="px-6 py-16 lg:py-20 sm:px-10 lg:px-12 max-w-6xl mx-auto border-t border-[#d8cfbe]/70"
      >
        <div className="mb-10 max-w-xl text-left space-y-3">
          <h2 className="text-3xl sm:text-4xl lg:text-[44px] font-extrabold text-[#332d1b] tracking-tight leading-[1.08] [text-wrap:balance]">
            More than a day out.
          </h2>
          <p className="text-[15px] sm:text-base text-[#635e4e] leading-relaxed">
            It&apos;s not about going the farthest. It&apos;s about coming back
            with stories.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 lg:gap-7 items-stretch">
          {/* Card 1 */}
          <div className="rounded-2xl bg-[#ede7dc]/80 border border-[#dcd2c0] p-7 sm:p-8 flex flex-col justify-start space-y-3">
            <h3 className="text-lg font-bold text-[#332d1b] leading-snug">
              Places with something special.
            </h3>
            <p className="text-sm text-[#635e4e] leading-relaxed">
              From quiet lakeside trails to dramatic rock summits, every trail
              is hand-picked for beauty, not just for endurance.
            </p>
          </div>

          {/* Card 2 */}
          <div className="rounded-2xl bg-[#ede7dc]/80 border border-[#dcd2c0] p-7 sm:p-8 flex flex-col justify-start space-y-3">
            <h3 className="text-lg font-bold text-[#332d1b] leading-snug">
              Your pace. Your kind of escape.
            </h3>
            <p className="text-sm text-[#635e4e] leading-relaxed">
              A gentle walk or a rewarding climb. Find an experience that leaves
              room to pause, take in the view, and enjoy the journey.
            </p>
          </div>

          {/* Card 3 */}
          <div className="rounded-2xl bg-[#ede7dc]/80 border border-[#dcd2c0] p-7 sm:p-8 flex flex-col justify-start space-y-3">
            <h3 className="text-lg font-bold text-[#332d1b] leading-snug">
              New faces. A shared feeling.
            </h3>
            <p className="text-sm text-[#635e4e] leading-relaxed">
              Come with friends or come on your own. There&apos;s a quiet bond
              between people who decide to disconnect and step outside together.
            </p>
          </div>
        </div>
      </section>

      {/* 4. Full-width Banner: Endless beauty. Unhurried moments. */}
      <section
        data-nav-bg="dark"
        className="relative w-full min-h-[420px] sm:min-h-[480px] md:min-h-[540px] flex items-center overflow-hidden my-4 bg-[#232018]"
      >
        <img
          src="/images/about-beauty.png"
          alt="Endless landscape view with hikers on rocky hill"
          referrerPolicy="no-referrer"
          className="absolute inset-0 w-full h-full object-cover object-[center_72%]"
        />
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-r from-black/80 via-black/45 to-transparent" />
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-black/20" />

        <div className="relative z-10 max-w-6xl mx-auto w-full px-6 sm:px-10 lg:px-12 py-14">
          <div className="max-w-xl space-y-5">
            <h2
              className="text-3xl sm:text-5xl lg:text-[54px] font-extrabold text-white leading-[1.06] tracking-tight [text-wrap:balance]"
              style={{ textShadow: "0 3px 16px rgba(0, 0, 0, 0.45)" }}
            >
              Endless beauty.
              <br />
              Unhurried moments.
            </h2>
            <p className="text-sm sm:text-base md:text-lg text-white/95 drop-shadow-sm">
              Take your time outdoors. Make it a day of it.
            </p>

            <div className="pt-2">
              <Button
                type="button"
                onClick={() => onOpenExplore?.()}
                className="h-12 rounded-full bg-white text-[#332d1b] font-semibold text-sm px-7 shadow-md hover:bg-[#f5f1e8] transition-all inline-flex items-center gap-2.5 cursor-pointer whitespace-nowrap"
              >
                <span>Tell me more</span>
                <ArrowRight className="w-4 h-4 stroke-[2.5]" />
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* 5. Strangers at the start. Friends by the finish. */}
      <section
        data-nav-bg="light"
        className="px-6 py-16 sm:py-20 sm:px-10 lg:px-12 max-w-6xl mx-auto text-center"
      >
        <div className="max-w-xl mx-auto space-y-4">
          <h2 className="text-3xl sm:text-4xl lg:text-[46px] font-extrabold text-[#332d1b] tracking-tight leading-[1.08] [text-wrap:balance]">
            Strangers at the start.
            <br />
            Friends by the finish.
          </h2>
          <p className="text-[15px] sm:text-base text-[#635e4e] leading-relaxed">
            Real conversations, belly laughter over packed lunches, and the
            shared high of reaching the summit together. That&apos;s the feeling
            that turns a hike into a memory.
          </p>
        </div>

        {/* 3 Photos Grid */}
        <div className="max-w-4xl mx-auto grid grid-cols-1 sm:grid-cols-3 gap-6 lg:gap-8 mt-12 items-center">
          {/* Photo 1: Left */}
          <div className="rounded-2xl border-[3px] border-white shadow-md overflow-hidden aspect-[3/4] bg-[#e2dcd0] group">
            <img
              src="/images/about-gallery-1.png"
              alt="Rocky hill outcrop against blue sky"
              referrerPolicy="no-referrer"
              className="w-full h-full object-cover object-bottom scale-[1.22] group-hover:scale-[1.28] transition-transform duration-300"
            />
          </div>

          {/* Photo 2: Center Kit Mikayi */}
          <div className="rounded-2xl border-[3px] border-white shadow-xl overflow-hidden aspect-[3/4] bg-[#e2dcd0] sm:-translate-y-2 sm:scale-[1.04] group">
            <img
              src="/images/about-gallery-2.png"
              alt="Group in front of Kit Mikayi monument"
              referrerPolicy="no-referrer"
              className="w-full h-full object-cover object-bottom scale-[1.22] group-hover:scale-[1.28] transition-transform duration-300"
            />
          </div>

          {/* Photo 3: Right */}
          <div className="rounded-2xl border-[3px] border-white shadow-md overflow-hidden aspect-[3/4] bg-[#e2dcd0] group">
            <img
              src="/images/about-gallery-3.png"
              alt="Hikers relaxing and chatting on the rocks"
              referrerPolicy="no-referrer"
              className="w-full h-full object-cover object-bottom scale-[1.22] group-hover:scale-[1.28] transition-transform duration-300"
            />
          </div>
        </div>

        {/* View gallery button */}
        <div className="mt-12">
          <Button
            type="button"
            onClick={() => onOpenExplore?.()}
            className="h-12 rounded-full bg-[#332d1b] hover:bg-[#242013] text-white font-semibold text-sm px-8 shadow-md transition-colors inline-flex items-center gap-2.5 cursor-pointer whitespace-nowrap"
          >
            <span>View gallery</span>
            <ArrowRight className="w-4 h-4 stroke-[2.5]" />
          </Button>
        </div>
      </section>

      {/* 6. CTA: Your next story starts outside. */}
      <section
        data-nav-bg="dark"
        className="bg-[#332d1b] text-white px-6 py-16 sm:py-20 sm:px-10 lg:px-12 border-b border-white/10"
      >
        <div className="max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-8 lg:gap-12 items-center">
          <div>
            <h2 className="text-4xl sm:text-5xl lg:text-[52px] font-extrabold leading-[1.06] tracking-tight text-white [text-wrap:balance]">
              Your next story
              <br />
              starts outside.
            </h2>
          </div>

          <div className="space-y-6 lg:justify-self-end max-w-md">
            <p className="text-sm sm:text-base text-white/85 leading-relaxed">
              Fresh air, new places, good people. You don&apos;t need to be an
              expert adventurer. Bring your curiosity. We&apos;ll take it from
              there.
            </p>

            <div>
              <button
                type="button"
                onClick={() => onOpenExplore?.()}
                className="inline-flex items-center gap-3 px-7 py-3.5 rounded-full bg-white text-[#332d1b] hover:bg-[#f5f1e8] active:scale-[0.98] font-semibold text-sm shadow-lg transition-all cursor-pointer whitespace-nowrap focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-300"
              >
                <span>Find your next escape</span>
                <ArrowRight className="w-4 h-4 stroke-[2.5]" />
              </button>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
