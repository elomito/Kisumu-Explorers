import { useState, useEffect } from "react";
import { Hero } from "./components/Hero";
import { FeatureDetailModal } from "./components/FeatureDetailModal";
import { ContactDrawer } from "./components/ContactDrawer";
import Footer from "./components/Footer";
import { Navbar } from "./components/Navbar";
import AdventureShowcase from "./components/AdventureShowcase";
import PlacesSection from "./components/PlacesSection";
import Explore from "./components/Explore";
import AboutPage from "./components/AboutPage";
import DiscoverPage from "./components/DiscoverPage";
import PrivacyPolicyPage from "./components/PrivacyPolicyPage";
import TrailPage from "./components/TrailPage";

export default function App() {
  const [currentPage, setCurrentPage] = useState("home");
  const [trailSlug, setTrailSlug] = useState("");
  const [contactModalOpen, setContactModalOpen] = useState(false);
  const [contactTrail, setContactTrail] = useState(null);
  const [activeFeature, setActiveFeature] = useState({
    isOpen: false,
    title: "",
    description: "",
  });

  useEffect(() => {
    const handleHash = () => {
      const hash = window.location.hash;
      if (hash.startsWith("#trail/")) {
        setTrailSlug(hash.slice("#trail/".length));
        setCurrentPage("trail");
      } else if (hash === "#about") {
        setCurrentPage("about");
      } else if (hash === "#discover") {
        setCurrentPage("discover");
      } else if (hash === "#privacy") {
        setCurrentPage("privacy");
      } else if (hash === "#home") {
        setCurrentPage("home");
      }
    };
    handleHash();
    window.addEventListener("hashchange", handleHash);
    return () => window.removeEventListener("hashchange", handleHash);
  }, []);

  const handleNavigate = (page) => {
    setCurrentPage(page);
    if (page === "about") window.location.hash = "#about";
    else if (page === "discover") window.location.hash = "#discover";
    else if (page === "privacy") window.location.hash = "#privacy";
    else window.location.hash = "#home";
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  // Each adventure has its own address, e.g. #trail/kit-mikayi, so it can be shared
  const openTrail = (slug) => {
    if (!slug) return handleNavigate("discover");
    window.location.hash = `#trail/${slug}`;
    window.scrollTo({ top: 0 });
  };

  // Pass a trail when the visitor is reserving it, nothing for a general question
  const openContact = (trail = null) => {
    setContactTrail(trail);
    setContactModalOpen(true);
  };

  const handleFeatureClick = (title, description) => {
    setActiveFeature({ isOpen: true, title, description });
  };

  return (
    <div className="min-h-screen bg-[#f5f1e8] text-[#262216] flex flex-col font-sans selection:bg-[#332d1b] selection:text-white">
      {/* 1. Floating Navbar */}
      <Navbar
        currentPage={currentPage}
        onNavigate={handleNavigate}
        onOpenDiscover={() => handleNavigate("discover")}
        onOpenContact={() => openContact()}
      />

      {/* 2. Main Page Views */}
      <main className="flex-1">
        {currentPage === "about" ? (
          <AboutPage
            onNavigate={handleNavigate}
            onOpenExplore={() => handleNavigate("discover")}
            onOpenContact={() => openContact()}
          />
        ) : currentPage === "discover" ? (
          <DiscoverPage onOpenTrail={openTrail} />
        ) : currentPage === "trail" ? (
          <TrailPage
            key={trailSlug}
            slug={trailSlug}
            onBack={() => handleNavigate("discover")}
            onAsk={openContact}
          />
        ) : currentPage === "privacy" ? (
          <PrivacyPolicyPage />
        ) : (
          <>
            <Hero
              onExploreClick={() => handleNavigate("discover")}
              onFeatureClick={handleFeatureClick}
            />

            <AdventureShowcase onDiscoverClick={() => handleNavigate("discover")} />

            <PlacesSection
              onSeeMore={() => handleNavigate("discover")}
              onBookPlace={openTrail}
            />
            <Explore />
          </>
        )}
      </main>

      {/* 3. Footer */}
      <Footer onNavigate={handleNavigate} />

      {/* Modals */}
      {/* The key gives each adventure a freshly pre-filled form */}
      <ContactDrawer
        key={contactTrail?.slug ?? "general"}
        trail={contactTrail}
        isOpen={contactModalOpen}
        onClose={() => setContactModalOpen(false)}
      />

      <FeatureDetailModal
        isOpen={activeFeature.isOpen}
        onClose={() => setActiveFeature((prev) => ({ ...prev, isOpen: false }))}
        title={activeFeature.title}
        description={activeFeature.description}
        onExplore={() => handleNavigate("discover")}
      />
    </div>
  );
}
