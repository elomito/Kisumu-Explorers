/* Live preview of the website card while a Trail is being edited.
 * The markup imitates PlacesSection.jsx and DiscoverPage.jsx; keep them in step. */
document.addEventListener("DOMContentLoaded", () => {
  const image = document.querySelector("input[type=file][data-preview-card]");
  if (!image) return;

  const form = image.closest("form");
  const field = (name) => form.querySelector(`[name="${name}"]`);
  const value = (name) => (field(name)?.value ?? "").trim();

  // Always set text with textContent, so typed HTML is shown rather than run
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    node.className = className;
    if (text) node.textContent = text;
    return node;
  };

  const panel = el("aside", "card-preview");
  const discover = el("div", "card-preview__card card-preview__card--trail");
  const home = el("div", "card-preview__card card-preview__card--place");
  const homeLabel = el("p", "card-preview__note", "Home page");
  const note = el("p", "card-preview__note");
  panel.append(el("h2", "card-preview__heading", "Website preview"),
    el("p", "card-preview__note", "Discover page"), discover, homeLabel, home, note);
  form.append(panel);
  document.body.classList.add("has-card-preview");

  let photoUrl = image.dataset.currentUrl || "";

  function photo() {
    const box = el("div", "card-preview__photo");
    if (photoUrl) box.style.backgroundImage = `url("${photoUrl}")`;
    return box;
  }

  function placeCard() {
    const select = field("category");
    const category = select?.value ? select.selectedOptions[0].textContent : "Category";
    const body = el("div", "card-preview__overlay");
    body.append(
      el("h3", "", value("title") || "Adventure title"),
      el("p", "", value("description") ||
        "A wonderful place to be, I got lost here\nA wonderful place to be, I got lost here"),
      el("span", "card-preview__button", "Book to hike this place"),
    );
    return [photo(), el("span", "card-preview__chip", category), body];
  }

  function trailCard() {
    const top = photo();
    top.append(el("h3", "", value("title") || "Adventure title"));

    const highlights = el("div", "card-preview__highlights");
    form.querySelectorAll('input[name^="highlights-"][name$="-text"]').forEach((input) => {
      const removed = field(input.name.replace(/text$/, "DELETE"))?.checked;
      if (input.value.trim() && !removed && !input.name.includes("__prefix__")) {
        highlights.append(el("span", "", `✓ ${input.value.trim()}`));
      }
    });

    const price = el("div", "card-preview__price");
    price.append(
      el("small", "", "From"),
      el("strong", "", value("price") || "Price"),
      el("small", "", value("price_label")),
    );
    const footer = el("div", "card-preview__footer");
    footer.append(price, el("span", "card-preview__button", "Reserve →"));

    return [top, highlights, footer];
  }

  function render() {
    discover.replaceChildren(...trailCard());
    home.replaceChildren(...placeCard());
    home.hidden = homeLabel.hidden = !field("show_on_home")?.checked;
    note.textContent = field("is_published")?.checked
      ? "Visitors will see this after you save."
      : "Hidden: “Show on website” is not ticked.";
  }

  image.addEventListener("change", () => {
    const file = image.files[0];
    photoUrl = file ? URL.createObjectURL(file) : image.dataset.currentUrl || "";
  });
  form.addEventListener("input", render);
  form.addEventListener("change", render);
  form.addEventListener("click", () => setTimeout(render)); // highlight rows added or removed
  render();
});
