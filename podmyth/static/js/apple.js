/* ==========================================================================
   PodMyth Interactions, Ticketing & Store Filtering
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const body = document.body;

  // ---------- Top Notifications Ticker Bar (Fixed, Click-Through) ----------
  const topTicker = document.getElementById("pmTopTicker");
  const tickerItems = Array.from(document.querySelectorAll("[data-ticker-item]"));
  const tickerPrev = document.getElementById("pmTickerPrev");
  const tickerNext = document.getElementById("pmTickerNext");
  if (topTicker && tickerItems.length) {
    let tIdx = 0;
    const showTickerItem = (idx) => {
      tIdx = ((idx % tickerItems.length) + tickerItems.length) % tickerItems.length;
      tickerItems.forEach((el, i) => el.classList.toggle("is-active", i === tIdx));
    };
    let tTimer = setInterval(() => showTickerItem(tIdx + 1), 5000);
    const resetTickerTimer = () => {
      clearInterval(tTimer);
      tTimer = setInterval(() => showTickerItem(tIdx + 1), 5000);
    };
    tickerPrev?.addEventListener("click", () => {
      showTickerItem(tIdx - 1);
      resetTickerTimer();
    });
    tickerNext?.addEventListener("click", () => {
      showTickerItem(tIdx + 1);
      resetTickerTimer();
    });
  }

  // ---------- Strictly Categorized Flyout Curtains ----------
  const flyout = document.getElementById("pmFlyout");
  const flyoutBackdrop = document.getElementById("pmFlyoutBackdrop");
  const flyoutContent = document.getElementById("pmFlyoutContent");
  const navTriggers = document.querySelectorAll("[data-flyout]");
  let flyoutTimer = null;

  const FLYOUT_DATA = {
    store: {
      col1Title: "TANC Store",
      col1: [
        { label: "All Store Products", href: "/podmerch" },
        { label: "TANC Scrubs", href: "/podmerch#tanc" },
        { label: "ScrubLab", href: "/podmerch#scrublab" },
        { label: "Equipment & Stethoscopes", href: "/podmerch#equipment" },
        { label: "Colour Guide (36 Colours)", href: "/podmerch#colour-guide" },
      ],
      col2Title: "Your Bag",
      col2: [
        { label: "Review Bag & Checkout", href: "/podmerch/order" },
        { label: "Track Orders", href: "/client/orders" },
        { label: "Clear Bag", href: "/podmerch/clear_cart" },
      ],
      col3Title: "Store Support",
      col3: [
        { label: "WhatsApp Concierge", href: "https://wa.me/263784881010", external: true },
        { label: "Store Home", href: "/podmerch" },
      ],
    },
    events: {
      col1Title: "PodEvents",
      col1: [
        { label: "All Events", href: "/podevents#events-directory" },
        { label: "Create an Event", href: "/podevents/create" },
        { label: "Event Calendar", href: "/podevents#events-calendar" },
        { label: "Find / Verify Ticket", href: "/podevents/lookup" },
      ],
      col2Title: "Categories",
      col2: [
        { label: "Coffee & Lunch", href: "/podevents?category=Coffee#events-directory" },
        { label: "Picnic & Hikes", href: "/podevents?category=Picnic#events-directory" },
        { label: "Symposium & Conference", href: "/podevents?category=Symposium#events-directory" },
      ],
      col3Title: "Production & Media",
      col3: [
        { label: "Media Coverage Portfolio", href: "/podevents#media-portfolio" },
        { label: "Book Event Media Team", href: "/podevents#book-events-team" },
        { label: "Health Expos (Coming Soon)", href: "/podevents#health-expos" },
      ],
    },
    podcast: {
      col1Title: "PodCast",
      col1: [
        { label: "Latest Episodes", href: "/podcast" },
        { label: "All Episodes Archive", href: "/podcast/episodes" },
        { label: "Be a Guest", href: "/podcast#guest-partner" },
        { label: "Partner With PodCast", href: "/podcast#guest-partner" },
      ],
      col2Title: "Listen On",
      col2: [
        { label: "YouTube (@podmedmyth)", href: "https://www.youtube.com/@podmedmyth", external: true },
        { label: "Spotify", href: "https://open.spotify.com/user/31mote7p5gpsotvuqxb2dpi2af64", external: true },
      ],
      col3Title: "Field Features",
      col3: [
        { label: "Health Expos & Events", href: "/podcast#podcast-events" },
      ],
    },
    articles: {
      col1Title: "PodArticles",
      col1: [
        { label: "Newsroom Home", href: "/podarticles" },
        { label: "Health", href: "/podarticles/HEALTH" },
        { label: "Tech", href: "/podarticles/TECH" },
        { label: "AMR News", href: "/podarticles/AMR%20NEWS" },
      ],
      col2Title: "More Topics",
      col2: [
        { label: "Blog", href: "/podarticles/BLOG" },
        { label: "Lifestyle", href: "/podarticles/LIFE%20STYLE" },
      ],
      col3Title: "Archive",
      col3: [
        { label: "Our Story Feature", href: "/ourstory" },
      ],
    },
    podtech: {
      col1Title: "PodTech",
      col1: [
        { label: "Overview", href: "/podtech" },
        { label: "Medical Software Solutions", href: "/podtech#capabilities" },
        { label: "Start a Project", href: "/podtech#start-project" },
      ],
      col2Title: "Focus Areas",
      col2: [
        { label: "Clinical Applications", href: "/podtech#capabilities" },
        { label: "Event & Healthcare Platforms", href: "/podtech#capabilities" },
      ],
      col3Title: "Contact",
      col3: [
        { label: "Request Proposal", href: "/podtech#start-project" },
      ],
    },
    podai: {
      col1Title: "PodAI & Chengeto",
      col1: [
        { label: "Meet Chengeto", href: "/podai" },
        { label: "Core Features", href: "/podai#capabilities" },
        { label: "Early Access Waitlist", href: "/podai#waitlist" },
      ],
      col2Title: "Healthcare Support",
      col2: [
        { label: "Medication & Pill Reminders", href: "/podai#capabilities" },
        { label: "Symptom Tracking", href: "/podai#capabilities" },
        { label: "Doctors on Board", href: "/podai#capabilities" },
      ],
      col3Title: "Access",
      col3: [
        { label: "Request Beta Access", href: "/podai#waitlist" },
      ],
    },
    podguide: {
      col1Title: "ask podguide",
      col1: [
        { label: "Open PodGuide", href: "https://www.podguide.org.zw/" },
        { label: "Brainstorm Cases", href: "https://www.podguide.org.zw/brainstorm" },
        { label: "10,000+ Q-Banks", href: "https://www.podguide.org.zw/practise/questions" },
      ],
      col2Title: "Digital Campus",
      col2: [
        { label: "Curated Library", href: "https://www.podguide.org.zw/library" },
        { label: "Clinical Simulations (OSCE)", href: "https://www.podguide.org.zw/practise/cases" },
        { label: "PodGuide Overview", href: "/podguide" },
      ],
      col3Title: "Account",
      col3: [
        { label: "Create Free Account", href: "https://www.podguide.org.zw/register" },
      ],
    },
    about: {
      col1Title: "About PodMyth",
      col1: [
        { label: "Our Story", href: "/ourstory" },
        { label: "Leadership & Team", href: "/team" },
        { label: "Contact Us", href: "/contact" },
      ],
      col2Title: "Overview",
      col2: [
        { label: "About Us", href: "/about" },
        { label: "Subsidiary Directory", href: "/subsi" },
      ],
      col3Title: "Account",
      col3: [
        { label: "Client Portal", href: "/client" },
      ],
    },
  };

  function renderFlyout(key) {
    const data = FLYOUT_DATA[key];
    if (!data || !flyoutContent) return;

    const listHtml = (items) =>
      items
        .map(
          (item) =>
            `<li><a href="${item.href}" ${
              item.external ? 'target="_blank" rel="noopener"' : ""
            }>${item.label}</a></li>`
        )
        .join("");

    flyoutContent.innerHTML = `
      <div class="pm-flyout__primary">
        <p class="pm-flyout__label">${data.col1Title}</p>
        <ul class="pm-flyout__list">${listHtml(data.col1)}</ul>
      </div>
      <div class="pm-flyout__secondary">
        <p class="pm-flyout__label">${data.col2Title}</p>
        <ul class="pm-flyout__list">${listHtml(data.col2)}</ul>
      </div>
      <div class="pm-flyout__secondary">
        <p class="pm-flyout__label">${data.col3Title}</p>
        <ul class="pm-flyout__list">${listHtml(data.col3)}</ul>
      </div>
    `;
  }

  function openFlyout(key) {
    clearTimeout(flyoutTimer);
    renderFlyout(key);
    flyout?.classList.add("is-open");
    flyoutBackdrop?.classList.add("is-open");
  }

  function closeFlyout() {
    flyoutTimer = setTimeout(() => {
      flyout?.classList.remove("is-open");
      flyoutBackdrop?.classList.remove("is-open");
    }, 120);
  }

  navTriggers.forEach((el) => {
    el.addEventListener("mouseenter", () => {
      if (window.innerWidth > 860) {
        openFlyout(el.dataset.flyout);
      }
    });
    el.addEventListener("mouseleave", closeFlyout);
  });

  flyout?.addEventListener("mouseenter", () => clearTimeout(flyoutTimer));
  flyout?.addEventListener("mouseleave", closeFlyout);
  flyoutBackdrop?.addEventListener("mouseenter", closeFlyout);
  flyoutBackdrop?.addEventListener("click", closeFlyout);

  // ---------- Mobile Menu ----------
  const mobileBtn = document.getElementById("pmMobileBtn");
  const mobileMenu = document.getElementById("pmMobileMenu");
  mobileBtn?.addEventListener("click", () => {
    const isOpen = mobileMenu?.classList.toggle("is-open");
    mobileBtn.classList.toggle("is-open", Boolean(isOpen));
    mobileBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
    body.classList.toggle("pm-modal-open", Boolean(isOpen));
  });

  // ---------- Search Overlay ----------
  const searchBtn = document.getElementById("pmSearchBtn");
  const searchOverlay = document.getElementById("pmSearchOverlay");
  const searchClose = document.getElementById("pmSearchClose");
  const searchInput = document.getElementById("pmGlobalSearchInput");

  searchBtn?.addEventListener("click", () => {
    const isOpen = searchOverlay?.classList.toggle("is-open");
    if (isOpen) {
      setTimeout(() => searchInput?.focus(), 60);
    }
  });

  searchClose?.addEventListener("click", () => {
    searchOverlay?.classList.remove("is-open");
  });

  // ---------- Slide-Over Bag Drawer ----------
  const bagBtn = document.getElementById("pmBagBtn");
  const bagDrawer = document.getElementById("pmBagDrawer");
  const bagBackdrop = document.getElementById("pmBagBackdrop");
  const bagClose = document.getElementById("pmBagClose");

  function openBag() {
    bagDrawer?.classList.add("is-open");
    bagBackdrop?.classList.add("is-open");
    body.classList.add("pm-modal-open");
  }

  function closeBag() {
    bagDrawer?.classList.remove("is-open");
    bagBackdrop?.classList.remove("is-open");
    body.classList.remove("pm-modal-open");
  }

  bagBtn?.addEventListener("click", openBag);
  bagClose?.addEventListener("click", closeBag);
  bagBackdrop?.addEventListener("click", closeBag);

  // ---------- Account Modal (Login / Signup) ----------
  const authBackdrop = document.getElementById("pmAuthModal");
  const authTriggers = document.querySelectorAll("[data-open-auth]");
  const authClose = document.getElementById("pmAuthClose");
  const authTabs = document.querySelectorAll("[data-auth-tab]");
  const loginPanel = document.getElementById("pmLoginPanel");
  const signupPanel = document.getElementById("pmSignupPanel");

  function switchAuthTab(mode) {
    authTabs.forEach((tab) => {
      tab.classList.toggle("is-active", tab.dataset.authTab === mode);
    });
    if (loginPanel && signupPanel) {
      loginPanel.style.display = mode === "login" ? "block" : "none";
      signupPanel.style.display = mode === "signup" ? "block" : "none";
    }
  }

  function openAuthModal(defaultTab = "login") {
    if (mobileMenu?.classList.contains("is-open")) {
      mobileMenu.classList.remove("is-open");
      mobileBtn?.classList.remove("is-open");
      mobileBtn?.setAttribute("aria-expanded", "false");
    }
    switchAuthTab(defaultTab);
    authBackdrop?.classList.add("is-open");
    body.classList.add("pm-modal-open");
  }

  function closeAuthModal() {
    authBackdrop?.classList.remove("is-open");
    body.classList.remove("pm-modal-open");
  }

  authTriggers.forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      openAuthModal(btn.dataset.openAuth || "login");
    });
  });

  authClose?.addEventListener("click", closeAuthModal);
  authBackdrop?.addEventListener("click", (e) => {
    if (e.target === authBackdrop) closeAuthModal();
  });

  authTabs.forEach((tab) => {
    tab.addEventListener("click", () => switchAuthTab(tab.dataset.authTab));
  });

  if (window.__OPEN_AUTH_MODAL__) {
    openAuthModal(window.__AUTH_TAB__ || "login");
  }

  // ---------- Event RSVP Modal ----------
  const rsvpBackdrop = document.getElementById("pmRsvpModal");
  const rsvpClose = document.getElementById("pmRsvpClose");
  const rsvpForm = document.getElementById("pmRsvpForm");
  const rsvpTitle = document.getElementById("pmRsvpEventTitle");
  const rsvpMeta = document.getElementById("pmRsvpEventMeta");

  document.querySelectorAll("[data-rsvp-id]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.rsvpId;
      const title = btn.dataset.rsvpTitle || "PodMyth Event";
      const meta = btn.dataset.rsvpMeta || "";
      if (rsvpForm) rsvpForm.action = `/podevents/register/${id}`;
      if (rsvpTitle) rsvpTitle.textContent = title;
      if (rsvpMeta) rsvpMeta.textContent = meta;
      rsvpBackdrop?.classList.add("is-open");
      body.classList.add("pm-modal-open");
    });
  });

  function closeRsvpModal() {
    rsvpBackdrop?.classList.remove("is-open");
    body.classList.remove("pm-modal-open");
  }

  rsvpClose?.addEventListener("click", closeRsvpModal);
  rsvpBackdrop?.addEventListener("click", (e) => {
    if (e.target === rsvpBackdrop) closeRsvpModal();
  });

  // ---------- Online Ticket Booking Modal ----------
  const ticketBackdrop = document.getElementById("pmTicketModal");
  const ticketClose = document.getElementById("pmTicketClose");
  const ticketForm = document.getElementById("pmTicketForm");
  const ticketTitle = document.getElementById("pmTicketEventTitle");
  const ticketMeta = document.getElementById("pmTicketEventMeta");
  const ticketTier = document.getElementById("pmTicketTier");
  const ticketQty = document.getElementById("pmTicketQty");
  const ticketTotalEl = document.getElementById("pmTicketTotal");
  let currentBasePrice = 0;

  function updateTicketTotal() {
    if (!ticketTotalEl || !ticketTier || !ticketQty) return;
    const tierVal = (ticketTier.value || "General").toLowerCase();
    const qtyVal = Math.max(1, parseInt(ticketQty.value || "1", 10));
    let unit = currentBasePrice;
    if (tierVal === "student") {
      unit = currentBasePrice > 0 ? Math.round(currentBasePrice * 0.8 * 100) / 100 : 0;
    } else if (tierVal === "vip") {
      unit = currentBasePrice > 0 ? Math.round(currentBasePrice * 1.5 * 100) / 100 : 15;
    }
    const total = unit * qtyVal;
    ticketTotalEl.textContent = total === 0 ? "Free" : `$${total.toFixed(2)}`;
  }

  document.querySelectorAll("[data-ticket-id]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.ticketId;
      const title = btn.dataset.ticketTitle || "PodEvents Ticket";
      const meta = btn.dataset.ticketMeta || "";
      currentBasePrice = parseFloat(btn.dataset.ticketPrice || "0") || 0;
      if (ticketForm) ticketForm.action = `/podevents/book/${id}`;
      if (ticketTitle) ticketTitle.textContent = title;
      if (ticketMeta) ticketMeta.textContent = meta;
      if (ticketQty) ticketQty.value = "1";
      if (ticketTier) ticketTier.value = "General";
      updateTicketTotal();
      ticketBackdrop?.classList.add("is-open");
      body.classList.add("pm-modal-open");
    });
  });

  ticketTier?.addEventListener("change", updateTicketTotal);
  ticketQty?.addEventListener("input", updateTicketTotal);

  function closeTicketModal() {
    ticketBackdrop?.classList.remove("is-open");
    body.classList.remove("pm-modal-open");
  }

  ticketClose?.addEventListener("click", closeTicketModal);
  ticketBackdrop?.addEventListener("click", (e) => {
    if (e.target === ticketBackdrop) closeTicketModal();
  });

  // ---------- Pop-Up Calendar Modal ----------
  const calModalBackdrop = document.getElementById("pmCalendarModal");
  const calModalClose = document.getElementById("pmCalModalClose");

  function openCalendarModal() {
    calModalBackdrop?.classList.add("is-open");
    body.classList.add("pm-modal-open");
  }

  function closeCalendarModal() {
    calModalBackdrop?.classList.remove("is-open");
    body.classList.remove("pm-modal-open");
  }

  document.querySelectorAll("[data-open-calendar]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      openCalendarModal();
    });
  });

  calModalClose?.addEventListener("click", closeCalendarModal);
  calModalBackdrop?.addEventListener("click", (e) => {
    if (e.target === calModalBackdrop) closeCalendarModal();
  });

  // ---------- Store Hero Slider ----------
  const heroSlides = Array.from(document.querySelectorAll("[data-hero-slide]"));
  const heroDots = Array.from(document.querySelectorAll("[data-hero-dot]"));
  const heroPrev = document.getElementById("pmHeroPrev");
  const heroNext = document.getElementById("pmHeroNext");
  const storeHeroEl = document.querySelector(".pm-store-hero");
  if (heroSlides.length > 1) {
    let heroIdx = 0;
    let heroTimer = null;

    const showHeroSlide = (idx) => {
      heroIdx = (idx + heroSlides.length) % heroSlides.length;
      heroSlides.forEach((s, i) => s.classList.toggle("is-active", i === heroIdx));
      heroDots.forEach((d, i) => d.classList.toggle("is-active", i === heroIdx));
    };

    const startHeroAuto = () => {
      clearInterval(heroTimer);
      heroTimer = setInterval(() => showHeroSlide(heroIdx + 1), 5500);
    };

    heroPrev?.addEventListener("click", () => {
      showHeroSlide(heroIdx - 1);
      startHeroAuto();
    });
    heroNext?.addEventListener("click", () => {
      showHeroSlide(heroIdx + 1);
      startHeroAuto();
    });
    heroDots.forEach((dot) => {
      dot.addEventListener("click", () => {
        showHeroSlide(parseInt(dot.dataset.heroDot || "0", 10));
        startHeroAuto();
      });
    });

    storeHeroEl?.addEventListener("mouseenter", () => clearInterval(heroTimer));
    storeHeroEl?.addEventListener("mouseleave", startHeroAuto);
    startHeroAuto();
  }

  // ---------- Size Guide Modal (Comparative Table & Official TANC PDF Charts) ----------
  const sizeGuideBackdrop = document.getElementById("pmSizeGuideModal");
  const sizeGuideClose = document.getElementById("pmSizeGuideClose");
  const sizeGuideModalBox = document.getElementById("pmSizeGuideModalBox");
  const sizeGuideTitle = document.getElementById("pmSizeGuideTitle");
  const sizeChartViewer = document.getElementById("pmSizeChartViewer");
  const sizeChartThumb = document.getElementById("pmSizeChartThumb");
  const sizeChartHeading = document.getElementById("pmSizeChartHeading");
  const sizeChartPdfLink = document.getElementById("pmSizeChartPdfLink");
  const sizeGuideBrowseWrap = document.getElementById("pmSizeGuideBrowseWrap");

  function openSizeGuideModal(chartTitle = "", pdfUrl = "", thumbUrl = "") {
    if (chartTitle && pdfUrl && sizeChartViewer && sizeChartPdfLink) {
      if (sizeGuideTitle) sizeGuideTitle.textContent = `${chartTitle} Size Guide`;
      if (sizeChartHeading) sizeChartHeading.textContent = `${chartTitle} Official TANC Chart`;
      if (sizeChartThumb && thumbUrl) sizeChartThumb.src = thumbUrl;
      sizeChartPdfLink.href = pdfUrl;
      sizeChartViewer.style.display = "block";
      if (sizeGuideBrowseWrap) sizeGuideBrowseWrap.style.display = "none";
      if (sizeGuideModalBox) sizeGuideModalBox.style.maxWidth = "780px";
    } else {
      if (sizeGuideTitle) sizeGuideTitle.textContent = "TANC Comparative Sizing Guide";
      if (sizeChartViewer) sizeChartViewer.style.display = "none";
      if (sizeGuideBrowseWrap) sizeGuideBrowseWrap.style.display = "flex";
      if (sizeGuideModalBox) sizeGuideModalBox.style.maxWidth = "760px";
    }
    sizeGuideBackdrop?.classList.add("is-open");
    body.classList.add("pm-modal-open");
  }

  function closeSizeGuideModal() {
    sizeGuideBackdrop?.classList.remove("is-open");
    body.classList.remove("pm-modal-open");
  }

  document.querySelectorAll("[data-open-size-guide]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      openSizeGuideModal();
    });
  });

  document.querySelectorAll("[data-open-size-chart]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      const card = btn.closest(".pm-sizeguide-card");
      const thumb = card?.querySelector("img")?.getAttribute("src") || "";
      openSizeGuideModal(btn.dataset.chartTitle || "TANC Garment", btn.dataset.openSizeChart || "", thumb);
    });
  });

  sizeGuideClose?.addEventListener("click", closeSizeGuideModal);
  sizeGuideBackdrop?.addEventListener("click", (e) => {
    if (e.target === sizeGuideBackdrop) closeSizeGuideModal();
  });

  // Escape key closes overlays
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeFlyout();
      closeBag();
      closeAuthModal();
      closeRsvpModal();
      closeTicketModal();
      closeCalendarModal();
      closeSizeGuideModal();
      closeQuickViewDrawer?.();
      searchOverlay?.classList.remove("is-open");
      mobileMenu?.classList.remove("is-open");
      body.classList.remove("pm-modal-open");
    }
  });

  // ---------- Store Department, Subcategory, Colour Guide & Sorting (TANC Catalog) ----------
  const deptBtns = document.querySelectorAll("[data-merch-dept-btn]");
  const subcatBar = document.getElementById("pmSubcatBar");
  const subcatBtns = document.querySelectorAll("[data-merch-subcat-btn]");
  const colourFilterBtns = document.querySelectorAll("[data-colour-filter]");
  const activeColourBadge = document.getElementById("pmActiveColourBadge");
  const activeColourText = document.getElementById("pmActiveColourText");
  const clearColourBtn = document.getElementById("pmClearColourBtn");
  const resetStoreBtn = document.getElementById("pmResetStoreFilters");
  const merchCards = Array.from(document.querySelectorAll("[data-merch-card]"));
  const merchGrid = document.getElementById("pmMerchGrid");
  const merchEmptyFilter = document.getElementById("pmMerchEmptyFilter");
  const merchCountEl = document.getElementById("pmMerchCount");
  const merchSortEl = document.getElementById("pmMerchSort");

  if (merchCards.length) {
    let activeDept = "all";
    let activeSubcat = "all";
    let activeColour = "";
    let activeColourName = "";
    let visibleLimit = 9;
    const priceSliderEl = document.getElementById("pmPriceSlider");
    const priceFillEl = document.getElementById("pmPriceFill");
    const priceReadoutEl = document.getElementById("pmPriceReadout");
    const resetPriceBtn = document.getElementById("pmResetPriceBtn");
    const loadMoreWrap = document.getElementById("pmMerchLoadMoreWrap");
    const loadMoreStatus = document.getElementById("pmMerchLoadMoreStatus");
    const loadMoreBtn = document.getElementById("pmMerchLoadMoreBtn");
    const showAllBtn = document.getElementById("pmMerchShowAllBtn");
    const maxPriceCeiling = priceSliderEl ? parseFloat(priceSliderEl.max || "320") : 320;
    let activeMaxPrice = maxPriceCeiling;

    const syncPriceUi = () => {
      if (!priceSliderEl) return;
      const min = parseFloat(priceSliderEl.min || "8");
      const max = parseFloat(priceSliderEl.max || "320");
      const pct = max > min ? ((activeMaxPrice - min) / (max - min)) * 100 : 100;
      if (priceFillEl) priceFillEl.style.width = `${Math.max(0, Math.min(100, pct))}%`;
      if (priceReadoutEl) {
        priceReadoutEl.textContent =
          activeMaxPrice >= maxPriceCeiling ? `All prices (up to $${Math.round(maxPriceCeiling)})` : `Up to $${Math.round(activeMaxPrice)}`;
      }
      if (resetPriceBtn) {
        resetPriceBtn.style.display = activeMaxPrice < maxPriceCeiling ? "inline-flex" : "none";
      }
    };

    const setCardPreview = (card, colourSlug) => {
      const imgEl = card.querySelector("[data-card-img]");
      const links = card.querySelectorAll("[data-card-link]");
      const baseUrl = card.dataset.baseUrl || "";
      const defaultImg = card.dataset.defaultImg || "";
      let colorMap = {};
      try {
        colorMap = JSON.parse(card.dataset.colorMap || "{}");
      } catch (err) {
        colorMap = {};
      }

      if (imgEl) {
        imgEl.src = (colourSlug && colorMap[colourSlug]) ? colorMap[colourSlug] : defaultImg;
      }
      if (baseUrl) {
        const targetUrl = colourSlug ? `${baseUrl}?color=${encodeURIComponent(colourSlug)}` : baseUrl;
        links.forEach((a) => {
          a.href = targetUrl;
        });
      }
      card.querySelectorAll("[data-card-swatch]").forEach((dot) => {
        dot.classList.toggle("is-selected", Boolean(colourSlug && dot.dataset.cardSwatch === colourSlug));
      });
    };

    const syncStoreFilters = () => {
      deptBtns.forEach((btn) => {
        const active = btn.dataset.merchDeptBtn === activeDept;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", active ? "true" : "false");
      });

      if (subcatBar) {
        if (activeDept === "all") {
          subcatBar.style.display = "none";
        } else {
          subcatBar.style.display = "flex";
          subcatBtns.forEach((btn) => {
            const sub = btn.dataset.merchSubcatBtn;
            const belongs = sub === "all" || btn.dataset.subcatDept === activeDept;
            btn.style.display = belongs ? "inline-flex" : "none";
            btn.classList.toggle("is-active", sub === activeSubcat);
          });
        }
      }

      colourFilterBtns.forEach((btn) => {
        btn.classList.toggle("is-selected", Boolean(activeColour && btn.dataset.colourFilter === activeColour));
      });

      if (activeColourBadge && activeColourText) {
        if (activeColour) {
          activeColourText.textContent = activeColourName || activeColour;
          activeColourBadge.style.display = "inline-flex";
        } else {
          activeColourBadge.style.display = "none";
        }
      }

      const matching = [];
      merchCards.forEach((card) => {
        const cardDept = (card.dataset.merchDept || "").toLowerCase();
        const cardSubcat = (card.dataset.merchSubcat || "").toLowerCase();
        const cardColors = (card.dataset.merchColors || "").split(",").filter(Boolean);
        const cardPrice = parseFloat(card.dataset.merchPrice || "0");

        const matchDept = activeDept === "all" || cardDept === activeDept;
        const matchSub = activeSubcat === "all" || cardSubcat === activeSubcat;
        const matchCol = !activeColour || cardColors.includes(activeColour);
        const matchPrice = cardPrice <= activeMaxPrice + 0.001;

        if (matchDept && matchSub && matchCol && matchPrice) {
          matching.push(card);
        } else {
          card.style.display = "none";
        }
      });

      const shownCount = Math.min(matching.length, visibleLimit);
      matching.forEach((card, i) => {
        if (i < shownCount) {
          card.style.display = "flex";
          setCardPreview(card, activeColour);
        } else {
          card.style.display = "none";
        }
      });

      syncPriceUi();

      if (merchCountEl) {
        if (matching.length > shownCount) {
          merchCountEl.textContent = `Showing ${shownCount} of ${matching.length} matching products`;
        } else {
          merchCountEl.textContent = `Showing ${matching.length} product${matching.length === 1 ? "" : "s"}`;
        }
      }
      if (loadMoreWrap && loadMoreStatus && loadMoreBtn) {
        if (matching.length > shownCount) {
          const remaining = matching.length - shownCount;
          const step = Math.min(12, remaining);
          loadMoreWrap.style.display = "block";
          loadMoreStatus.textContent = `Showing ${shownCount} of ${matching.length} products`;
          const btnSpan = loadMoreBtn.querySelector("span");
          if (btnSpan) {
            btnSpan.textContent = `Looking for something else? Open ${step} more product${step === 1 ? "" : "s"}`;
          }
          if (showAllBtn) {
            showAllBtn.style.display = remaining > step ? "inline-flex" : "none";
            showAllBtn.textContent = `View all ${matching.length} products`;
          }
        } else {
          loadMoreWrap.style.display = "none";
        }
      }
      if (merchEmptyFilter) {
        merchEmptyFilter.style.display = matching.length === 0 ? "block" : "none";
      }
    };

    deptBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeDept = btn.dataset.merchDeptBtn || "all";
        activeSubcat = "all";
        visibleLimit = 9;
        syncStoreFilters();
      });
    });

    subcatBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeSubcat = btn.dataset.merchSubcatBtn || "all";
        visibleLimit = 9;
        syncStoreFilters();
      });
    });

    colourFilterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const slug = btn.dataset.colourFilter || "";
        const cname = btn.dataset.colourName || slug;
        if (activeColour === slug) {
          activeColour = "";
          activeColourName = "";
        } else {
          activeColour = slug;
          activeColourName = cname;
        }
        visibleLimit = 9;
        syncStoreFilters();
      });
    });

    clearColourBtn?.addEventListener("click", () => {
      activeColour = "";
      activeColourName = "";
      visibleLimit = 9;
      syncStoreFilters();
    });

    resetStoreBtn?.addEventListener("click", () => {
      activeDept = "all";
      activeSubcat = "all";
      activeColour = "";
      activeColourName = "";
      activeMaxPrice = maxPriceCeiling;
      visibleLimit = 9;
      if (priceSliderEl) priceSliderEl.value = String(maxPriceCeiling);
      syncStoreFilters();
    });

    priceSliderEl?.addEventListener("input", () => {
      activeMaxPrice = parseFloat(priceSliderEl.value || String(maxPriceCeiling));
      visibleLimit = 9;
      syncStoreFilters();
    });

    resetPriceBtn?.addEventListener("click", () => {
      activeMaxPrice = maxPriceCeiling;
      visibleLimit = 9;
      if (priceSliderEl) priceSliderEl.value = String(maxPriceCeiling);
      syncStoreFilters();
    });

    loadMoreBtn?.addEventListener("click", () => {
      visibleLimit += 12;
      syncStoreFilters();
    });

    showAllBtn?.addEventListener("click", () => {
      visibleLimit = merchCards.length;
      syncStoreFilters();
    });

    syncPriceUi();

    // Interactive mini swatches on cards preview colour & update Configure URL
    merchCards.forEach((card) => {
      card.querySelectorAll("[data-card-swatch]").forEach((dot) => {
        dot.addEventListener("click", (e) => {
          e.preventDefault();
          e.stopPropagation();
          const slug = dot.dataset.cardSwatch || "";
          setCardPreview(card, slug);
        });
      });
    });

    merchSortEl?.addEventListener("change", () => {
      if (!merchGrid) return;
      const mode = merchSortEl.value;
      const sorted = [...merchCards].sort((a, b) => {
        const pa = parseFloat(a.dataset.merchPrice || "0");
        const pb = parseFloat(b.dataset.merchPrice || "0");
        const ia = parseInt(a.dataset.merchIndex || "0", 10);
        const ib = parseInt(b.dataset.merchIndex || "0", 10);
        if (mode === "price-asc") return pa - pb;
        if (mode === "price-desc") return pb - pa;
        return ia - ib;
      });
      sorted.forEach((card) => merchGrid.appendChild(card));
    });

    // Colour Guide tabs & click-to-filter integration
    const cguideTabs = document.querySelectorAll("[data-cguide-tab]");
    const cguidePanels = document.querySelectorAll("[data-cguide-panel]");
    cguideTabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const target = tab.dataset.cguideTab;
        cguideTabs.forEach((t) => {
          const isAct = t === tab;
          t.classList.toggle("is-active", isAct);
          t.setAttribute("aria-selected", isAct ? "true" : "false");
        });
        cguidePanels.forEach((panel) => {
          panel.style.display = panel.dataset.cguidePanel === target ? "block" : "none";
        });
      });
    });

    document.querySelectorAll("[data-cguide-pick]").forEach((tile) => {
      tile.addEventListener("click", () => {
        const slug = tile.dataset.cguidePick || "";
        const cname = tile.dataset.cguideName || slug;
        activeDept = "all";
        activeSubcat = "all";
        activeColour = slug;
        activeColourName = cname;
        syncStoreFilters();
        document.getElementById("pmStoreCatalog")?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });

    const applyHashRoute = () => {
      const hash = window.location.hash.replace("#", "").toLowerCase();
      if (["tanc", "scrublab", "equipment"].includes(hash)) {
        activeDept = hash;
        activeSubcat = "all";
        syncStoreFilters();
      } else if (hash === "stethoscopes") {
        activeDept = "equipment";
        activeSubcat = "stethoscopes";
        syncStoreFilters();
      } else if (hash === "lab-coats") {
        activeDept = "tanc";
        activeSubcat = "lab-coats-jackets";
        syncStoreFilters();
      } else if (hash === "scrubs") {
        activeDept = "tanc";
        activeSubcat = "core-scrubs";
        syncStoreFilters();
      } else if (hash === "accessories") {
        activeDept = "equipment";
        activeSubcat = "all";
        syncStoreFilters();
      }
    };

    window.addEventListener("hashchange", applyHashRoute);
    applyHashRoute();

    try {
      const params = new URLSearchParams(window.location.search);
      const urlColor = (params.get("color") || "").trim().toLowerCase();
      if (urlColor) {
        const chip = document.querySelector(`[data-colour-filter="${urlColor}"]`);
        activeDept = "all";
        activeSubcat = "all";
        activeColour = urlColor;
        activeColourName = chip?.dataset.colourName || urlColor;
        visibleLimit = 9;
      }
    } catch (err) {}
    syncStoreFilters();

    document.querySelectorAll("[data-hero-dept]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeDept = btn.dataset.heroDept || "all";
        activeSubcat = "all";
        syncStoreFilters();
        document.getElementById("pmStoreCatalog")?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });

    const storeTopLinks = document.querySelectorAll("[data-store-nav-dept]");
    const guidesBtn = document.getElementById("pmStoreGuidesBtn");
    const guidesMenu = document.getElementById("pmStoreGuidesMenu");

    const closeGuidesMenu = () => {
      guidesMenu?.classList.remove("is-open");
      guidesBtn?.setAttribute("aria-expanded", "false");
    };

    guidesBtn?.addEventListener("click", (e) => {
      e.stopPropagation();
      const willOpen = !guidesMenu?.classList.contains("is-open");
      guidesMenu?.classList.toggle("is-open", willOpen);
      guidesBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
    });

    document.addEventListener("click", (e) => {
      if (guidesMenu?.classList.contains("is-open") && !e.target.closest(".pm-store-guides-wrap")) {
        closeGuidesMenu();
      }
    });

    guidesMenu?.querySelectorAll("a, button").forEach((el) => {
      el.addEventListener("click", () => closeGuidesMenu());
    });

    storeTopLinks.forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextDept = btn.dataset.storeNavDept || "all";
        const nextSub = btn.dataset.storeNavSubcat || "all";
        if (btn.classList.contains("pm-store-cat-item") && btn.classList.contains("is-active")) {
          activeDept = "all";
          activeSubcat = "all";
          storeTopLinks.forEach((b) => b.classList.remove("is-active"));
        } else {
          activeDept = nextDept;
          activeSubcat = nextSub;
          storeTopLinks.forEach((b) => {
            if (b.classList.contains("pm-store-cat-item")) {
              b.classList.toggle("is-active", b === btn);
            }
          });
        }
        activeColour = "";
        activeColourName = "";
        visibleLimit = 9;
        syncStoreFilters();
        document.getElementById("pmStoreCatalog")?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });
  }

  // ---------- Best Sellers Auto-Rotating Front-Facing Colour Previews ----------
  document.querySelectorAll("[data-bs-card]").forEach((card) => {
    let frames = [];
    try {
      frames = JSON.parse(card.dataset.bsFrames || "[]");
    } catch (e) {}
    if (!frames.length) return;

    const imgEl = card.querySelector("[data-bs-img]");
    const tagDotEl = card.querySelector("[data-bs-tag-dot]");
    const tagNameEl = card.querySelector("[data-bs-tag-name]");
    const dots = Array.from(card.querySelectorAll("[data-bs-swatch]"));
    const qvLinks = Array.from(card.querySelectorAll("[data-quick-view]"));
    const baseHref = qvLinks[0]?.getAttribute("href")?.split("?")[0] || "";
    let idx = 0;
    let paused = false;

    const applyFrame = (nextIdx) => {
      idx = ((nextIdx % frames.length) + frames.length) % frames.length;
      const frame = frames[idx];
      if (!frame) return;
      if (imgEl && frame.url) imgEl.src = frame.url;
      if (tagDotEl && frame.hex) tagDotEl.style.backgroundColor = frame.hex;
      if (tagNameEl && frame.name) tagNameEl.textContent = frame.name;
      dots.forEach((d) => d.classList.toggle("is-selected", d.dataset.bsSwatch === frame.slug));
      if (baseHref && frame.slug) {
        qvLinks.forEach((l) => l.setAttribute("href", `${baseHref}?color=${encodeURIComponent(frame.slug)}`));
      }
    };

    dots.forEach((dot) => {
      dot.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        const foundIdx = frames.findIndex((f) => f.slug === dot.dataset.bsSwatch);
        if (foundIdx >= 0) applyFrame(foundIdx);
      });
    });

    if (frames.length > 1) {
      card.addEventListener("mouseenter", () => { paused = true; });
      card.addEventListener("mouseleave", () => { paused = false; });
      setInterval(() => {
        if (!paused && document.visibilityState === "visible") {
          applyFrame(idx + 1);
        }
      }, 2800);
    }
  });

  // ---------- TANC Size Guide, Pricing Guide Tabs & FAQ Accordions ----------
  document.querySelectorAll("[data-sguide-tab]").forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.sguideTab;
      document.querySelectorAll("[data-sguide-tab]").forEach((t) => {
        t.classList.toggle("is-active", t === tab);
        t.setAttribute("aria-selected", t === tab ? "true" : "false");
      });
      document.querySelectorAll("[data-sguide-panel]").forEach((p) => {
        p.style.display = p.dataset.sguidePanel === target ? "grid" : "none";
      });
    });
  });

  document.querySelectorAll("[data-pguide-tab]").forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.pguideTab;
      document.querySelectorAll("[data-pguide-tab]").forEach((t) => {
        t.classList.toggle("is-active", t === tab);
        t.setAttribute("aria-selected", t === tab ? "true" : "false");
      });
      document.querySelectorAll("[data-pguide-panel]").forEach((p) => {
        p.style.display = p.dataset.pguidePanel === target ? "block" : "none";
      });
    });
  });

  document.querySelectorAll("[data-faq-btn]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = btn.closest(".pm-faq-item");
      if (!item) return;
      const open = item.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  // ---------- Horizontal Apple Store Shelf Controls ----------
  document.querySelectorAll(".pm-shelf-wrap").forEach((wrap) => {
    const track = wrap.querySelector("[data-shelf-track]");
    const prevBtn = wrap.querySelector("[data-shelf-prev]");
    const nextBtn = wrap.querySelector("[data-shelf-next]");
    if (!track) return;

    prevBtn?.addEventListener("click", () => {
      track.scrollBy({ left: -360, behavior: "smooth" });
    });
    nextBtn?.addEventListener("click", () => {
      track.scrollBy({ left: 360, behavior: "smooth" });
    });
  });

  // ---------- PodMerch Product Configurator ----------
  const mainStageImg = document.getElementById("pmMainProductImg");
  const galleryThumbsWrap = document.getElementById("pmGalleryThumbs");

  function bindGalleryThumbs() {
    document.querySelectorAll(".pm-gallery-thumb").forEach((thumb) => {
      thumb.addEventListener("click", () => {
        if (mainStageImg) mainStageImg.src = thumb.src;
        document.querySelectorAll(".pm-gallery-thumb").forEach((t) => t.classList.remove("is-active"));
        thumb.classList.add("is-active");
      });
    });
  }
  bindGalleryThumbs();

  const sizeInput = document.getElementById("pmSelectedSize");
  const sizePills = document.querySelectorAll(".pm-size-pill[data-size]");
  if (sizePills.length && sizeInput) {
    sizePills.forEach((pill) => {
      pill.addEventListener("click", () => {
        sizePills.forEach((p) => {
          p.classList.remove("is-selected");
          p.setAttribute("aria-pressed", "false");
        });
        pill.classList.add("is-selected");
        pill.setAttribute("aria-pressed", "true");
        sizeInput.value = pill.dataset.size;
      });
    });
  }

  const topSizeInput = document.getElementById("pmSelectedTopSize");
  const pantsSizeInput = document.getElementById("pmSelectedPantsSize");
  const topSizeLabel = document.getElementById("pmTopSizeLabel");
  const pantsSizeLabel = document.getElementById("pmPantsSizeLabel");
  const topSizePills = document.querySelectorAll(".pm-size-pill[data-top-size]");
  const pantsSizePills = document.querySelectorAll(".pm-size-pill[data-pants-size]");

  function syncDualSize() {
    if (sizeInput && topSizeInput && pantsSizeInput) {
      sizeInput.value = `Top ${topSizeInput.value} / Pants ${pantsSizeInput.value}`;
    }
  }

  if (topSizePills.length && topSizeInput) {
    topSizePills.forEach((pill) => {
      pill.addEventListener("click", () => {
        topSizePills.forEach((p) => {
          p.classList.remove("is-selected");
          p.setAttribute("aria-pressed", "false");
        });
        pill.classList.add("is-selected");
        pill.setAttribute("aria-pressed", "true");
        topSizeInput.value = pill.dataset.topSize;
        if (topSizeLabel) topSizeLabel.textContent = pill.dataset.topSize;
        syncDualSize();
      });
    });
  }

  if (pantsSizePills.length && pantsSizeInput) {
    pantsSizePills.forEach((pill) => {
      pill.addEventListener("click", () => {
        pantsSizePills.forEach((p) => {
          p.classList.remove("is-selected");
          p.setAttribute("aria-pressed", "false");
        });
        pill.classList.add("is-selected");
        pill.setAttribute("aria-pressed", "true");
        pantsSizeInput.value = pill.dataset.pantsSize;
        if (pantsSizeLabel) pantsSizeLabel.textContent = pill.dataset.pantsSize;
        syncDualSize();
      });
    });
  }

  const colorInput = document.getElementById("pmSelectedColor");
  const colorLabel = document.getElementById("pmColorLabel");
  const colorBtns = document.querySelectorAll(".pm-swatch-btn, .pm-swatch-circle");
  if (colorBtns.length && colorInput) {
    colorBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        colorBtns.forEach((b) => {
          b.classList.remove("is-selected");
          b.setAttribute("aria-pressed", "false");
        });
        btn.classList.add("is-selected");
        btn.setAttribute("aria-pressed", "true");
        colorInput.value = btn.dataset.color;
        if (colorLabel) colorLabel.textContent = btn.dataset.color;

        let gal = [];
        try {
          gal = JSON.parse(btn.dataset.colorGallery || "[]");
        } catch (err) {
          gal = [];
        }
        if (mainStageImg) {
          if (gal.length) mainStageImg.src = gal[0];
          else if (btn.dataset.colorImg) mainStageImg.src = btn.dataset.colorImg;
        }
        if (galleryThumbsWrap) {
          if (gal.length > 1) {
            galleryThumbsWrap.innerHTML = gal
              .map(
                (src, idx) =>
                  `<img class="pm-gallery-thumb ${idx === 0 ? "is-active" : ""}" src="${src}" alt="Angle ${idx + 1}" onerror="this.src='/static/img/default.png'" />`
              )
              .join("");
            galleryThumbsWrap.style.display = "flex";
            bindGalleryThumbs();
          } else {
            galleryThumbsWrap.style.display = "none";
          }
        }
      });
    });
  }

  // ---------- Slide-In Product Quick-View Drawer (/podmerch) ----------
  const qvDrawer = document.getElementById("pmQuickViewDrawer");
  const qvBackdrop = document.getElementById("pmQuickViewBackdrop");
  const qvClose = document.getElementById("pmQvClose");
  let closeQuickViewDrawer = null;

  if (qvDrawer && qvBackdrop) {
    const qvEyebrow = document.getElementById("pmQvEyebrow");
    const qvTitle = document.getElementById("pmQvTitle");
    const qvFullLink = document.getElementById("pmQvFullLink");
    const qvMainImg = document.getElementById("pmQvMainImg");
    const qvThumbs = document.getElementById("pmQvThumbs");
    const qvImgPrev = document.getElementById("pmQvImgPrev");
    const qvImgNext = document.getElementById("pmQvImgNext");
    const qvDesc = document.getElementById("pmQvDesc");
    const qvPrice = document.getElementById("pmQvPrice");
    const qvSpecBadge = document.getElementById("pmQvSpecBadge");
    const qvColorWrap = document.getElementById("pmQvColorWrap");
    const qvColorLabel = document.getElementById("pmQvColorLabel");
    const qvSwatches = document.getElementById("pmQvSwatches");
    const qvSizeMount = document.getElementById("pmQvSizeMount");
    const qvSizingNote = document.getElementById("pmQvSizingNote");
    const qvEmbWrap = document.getElementById("pmQvEmbWrap");
    const qvEmbField = document.getElementById("pmQvEmbField");
    const qvEmbInput = document.getElementById("pmQvEmbInput");
    const qvQty = document.getElementById("pmQvQty");
    const qvTotal = document.getElementById("pmQvTotal");
    const qvForm = document.getElementById("pmQvForm");
    const qvSuccess = document.getElementById("pmQvSuccess");
    const qvSuccessText = document.getElementById("pmQvSuccessText");
    const qvContinueBtn = document.getElementById("pmQvContinueBtn");
    const qvOpenBagBtn = document.getElementById("pmQvOpenBagBtn");

    let qvProduct = null;
    let qvColor = null;
    let qvGallery = [];
    let qvImgIdx = 0;
    let qvSize = "";
    let qvTopSize = "";
    let qvPantsSize = "";
    let qvEmbOn = false;

    const renderQvGallery = () => {
      if (!qvGallery.length && qvProduct) {
        qvGallery = [qvProduct.fallback_img || "/static/img/default.png"];
      }
      qvImgIdx = ((qvImgIdx % qvGallery.length) + qvGallery.length) % qvGallery.length;
      if (qvMainImg) qvMainImg.src = qvGallery[qvImgIdx] || "/static/img/default.png";
      const showArrows = qvGallery.length > 1;
      if (qvImgPrev) qvImgPrev.style.display = showArrows ? "inline-flex" : "none";
      if (qvImgNext) qvImgNext.style.display = showArrows ? "inline-flex" : "none";
      if (qvThumbs) {
        if (showArrows) {
          qvThumbs.innerHTML = qvGallery
            .map(
              (src, idx) =>
                `<img src="${src}" class="pm-qv-thumb ${idx === qvImgIdx ? "is-active" : ""}" data-qv-thumb="${idx}" alt="View ${idx + 1}" onerror="this.src='/static/img/default.png'" />`
            )
            .join("");
          qvThumbs.querySelectorAll("[data-qv-thumb]").forEach((t) => {
            t.addEventListener("click", () => {
              qvImgIdx = parseInt(t.dataset.qvThumb || "0", 10);
              renderQvGallery();
            });
          });
        } else {
          qvThumbs.innerHTML = "";
        }
      }
    };

    const syncQvTotal = () => {
      if (!qvProduct || !qvTotal) return;
      const unit = qvProduct.price + (qvEmbOn ? 3.0 : 0.0);
      const qty = Math.max(1, parseInt(qvQty?.value || "1", 10) || 1);
      qvTotal.textContent = `$${(unit * qty).toFixed(2)}`;
    };

    const selectQvColor = (col) => {
      qvColor = col;
      if (qvColorLabel) qvColorLabel.textContent = col ? col.name : "Standard";
      qvSwatches?.querySelectorAll(".pm-swatch-circle").forEach((b) => {
        const match = col && b.dataset.qvSlug === col.slug;
        b.classList.toggle("is-selected", Boolean(match));
        b.setAttribute("aria-pressed", match ? "true" : "false");
      });
      const gals = col && col.gallery_urls && col.gallery_urls.length
        ? col.gallery_urls
        : (qvProduct?.gallery_urls && qvProduct.gallery_urls.length
            ? qvProduct.gallery_urls
            : (col && col.image_url ? [col.image_url] : [qvProduct?.fallback_img || "/static/img/default.png"]));
      qvGallery = gals;
      qvImgIdx = 0;
      renderQvGallery();
    };

    const openQuickView = async (productId, preColorSlug = "") => {
      qvDrawer.classList.add("is-open");
      qvBackdrop.classList.add("is-open");
      body.classList.add("pm-modal-open");
      if (qvForm) qvForm.style.display = "block";
      if (qvSuccess) qvSuccess.style.display = "none";

      try {
        const res = await fetch(`/podmerch/api/product/${productId}`);
        const data = await res.json();
        if (!data.success || !data.product) return;
        const p = data.product;
        qvProduct = p;
        qvEmbOn = false;
        if (qvQty) qvQty.value = "1";
        if (qvEmbInput) qvEmbInput.value = "";
        if (qvEmbField) qvEmbField.style.display = "none";
        qvDrawer.querySelectorAll("[data-qv-emb]").forEach((b) => {
          b.classList.toggle("is-selected", b.dataset.qvEmb === "no");
        });

        if (qvEyebrow) qvEyebrow.textContent = `${p.department_label} / ${p.subcategory}`;
        if (qvTitle) qvTitle.textContent = p.name;
        if (qvFullLink) qvFullLink.href = p.url;
        if (qvDesc) qvDesc.textContent = p.description;
        if (qvPrice) qvPrice.textContent = `$${p.price.toFixed(2)}`;
        if (qvSpecBadge) qvSpecBadge.textContent = `${p.fabric_badge} / ${p.gender_fit}`;

        if (qvSizingNote) {
          if (p.sizing_note) {
            qvSizingNote.textContent = p.sizing_note;
            qvSizingNote.style.display = "block";
          } else {
            qvSizingNote.style.display = "none";
          }
        }

        if (qvEmbWrap) qvEmbWrap.style.display = p.supports_embroidery ? "block" : "none";

        // Swatches
        if (p.colors && p.colors.length && qvSwatches && qvColorWrap) {
          qvColorWrap.style.display = "block";
          qvSwatches.innerHTML = p.colors
            .map(
              (c) => `
              <button type="button" class="pm-swatch-circle pm-swatch-circle--compact" data-qv-slug="${c.slug}" title="${c.name}" aria-label="${c.name}">
                <span class="pm-swatch-circle__fill" style="background-color:${c.hex};"></span>
              </button>`
            )
            .join("");
          qvSwatches.querySelectorAll(".pm-swatch-circle").forEach((btn) => {
            btn.addEventListener("click", () => {
              const found = p.colors.find((c) => c.slug === btn.dataset.qvSlug);
              if (found) selectQvColor(found);
            });
          });
          const initial =
            (preColorSlug && p.colors.find((c) => c.slug === preColorSlug)) ||
            p.colors.find((c) => c.name.toLowerCase() === (p.default_color || "").toLowerCase()) ||
            p.colors[0];
          selectQvColor(initial);
        } else if (qvColorWrap) {
          qvColorWrap.style.display = "none";
          selectQvColor(null);
        }

        // Sizes
        const sizes = p.sizes && p.sizes.length ? p.sizes : ["One Size"];
        qvSize = sizes[0];
        qvTopSize = sizes[0];
        qvPantsSize = sizes[0];
        if (qvSizeMount) {
          if (p.is_scrub_set) {
            qvSizeMount.innerHTML = `
              <div style="font-size:12px; font-weight:600; margin-bottom:5px;">Top Size: <span id="pmQvTopLbl">${qvTopSize}</span></div>
              <div class="pm-size-grid pm-size-grid--dense" style="margin-bottom:12px;">
                ${sizes.map((s, i) => `<button type="button" class="pm-size-pill ${i === 0 ? "is-selected" : ""}" data-qv-top="${s}">${s}</button>`).join("")}
              </div>
              <div style="font-size:12px; font-weight:600; margin-bottom:5px;">Pants Size: <span id="pmQvPantsLbl">${qvPantsSize}</span></div>
              <div class="pm-size-grid pm-size-grid--dense">
                ${sizes.map((s, i) => `<button type="button" class="pm-size-pill ${i === 0 ? "is-selected" : ""}" data-qv-pants="${s}">${s}</button>`).join("")}
              </div>`;
            qvSizeMount.querySelectorAll("[data-qv-top]").forEach((b) => {
              b.addEventListener("click", () => {
                qvTopSize = b.dataset.qvTop;
                qvSizeMount.querySelectorAll("[data-qv-top]").forEach((x) => x.classList.toggle("is-selected", x === b));
                const lbl = document.getElementById("pmQvTopLbl");
                if (lbl) lbl.textContent = qvTopSize;
              });
            });
            qvSizeMount.querySelectorAll("[data-qv-pants]").forEach((b) => {
              b.addEventListener("click", () => {
                qvPantsSize = b.dataset.qvPants;
                qvSizeMount.querySelectorAll("[data-qv-pants]").forEach((x) => x.classList.toggle("is-selected", x === b));
                const lbl = document.getElementById("pmQvPantsLbl");
                if (lbl) lbl.textContent = qvPantsSize;
              });
            });
          } else {
            qvSizeMount.innerHTML = `<div class="pm-size-grid ${sizes.length > 8 ? "pm-size-grid--dense" : ""}">
              ${sizes.map((s, i) => `<button type="button" class="pm-size-pill ${i === 0 ? "is-selected" : ""}" data-qv-size="${s}">${s}</button>`).join("")}
            </div>`;
            qvSizeMount.querySelectorAll("[data-qv-size]").forEach((b) => {
              b.addEventListener("click", () => {
                qvSize = b.dataset.qvSize;
                qvSizeMount.querySelectorAll("[data-qv-size]").forEach((x) => x.classList.toggle("is-selected", x === b));
              });
            });
          }
        }
        syncQvTotal();
      } catch (err) {
        console.error(err);
      }
    };

    closeQuickViewDrawer = () => {
      qvDrawer.classList.remove("is-open");
      qvBackdrop.classList.remove("is-open");
      body.classList.remove("pm-modal-open");
    };

    qvClose?.addEventListener("click", closeQuickViewDrawer);
    qvBackdrop.addEventListener("click", closeQuickViewDrawer);
    qvContinueBtn?.addEventListener("click", closeQuickViewDrawer);
    qvOpenBagBtn?.addEventListener("click", () => {
      closeQuickViewDrawer();
      window.location.href = "/podmerch/order";
    });

    qvImgPrev?.addEventListener("click", () => {
      qvImgIdx--;
      renderQvGallery();
    });
    qvImgNext?.addEventListener("click", () => {
      qvImgIdx++;
      renderQvGallery();
    });

    qvDrawer.querySelectorAll("[data-qv-emb]").forEach((btn) => {
      btn.addEventListener("click", () => {
        qvEmbOn = btn.dataset.qvEmb === "yes";
        qvDrawer.querySelectorAll("[data-qv-emb]").forEach((b) => b.classList.toggle("is-selected", b === btn));
        if (qvEmbField) qvEmbField.style.display = qvEmbOn ? "block" : "none";
        syncQvTotal();
      });
    });

    document.getElementById("pmQvQtyMinus")?.addEventListener("click", () => {
      if (qvQty) qvQty.value = Math.max(1, parseInt(qvQty.value || "1", 10) - 1);
      syncQvTotal();
    });
    document.getElementById("pmQvQtyPlus")?.addEventListener("click", () => {
      if (qvQty) qvQty.value = Math.max(1, parseInt(qvQty.value || "1", 10) + 1);
      syncQvTotal();
    });
    qvQty?.addEventListener("input", syncQvTotal);

    document.querySelectorAll("[data-quick-view]").forEach((el) => {
      el.addEventListener("click", (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        const pid = el.dataset.quickView;
        let preCol = "";
        try {
          const href = el.getAttribute("href") || "";
          const qIdx = href.indexOf("color=");
          if (qIdx !== -1) preCol = decodeURIComponent(href.slice(qIdx + 6).split("&")[0]);
        } catch (err) {}
        openQuickView(pid, preCol);
      });
    });

    qvForm?.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!qvProduct) return;
      const fd = new FormData();
      fd.append("color", qvColor ? qvColor.name : "Standard");
      fd.append("quantity", qvQty?.value || "1");
      if (qvProduct.is_scrub_set) {
        fd.append("top_size", qvTopSize);
        fd.append("pants_size", qvPantsSize);
      } else {
        fd.append("size", qvSize);
      }
      if (qvEmbOn && qvEmbInput?.value.trim()) {
        fd.append("embroidery_enabled", "1");
        fd.append("embroidery_text", qvEmbInput.value.trim());
      }
      try {
        const res = await fetch(`/podmerch/add_to_cart/${qvProduct.id}`, {
          method: "POST",
          headers: { "X-Requested-With": "fetch" },
          body: fd,
        });
        const data = await res.json();
        if (data.success) {
          const badge = document.querySelector("#pmBagBtn .pm-bag-badge");
          if (badge) {
            badge.textContent = String(data.cart_count || 0);
          } else if (bagBtn && data.cart_count > 0) {
            const sp = document.createElement("span");
            sp.className = "pm-bag-badge";
            sp.textContent = String(data.cart_count);
            bagBtn.appendChild(sp);
          }
          if (qvSuccessText) {
            qvSuccessText.textContent = `${data.message} Bag total: $${Number(data.cart?.total || 0).toFixed(2)}.`;
          }
          qvForm.style.display = "none";
          if (qvSuccess) qvSuccess.style.display = "block";
        }
      } catch (err) {
        console.error(err);
      }
    });
  }

  const embCheck = document.getElementById("pmEmbroideryCheck");
  const embFields = document.getElementById("pmEmbroideryFields");
  const embCards = document.querySelectorAll("[data-embroidery-choice]");
  const livePriceEl = document.getElementById("pmLivePrice");
  const subnavPriceEl = document.getElementById("pmSubnavPrice");
  const summaryTotalEl = document.getElementById("pmSummaryTotal");
  const qtyInput = document.getElementById("pmQtyInput");
  const baseUnitPrice = parseFloat(livePriceEl?.dataset.basePrice || "0") || 0;

  function syncProductPricing() {
    const embOn = Boolean(embCheck && embCheck.checked);
    const unit = embOn ? baseUnitPrice + 3.0 : baseUnitPrice;
    const qty = Math.max(1, parseInt(qtyInput?.value || "1", 10) || 1);

    if (embFields) embFields.style.display = embOn ? "block" : "none";
    embCards.forEach((card) => {
      const active = (card.dataset.embroideryChoice === "yes") === embOn;
      card.classList.toggle("is-selected", active);
      card.setAttribute("aria-pressed", active ? "true" : "false");
    });

    if (livePriceEl) {
      livePriceEl.textContent = embOn ? `$${unit.toFixed(2)} each` : `From $${unit.toFixed(2)}`;
    }
    if (subnavPriceEl) {
      subnavPriceEl.textContent = `$${unit.toFixed(2)}`;
    }
    if (summaryTotalEl) {
      summaryTotalEl.textContent = `$${(unit * qty).toFixed(2)}`;
    }
  }

  embCards.forEach((card) => {
    card.addEventListener("click", () => {
      if (!embCheck) return;
      embCheck.checked = card.dataset.embroideryChoice === "yes";
      syncProductPricing();
    });
  });

  embCheck?.addEventListener("change", syncProductPricing);

  document.getElementById("pmQtyMinus")?.addEventListener("click", () => {
    if (!qtyInput) return;
    qtyInput.value = Math.max(1, parseInt(qtyInput.value || "1", 10) - 1);
    syncProductPricing();
  });
  document.getElementById("pmQtyPlus")?.addEventListener("click", () => {
    if (!qtyInput) return;
    qtyInput.value = Math.max(1, parseInt(qtyInput.value || "1", 10) + 1);
    syncProductPricing();
  });
  qtyInput?.addEventListener("input", syncProductPricing);

  // ---------- Checkout Delivery Fee Calculator ----------
  const deliverySelect = document.getElementById("pmDeliveryMethod");
  const deliveryAddressGroup = document.getElementById("pmDeliveryAddressGroup");
  const deliveryFeeEl = document.getElementById("pmDeliveryFee");
  const grandTotalEl = document.getElementById("pmGrandTotal");
  const subtotalVal = parseFloat(grandTotalEl?.dataset.subtotal || "0") || 0;

  function updateCheckoutTotal() {
    if (!deliverySelect || !deliveryFeeEl || !grandTotalEl) return;
    const method = deliverySelect.value;
    let fee = 0;
    if (method === "Harare Delivery") fee = 3.0;
    else if (method === "Zimbabwe Courier") fee = 7.0;
    if (deliveryAddressGroup) {
      deliveryAddressGroup.style.display = method === "Harare Pickup" ? "none" : "flex";
    }
    deliveryFeeEl.textContent = fee === 0 ? "Free" : `$${fee.toFixed(2)}`;
    grandTotalEl.textContent = `$${(subtotalVal + fee).toFixed(2)}`;
  }

  deliverySelect?.addEventListener("change", updateCheckoutTotal);
  updateCheckoutTotal();

  // ---------- Article Like Button ----------
  const likeBtn = document.getElementById("pmLikeBtn");
  likeBtn?.addEventListener("click", async () => {
    const postId = likeBtn.dataset.postId;
    if (!postId) return;
    try {
      const res = await fetch("/like", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ post_id: postId }),
      });
      const data = await res.json();
      if (data.success) {
        const countEl = document.getElementById("pmLikeCount");
        if (countEl) countEl.textContent = data.likes;
        likeBtn.classList.add("is-liked");
      }
    } catch (err) {
      console.error("Like error:", err);
    }
  });

  // ---------- Flash Toast Auto-Dismiss & Close ----------
  document.querySelectorAll(".pm-toast__close").forEach((btn) => {
    btn.addEventListener("click", () => btn.closest(".pm-toast")?.remove());
  });
  setTimeout(() => {
    document.querySelectorAll(".pm-toast").forEach((t) => {
      t.style.transition = "opacity 0.4s ease";
      t.style.opacity = "0";
      setTimeout(() => t.remove(), 400);
    });
  }, 5500);

  // ---------- Mobile Carousel Arrow Controls (Best Sellers & Store Categories) ----------
  const bsGrid = document.querySelector("[data-bs-rotator]");
  const bsPrev = document.querySelector("[data-bs-prev]");
  const bsNext = document.querySelector("[data-bs-next]");
  if (bsGrid && bsPrev && bsNext) {
    const stepBs = (dir) => {
      const card = bsGrid.querySelector(".pm-bestseller-card");
      const step = card ? card.getBoundingClientRect().width + 12 : bsGrid.clientWidth;
      bsGrid.scrollBy({ left: dir * step, behavior: "smooth" });
    };
    bsPrev.addEventListener("click", () => stepBs(-1));
    bsNext.addEventListener("click", () => stepBs(1));
  }

  const catTrack = document.querySelector("[data-cat-track]");
  const catPrev = document.querySelector("[data-cat-prev]");
  const catNext = document.querySelector("[data-cat-next]");
  if (catTrack && catPrev && catNext) {
    catPrev.addEventListener("click", () => catTrack.scrollBy({ left: -210, behavior: "smooth" }));
    catNext.addEventListener("click", () => catTrack.scrollBy({ left: 210, behavior: "smooth" }));
  }

  // ---------- Scroll Reveal ----------
  const reveals = document.querySelectorAll(".pm-reveal");
  const revealVisibleNow = () => {
    const vh = window.innerHeight || 800;
    reveals.forEach((el) => {
      if (!el.classList.contains("is-visible")) {
        const rect = el.getBoundingClientRect();
        if (rect.top < vh + 140) {
          el.classList.add("is-visible");
        }
      }
    });
  };
  if ("IntersectionObserver" in window && reveals.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.01, rootMargin: "0px 0px 180px 0px" }
    );
    reveals.forEach((el) => io.observe(el));
    revealVisibleNow();
    window.addEventListener("scroll", revealVisibleNow, { passive: true });
  } else {
    reveals.forEach((el) => el.classList.add("is-visible"));
  }

  // ---------- PodEvents Live Countdown Clock ----------
  document.querySelectorAll("[data-countdown-iso]").forEach((clockEl) => {
    const targetMs = Date.parse(clockEl.dataset.countdownIso || "");
    if (!targetMs || Number.isNaN(targetMs)) return;

    const daysEl = clockEl.querySelector("[data-cd-days]");
    const hrsEl = clockEl.querySelector("[data-cd-hrs]");
    const minsEl = clockEl.querySelector("[data-cd-mins]");
    const secsEl = clockEl.querySelector("[data-cd-secs]");
    const pad = (n) => String(Math.max(0, n)).padStart(2, "0");

    const tick = () => {
      const diff = Math.max(0, Math.floor((targetMs - Date.now()) / 1000));
      const days = Math.floor(diff / 86400);
      const hrs = Math.floor((diff % 86400) / 3600);
      const mins = Math.floor((diff % 3600) / 60);
      const secs = diff % 60;
      if (daysEl) daysEl.textContent = pad(days);
      if (hrsEl) hrsEl.textContent = pad(hrs);
      if (minsEl) minsEl.textContent = pad(mins);
      if (secsEl) secsEl.textContent = pad(secs);
    };
    tick();
    setInterval(tick, 1000);
  });

  // ---------- PodEvents Save Bookmark & Share ----------
  const SAVED_KEY = "pm_saved_events";
  const loadSaved = () => {
    try {
      return JSON.parse(localStorage.getItem(SAVED_KEY) || "[]");
    } catch {
      return [];
    }
  };
  const saveBtns = document.querySelectorAll("[data-save-event]");
  if (saveBtns.length) {
    const syncSaveBtns = () => {
      const saved = loadSaved();
      saveBtns.forEach((btn) => {
        const id = String(btn.dataset.saveEvent);
        const active = saved.includes(id);
        btn.classList.toggle("is-saved", active);
        btn.setAttribute("aria-pressed", active ? "true" : "false");
        if (!btn.querySelector("svg")) {
          btn.textContent = active ? "Saved" : "Save";
        }
      });
    };
    saveBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = String(btn.dataset.saveEvent);
        const saved = loadSaved();
        const idx = saved.indexOf(id);
        if (idx >= 0) saved.splice(idx, 1);
        else saved.push(id);
        try {
          localStorage.setItem(SAVED_KEY, JSON.stringify(saved));
        } catch {
          // ignore storage quota errors
        }
        syncSaveBtns();
      });
    });
    syncSaveBtns();
  }

  document.querySelectorAll("[data-share-event]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const shareData = { title: document.title, url: window.location.href };
      try {
        if (navigator.share) {
          await navigator.share(shareData);
          return;
        }
        if (navigator.clipboard) {
          await navigator.clipboard.writeText(window.location.href);
        }
        btn.textContent = "Link Copied";
        setTimeout(() => {
          btn.textContent = "Share";
        }, 2200);
      } catch {
        // user dismissed share sheet
      }
    });
  });

  // ---------- PodEvents Interactive Calendar Workspace (Inline + Pop-Up Modal) ----------
  const calDataScript = document.getElementById("pmCalendarData");
  const calRoots = document.querySelectorAll("[data-cal-root]");
  if (calDataScript && calRoots.length) {
    let calEvents = [];
    try {
      calEvents = JSON.parse(calDataScript.textContent || "[]");
    } catch {
      calEvents = [];
    }

    const MONTH_NAMES = [
      "January", "February", "March", "April", "May", "June",
      "July", "August", "September", "October", "November", "December"
    ];
    const MONTH_SHORT = [
      "Jan", "Feb", "Mar", "Apr", "May", "Jun",
      "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ];
    const WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

    const escapeHtml = (val) =>
      String(val || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");

    const priceLabel = (p) => {
      const n = Number(p || 0);
      return n <= 0 ? "Free" : `From $${n.toFixed(2)}`;
    };

    const mountPodCalendar = (root) => {
      const stage = root.querySelector("[data-cal-stage]");
      if (!stage) return;

      const calTitle = root.querySelector("[data-cal-title]");
      const calPrev = root.querySelector("[data-cal-prev]");
      const calNext = root.querySelector("[data-cal-next]");
      const calJumps = root.querySelector("[data-cal-jumps]");
      const calCatBtns = root.querySelectorAll("[data-cal-cat]");
      const calViewBtns = root.querySelectorAll("[data-cal-view]");

      let calYear = parseInt(stage.dataset.initYear || "2027", 10) || 2027;
      let calMonth = (parseInt(stage.dataset.initMonth || "1", 10) || 1) - 1;
      let calCategory = "all";
      let calView = "grid";
      let selectedEventId = calEvents[0] ? String(calEvents[0].id) : "";

      const filteredCalEvents = () =>
        calEvents.filter((ev) => calCategory === "all" || (ev.category || "").toLowerCase() === calCategory.toLowerCase());

      const renderJumps = (list) => {
        if (!calJumps) return;
        const groups = new Map();
        list.forEach((ev) => {
          const prefix = (ev.date_iso || "").slice(0, 7);
          if (!/^\d{4}-\d{2}$/.test(prefix)) return;
          if (!groups.has(prefix)) groups.set(prefix, []);
          groups.get(prefix).push(ev);
        });

        const currentKey = `${calYear}-${String(calMonth + 1).padStart(2, "0")}`;
        const pills = [];
        groups.forEach((items, key) => {
          const [yStr, mStr] = key.split("-");
          const yNum = parseInt(yStr, 10);
          const mIdx = parseInt(mStr, 10) - 1;
          const active = key === currentKey ? "is-active" : "";
          pills.push(
            `<button type="button" class="pm-cal__jump-pill ${active}" data-cal-jump="${key}">${MONTH_SHORT[mIdx]} ${yNum} (${items.length})</button>`
          );
        });
        calJumps.innerHTML = pills.join("");
        calJumps.querySelectorAll("[data-cal-jump]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const [yStr, mStr] = (btn.dataset.calJump || "").split("-");
            if (yStr && mStr) {
              calYear = parseInt(yStr, 10);
              calMonth = parseInt(mStr, 10) - 1;
              const prefix = `${yStr}-${mStr}`;
              const match = filteredCalEvents().find((ev) => (ev.date_iso || "").startsWith(prefix));
              if (match) selectedEventId = String(match.id);
              renderCalendar();
            }
          });
        });
      };

      const renderSpotlightHtml = (list) => {
        const monthPrefix = `${calYear}-${String(calMonth + 1).padStart(2, "0")}`;
        const monthEvents = list.filter((ev) => (ev.date_iso || "").startsWith(monthPrefix));
        let activeEv = list.find((ev) => String(ev.id) === selectedEventId);
        if (!activeEv) {
          activeEv = monthEvents[0] || list[0] || null;
          if (activeEv) selectedEventId = String(activeEv.id);
        }

        if (!activeEv) {
          return `
            <div class="pm-cal__spotlight">
              <div style="font-size:15px; font-weight:600;">No events match this filter</div>
              <p style="margin:0; font-size:13px; color:var(--ink-secondary);">Choose All categories or create a new event.</p>
              <a href="/podevents/create" class="pm-btn pm-btn-primary pm-btn-sm">Create an Event</a>
            </div>`;
        }

        const otherChoices = (monthEvents.length ? monthEvents : list)
          .slice(0, 4)
          .map(
            (ev) => `
            <button type="button"
                    data-cal-select-id="${ev.id}"
                    class="pm-cal__jump-pill ${String(ev.id) === String(activeEv.id) ? "is-active" : ""}"
                    style="text-align:left; width:100%; border-radius:10px; padding:8px 10px;">
              ${escapeHtml(ev.title)}
            </button>`
          )
          .join("");

        return `
          <div class="pm-cal__spotlight">
            <div class="pm-cal__spotlight-img">
              <img src="${escapeHtml(activeEv.image)}" alt="${escapeHtml(activeEv.title)}" onerror="this.src='/static/img/team.jpg'" />
            </div>
            <div style="display:flex; align-items:center; justify-content:space-between; gap:8px;">
              <span class="pm-eyebrow" style="margin:0;">${escapeHtml(activeEv.category)}</span>
              <span class="pm-badge-status">${escapeHtml(activeEv.status || "Open")}</span>
            </div>
            <h3 style="margin:0; font-size:17px; font-weight:600; line-height:1.25;">${escapeHtml(activeEv.title)}</h3>
            <div class="pm-event-meta-list" style="margin-top:2px; padding-top:10px;">
              <div class="pm-meta-row" style="font-size:12.5px;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
                <span>${escapeHtml(activeEv.event_date)}</span>
              </div>
              <div class="pm-meta-row" style="font-size:12.5px;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
                <span>${escapeHtml(activeEv.location)}</span>
              </div>
            </div>
            <div style="display:flex; align-items:center; justify-content:space-between; gap:10px; margin-top:2px;">
              <strong style="font-size:16px;">${priceLabel(activeEv.from_price)}</strong>
              <a href="${escapeHtml(activeEv.ics_url)}" class="pm-link-arrow" style="font-size:12.5px;">Save Date &rsaquo;</a>
            </div>
            <a href="${escapeHtml(activeEv.url)}" class="pm-btn pm-btn-primary pm-btn-sm" style="width:100%;">Get Tickets</a>
            ${list.length > 1 ? `<div style="padding-top:10px; border-top:1px solid var(--border-subtle); display:flex; flex-direction:column; gap:6px;"><div style="font-size:11px; font-weight:600; color:var(--ink-secondary);">${monthEvents.length ? `Scheduled in ${MONTH_SHORT[calMonth]}` : "All scheduled events"}</div>${otherChoices}</div>` : ""}
          </div>`;
      };

      const bindStageSelections = () => {
        stage.querySelectorAll("[data-cal-select-id]").forEach((el) => {
          el.addEventListener("click", (e) => {
            e.stopPropagation();
            selectedEventId = String(el.dataset.calSelectId);
            renderCalendar();
          });
        });
        stage.querySelectorAll("[data-cal-day-ev]").forEach((cell) => {
          cell.addEventListener("click", () => {
            selectedEventId = String(cell.dataset.calDayEv);
            renderCalendar();
          });
        });
      };

      const renderCalendar = () => {
        if (calTitle) {
          calTitle.textContent = `${MONTH_NAMES[calMonth]} ${calYear}`;
        }
        const list = filteredCalEvents();
        renderJumps(list);

        if (calView === "list") {
          const monthPrefix = `${calYear}-${String(calMonth + 1).padStart(2, "0")}`;
          const monthItems = list.filter((ev) => (ev.date_iso || "").startsWith(monthPrefix));
          const rows = monthItems.length ? monthItems : list;

          if (!rows.length) {
            stage.innerHTML = `<p style="margin:12px 0; color:var(--ink-secondary); font-size:14px;">No scheduled events match this filter.</p>`;
            return;
          }
          stage.innerHTML = `<div class="pm-cal__list">${rows
            .map(
              (ev) => `
            <div class="pm-cal__list-row">
              <div style="display:flex; align-items:center; gap:14px; min-width:0;">
                <img src="${escapeHtml(ev.image)}" alt="${escapeHtml(ev.title)}" onerror="this.src='/static/img/team.jpg'" style="width:72px; height:52px; border-radius:10px; object-fit:cover; flex-shrink:0;" />
                <div style="min-width:0;">
                  <div style="font-size:12px; font-weight:600; color:var(--ink-secondary);">${escapeHtml(ev.event_date)} &middot; ${escapeHtml(ev.category)}</div>
                  <div style="font-size:16px; font-weight:600; margin-top:2px;">${escapeHtml(ev.title)}</div>
                  <div style="font-size:13px; color:var(--ink-secondary);">${escapeHtml(ev.location)}</div>
                </div>
              </div>
              <div style="display:flex; align-items:center; gap:12px;">
                <strong>${priceLabel(ev.from_price)}</strong>
                <a href="${escapeHtml(ev.url)}" class="pm-btn pm-btn-primary pm-btn-sm">Get Tickets</a>
              </div>
            </div>`
            )
            .join("")}</div>`;
          return;
        }

        const firstDay = new Date(calYear, calMonth, 1).getDay();
        const daysInMonth = new Date(calYear, calMonth + 1, 0).getDate();
        const weekdaysHtml = `<div class="pm-cal__weekdays">${WEEKDAYS.map((d) => `<div>${d}</div>`).join("")}</div>`;
        const cells = [];

        for (let i = 0; i < firstDay; i++) {
          cells.push(`<div class="pm-cal__cell pm-cal__cell--muted"></div>`);
        }

        for (let day = 1; day <= daysInMonth; day++) {
          const iso = `${calYear}-${String(calMonth + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
          const dayEvents = list.filter((ev) => ev.date_iso === iso);
          const hasEv = dayEvents.length > 0;
          const isSelectedCell = dayEvents.some((ev) => String(ev.id) === selectedEventId);
          const cellCls = [
            "pm-cal__cell",
            hasEv ? "pm-cal__cell--has-event" : "",
            isSelectedCell ? "pm-cal__cell--selected" : "",
          ]
            .filter(Boolean)
            .join(" ");

          const dayHead = hasEv
            ? `<span class="pm-cal__day-badge">${day}</span>`
            : `<span class="pm-cal__day">${day}</span>`;

          const pills = dayEvents
            .map(
              (ev) =>
                `<button type="button" class="pm-cal__pill ${String(ev.id) === selectedEventId ? "is-active" : ""}" data-cal-select-id="${ev.id}" title="${escapeHtml(ev.title)}">${escapeHtml(ev.title)}</button>`
            )
            .join("");

          const dayAttr = hasEv ? `data-cal-day-ev="${dayEvents[0].id}"` : "";
          cells.push(`<div class="${cellCls}" ${dayAttr}>${dayHead}${pills}</div>`);
        }

        stage.innerHTML = `
          <div class="pm-cal__workspace">
            <div>${weekdaysHtml}<div class="pm-cal__grid">${cells.join("")}</div></div>
            ${renderSpotlightHtml(list)}
          </div>`;
        bindStageSelections();
      };

      calPrev?.addEventListener("click", () => {
        calMonth--;
        if (calMonth < 0) {
          calMonth = 11;
          calYear--;
        }
        renderCalendar();
      });

      calNext?.addEventListener("click", () => {
        calMonth++;
        if (calMonth > 11) {
          calMonth = 0;
          calYear++;
        }
        renderCalendar();
      });

      calCatBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          calCategory = btn.dataset.calCat || "all";
          calCatBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
          const list = filteredCalEvents();
          if (list.length) {
            selectedEventId = String(list[0].id);
            const [yStr, mStr] = (list[0].date_iso || "").split("-");
            if (yStr && mStr) {
              calYear = parseInt(yStr, 10);
              calMonth = parseInt(mStr, 10) - 1;
            }
          }
          renderCalendar();
        });
      });

      calViewBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          calView = btn.dataset.calView || "grid";
          calViewBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
          renderCalendar();
        });
      });

      renderCalendar();
    };

    calRoots.forEach(mountPodCalendar);
  }

  // ---------- PodEvents Checkout Payment Selector & Promo Calculator ----------
  const ticketCheckoutForm = document.getElementById("pmTicketCheckoutForm");
  if (ticketCheckoutForm) {
    const tierSelect = document.getElementById("chkTier");
    const qtyField = document.getElementById("chkQty");
    const payInput = document.getElementById("pmSelectedPayment");
    const payCards = document.querySelectorAll("[data-payment-choice]");
    const promoInput = document.getElementById("pmPromoInput");
    const promoBtn = document.getElementById("pmApplyPromoBtn");
    const promoMsg = document.getElementById("pmPromoFeedback");
    const sumTierLabel = document.getElementById("pmSumTierLabel");
    const sumSubtotal = document.getElementById("pmSumSubtotal");
    const sumDiscountRow = document.getElementById("pmSumDiscountRow");
    const sumDiscount = document.getElementById("pmSumDiscount");
    const sumTotal = document.getElementById("pmSumTotal");

    let activePromo = "";

    const updateCheckoutSummary = () => {
      const opt = tierSelect?.selectedOptions?.[0];
      const unit = parseFloat(opt?.dataset.tierPrice || "0") || 0;
      const tierName = tierSelect?.value || "General";
      const qty = Math.max(1, Math.min(20, parseInt(qtyField?.value || "1", 10) || 1));
      const subtotal = Math.round(unit * qty * 100) / 100;
      const promoValid = ["PODMYTH10", "STUDENT10"].includes(activePromo) && subtotal > 0;
      const discount = promoValid ? Math.round(subtotal * 0.1 * 100) / 100 : 0;
      const finalTotal = Math.max(0, Math.round((subtotal - discount) * 100) / 100);

      if (sumTierLabel) sumTierLabel.textContent = `${tierName} \u00d7 ${qty}`;
      if (sumSubtotal) sumSubtotal.textContent = subtotal === 0 ? "Free" : `$${subtotal.toFixed(2)}`;
      if (sumDiscountRow) sumDiscountRow.style.display = promoValid ? "flex" : "none";
      if (sumDiscount) sumDiscount.textContent = `-$${discount.toFixed(2)}`;
      if (sumTotal) sumTotal.textContent = finalTotal === 0 ? "Free" : `$${finalTotal.toFixed(2)}`;
    };

    payCards.forEach((card) => {
      card.addEventListener("click", () => {
        const method = card.dataset.paymentChoice || "EcoCash";
        if (payInput) payInput.value = method;
        payCards.forEach((c) => {
          const active = c === card;
          c.classList.toggle("is-selected", active);
          c.setAttribute("aria-pressed", active ? "true" : "false");
          const ind = c.querySelector(".pm-choice-indicator");
          if (ind) ind.textContent = active ? "Selected" : "";
        });
      });
    });

    promoBtn?.addEventListener("click", () => {
      const code = (promoInput?.value || "").trim().toUpperCase();
      if (promoInput) promoInput.value = code;
      if (["PODMYTH10", "STUDENT10"].includes(code)) {
        activePromo = code;
        if (promoMsg) {
          promoMsg.textContent = `${code} applied: 10% discount active.`;
          promoMsg.style.color = "#136f3a";
        }
      } else {
        activePromo = "";
        if (promoMsg) {
          promoMsg.textContent = code ? "Code not recognized. Try PODMYTH10 or STUDENT10." : "Verified codes give 10% off ticket totals.";
          promoMsg.style.color = code ? "#b41e30" : "var(--ink-secondary)";
        }
      }
      updateCheckoutSummary();
    });

    tierSelect?.addEventListener("change", updateCheckoutSummary);
    qtyField?.addEventListener("input", updateCheckoutSummary);
    updateCheckoutSummary();
  }

  // ---------- Landing Hero Smooth Horizontal Swipe Carousel (Fixed PodMYTH Center) ----------
  const knollBase = document.querySelector("[data-knoll-base]");
  const knollTop = document.querySelector("[data-knoll-top]");
  if (knollBase && knollTop) {
    const isMobileHero = window.matchMedia && window.matchMedia("(max-width: 680px)").matches;
    const desktopFrames = [
      "/static/img/hero-knoll/15_charcoal.webp",
      "/static/img/hero-knoll/23_stone.webp",
      "/static/img/hero-knoll/24_petrol.webp",
      "/static/img/hero-knoll/01_navy.webp",
      "/static/img/hero-knoll/16_royal.webp",
      "/static/img/hero-knoll/13_violet.webp",
      "/static/img/hero-knoll/25_earth.webp",
      "/static/img/hero-knoll/22_espresso.webp",
      "/static/img/hero-knoll/09_coral.webp",
      "/static/img/hero-knoll/02_crimson.webp",
      "/static/img/hero-knoll/21_wine.webp",
    ];
    const mobileFrames = [
      "/static/img/hero-knoll-mobile/01_olive.webp",
      "/static/img/hero-knoll-mobile/02_royal_blue.webp",
      "/static/img/hero-knoll-mobile/03_forest.webp",
      "/static/img/hero-knoll-mobile/04_lilac.webp",
      "/static/img/hero-knoll-mobile/05_slate.webp",
      "/static/img/hero-knoll-mobile/06_mocha.webp",
      "/static/img/hero-knoll-mobile/07_navy.webp",
      "/static/img/hero-knoll-mobile/08_burgundy.webp",
      "/static/img/hero-knoll-mobile/09_onyx.webp",
      "/static/img/hero-knoll-mobile/10_sage.webp",
      "/static/img/hero-knoll-mobile/11_sky.webp",
      "/static/img/hero-knoll-mobile/12_sand.webp",
      "/static/img/hero-knoll-mobile/13_pearl.webp",
    ];
    const knollFrames = isMobileHero ? mobileFrames : desktopFrames;
    if (isMobileHero) {
      knollBase.src = knollFrames[0];
      knollTop.src = knollFrames[1];
    }

    const preloadFrame = (src) => {
      const im = new Image();
      im.src = src;
      return im;
    };

    let currentIdx = 0;
    let isTransitioning = false;
    preloadFrame(knollFrames[1]);
    preloadFrame(knollFrames[2]);

    const knollStage = document.querySelector("[data-knoll-stage]");
    const knollDotBtns = Array.from(document.querySelectorAll("[data-knoll-idx]"));

    const syncDots = (idx) => {
      knollDotBtns.forEach((b) => b.classList.toggle("is-active", Number(b.dataset.knollIdx) === idx));
    };

    const transitionToSlide = (targetIdx, forcedDir) => {
      if (isTransitioning) return;
      const nextIdx = ((targetIdx % knollFrames.length) + knollFrames.length) % knollFrames.length;
      if (nextIdx === currentIdx) return;
      isTransitioning = true;

      const dir = forcedDir || (nextIdx > currentIdx ? 1 : -1);
      const nextSrc = knollFrames[nextIdx];
      preloadFrame(knollFrames[(nextIdx + 1) % knollFrames.length]);

      const startSwipe = () => {
        syncDots(nextIdx);
        knollBase.style.transition = "none";
        knollTop.style.transition = "none";
        knollBase.style.transform = "translate3d(0, 0, 0)";
        knollTop.style.transform = `translate3d(${dir * 100}%, 0, 0)`;
        knollTop.style.opacity = "1";
        void knollTop.offsetWidth;

        const swipeMs = isMobileHero ? 1250 : 850;
        const ease = `transform ${swipeMs / 1000}s cubic-bezier(0.22, 1, 0.36, 1)`;
        knollBase.style.transition = ease;
        knollTop.style.transition = ease;
        knollBase.style.transform = `translate3d(${-dir * 100}%, 0, 0)`;
        knollTop.style.transform = "translate3d(0, 0, 0)";

        setTimeout(() => {
          knollBase.style.transition = "none";
          knollBase.src = nextSrc;
          knollBase.style.transform = "translate3d(0, 0, 0)";

          const finishReset = () => {
            knollTop.style.transition = "none";
            knollTop.style.opacity = "0";
            knollTop.style.transform = "translate3d(100%, 0, 0)";
            void knollTop.offsetWidth;
            currentIdx = nextIdx;
            knollTop.src = knollFrames[(nextIdx + 1) % knollFrames.length];
            isTransitioning = false;
          };
          if (typeof knollBase.decode === "function") {
            knollBase.decode().catch(() => {}).finally(finishReset);
          } else {
            finishReset();
          }
        }, swipeMs + 30);
      };

      if (!knollTop.getAttribute("src")?.endsWith(nextSrc)) {
        knollTop.src = nextSrc;
      }
      if (typeof knollTop.decode === "function") {
        knollTop.decode().catch(() => {}).finally(startSwipe);
      } else {
        startSwipe();
      }
    };

    const slideDelayMs = isMobileHero ? 8000 : 5500;
    let autoTimer = setInterval(() => transitionToSlide(currentIdx + 1, 1), slideDelayMs);
    const resetAutoTimer = () => {
      clearInterval(autoTimer);
      autoTimer = setInterval(() => transitionToSlide(currentIdx + 1, 1), slideDelayMs);
    };

    knollDotBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.knollIdx || 0);
        transitionToSlide(idx, idx >= currentIdx ? 1 : -1);
        resetAutoTimer();
      });
    });

    if (knollStage) {
      let touchStartX = 0;
      knollStage.addEventListener(
        "touchstart",
        (e) => {
          touchStartX = e.changedTouches[0]?.clientX || 0;
        },
        { passive: true }
      );
      knollStage.addEventListener(
        "touchend",
        (e) => {
          const dx = (e.changedTouches[0]?.clientX || 0) - touchStartX;
          if (Math.abs(dx) > 36) {
            transitionToSlide(currentIdx + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
            resetAutoTimer();
          }
        },
        { passive: true }
      );
    }
  }

  // ---------- Landing Best Sellers 3-Slot Shuffle Across All 6 Items ----------
  const bsRotator = document.querySelector("[data-bs-rotator]");
  const bsHeadingSub = document.querySelector("[data-bs-heading-sub]");
  if (bsRotator) {
    const bsSlots = Array.from(bsRotator.querySelectorAll("[data-bs-slot]"));
    const groupLabels = [
      "TANC Core, TANC LITE, and Supersoft Underscrubs.",
      "Lab Coats, Soft Shell Jackets, and Littmann Stethoscopes.",
    ];
    if (bsSlots.length > 3) {
      let groupOffset = 0;
      const showGroup = (offset) => {
        bsSlots.forEach((card, i) => {
          const visible = i >= offset && i < offset + 3;
          card.style.display = visible ? "flex" : "none";
        });
        if (bsHeadingSub) {
          bsHeadingSub.textContent = groupLabels[offset === 0 ? 0 : 1];
        }
      };
      setInterval(() => {
        groupOffset = (groupOffset + 3) % bsSlots.length;
        if (groupOffset + 3 > bsSlots.length) groupOffset = 0;
        bsRotator.style.transition = "opacity 0.3s ease";
        bsRotator.style.opacity = "0.25";
        setTimeout(() => {
          showGroup(groupOffset);
          bsRotator.style.opacity = "1";
        }, 280);
      }, 5500);
    }
  }

  // ---------- Footer Newsletter Subscription ----------
  const nlForm = document.getElementById("pmNewsletterForm");
  const nlEmail = document.getElementById("pmNewsletterEmail");
  const nlMsg = document.getElementById("pmNewsletterMsg");
  nlForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = (nlEmail?.value || "").trim();
    if (!email) return;
    try {
      const res = await fetch("/newsletter/subscribe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });
      const data = await res.json();
      if (nlMsg) {
        nlMsg.textContent = data.message || "Subscribed!";
        nlMsg.style.color = data.ok ? "#30d158" : "#ff453a";
      }
      if (data.ok && nlEmail) nlEmail.value = "";
    } catch (_) {
      if (nlMsg) {
        nlMsg.textContent = "Could not subscribe right now. Please try again.";
        nlMsg.style.color = "#ff453a";
      }
    }
  });

  // ---------- Footer Med Store Rotating Showcase Card ----------
  const footerScrubImg = document.querySelector("[data-footer-scrub-img]");
  if (footerScrubImg) {
    const medStorePhotos = [
      "https://tanc.co.za/wp-content/uploads/2026/08/Hero_Banner.avif",
      "https://tanc.co.za/wp-content/uploads/2026/07/Tanc_Banner_89.avif",
      "https://tanc.co.za/wp-content/uploads/2026/06/Tanc_Banner_29-1.avif",
      "https://tanc.co.za/wp-content/uploads/2026/07/Littman-Stethoscope-CTA-Banner.avif",
    ];
    let fsIdx = 0;
    setInterval(() => {
      fsIdx = (fsIdx + 1) % medStorePhotos.length;
      footerScrubImg.style.transition = "opacity 0.35s ease";
      footerScrubImg.style.opacity = "0.25";
      setTimeout(() => {
        footerScrubImg.src = medStorePhotos[fsIdx];
        footerScrubImg.style.opacity = "1";
      }, 280);
    }, 3500);
  }
});
