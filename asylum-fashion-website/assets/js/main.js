"use strict";

const menuToggle = document.querySelector(".menu-toggle");
const navLinks = document.querySelector(".nav-links");

if (menuToggle && navLinks) {
  const closeMenu = () => {
    navLinks.classList.remove("open");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Open menu");
  };

  menuToggle.addEventListener("click", () => {
    const isOpen = navLinks.classList.toggle("open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
    menuToggle.setAttribute("aria-label", isOpen ? "Close menu" : "Open menu");
  });
  navLinks.addEventListener("click", event => {
    if (event.target.closest("a")) closeMenu();
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") closeMenu();
  });
}

document.querySelectorAll("[data-current-year]").forEach(element => {
  element.textContent = new Date().getFullYear();
});

const revealItems = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  revealItems.forEach(item => observer.observe(item));
} else {
  revealItems.forEach(item => item.classList.add("visible"));
}

const escapeHtml = value => String(value)
  .replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;")
  .replaceAll("'", "&#039;");

const galleryCard = item => `
  <figure class="gallery-card reveal visible" data-category="${escapeHtml(item.category)}">
    <img src="${escapeHtml(item.src)}" alt="${escapeHtml(item.alt || item.title)}" loading="lazy" decoding="async">
    <figcaption>${escapeHtml(item.title)}</figcaption>
  </figure>`;

async function loadGallery() {
  const preview = document.querySelector("[data-gallery-preview]");
  const portfolio = document.querySelector("[data-portfolio-grid]");
  if (!preview && !portfolio) return;

  try {
    const response = await fetch("content/gallery.json", { cache: "no-store" });
    if (!response.ok) throw new Error("Gallery data could not be loaded.");
    const items = await response.json();

    if (preview) {
      const featured = items.filter(item => item.featured);
      preview.innerHTML = (featured.length ? featured : items).slice(0, 4).map(galleryCard).join("");
    }
    if (portfolio) {
      portfolio.innerHTML = items.map(galleryCard).join("");
      setupFilters();
    }
  } catch (error) {
    const message = '<p class="gallery-empty">Gallery photographs are being prepared. Please check back soon.</p>';
    if (preview) preview.innerHTML = message;
    if (portfolio) portfolio.innerHTML = message;
    console.error(error);
  }
}

function setupFilters() {
  const filters = document.querySelectorAll(".filter");
  const items = document.querySelectorAll(".portfolio-grid .gallery-card");
  const emptyMessage = document.querySelector("[data-gallery-empty]");

  filters.forEach(button => {
    button.addEventListener("click", () => {
      filters.forEach(filter => {
        filter.classList.remove("active");
        filter.setAttribute("aria-pressed", "false");
      });
      button.classList.add("active");
      button.setAttribute("aria-pressed", "true");

      const type = button.dataset.filter;
      let visibleCount = 0;
      items.forEach(item => {
        const visible = type === "all" || item.dataset.category === type;
        item.hidden = !visible;
        if (visible) visibleCount += 1;
      });
      if (emptyMessage) emptyMessage.hidden = visibleCount > 0;
    });
  });
}

const serviceSelect = document.querySelector("[data-service-select]");
if (serviceSelect) {
  const requestedService = new URLSearchParams(window.location.search).get("service");
  if (requestedService && [...serviceSelect.options].some(option => option.value === requestedService)) {
    serviceSelect.value = requestedService;
  }
}

loadGallery();
