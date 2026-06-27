document.addEventListener("DOMContentLoaded", () => {
  const navToggle = document.querySelector("[data-nav-toggle]");
  const nav = document.querySelector("[data-nav]");
  const filterBtns = document.querySelectorAll(".filter-btn");
  const playerCards = document.querySelectorAll(".player-card");
  const statsChart = document.querySelector("[data-stats-chart]");

  // Lucide icons
  if (window.lucide) {
    lucide.createIcons();
  }

  // Mobile nav
  navToggle?.addEventListener("click", () => {
    const isOpen = nav.classList.toggle("is-open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });

  nav?.addEventListener("click", (e) => {
    if (e.target instanceof HTMLAnchorElement) {
      nav.classList.remove("is-open");
      navToggle?.setAttribute("aria-expanded", "false");
    }
  });

  // Filter players
  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      filterBtns.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const filter = btn.dataset.filter;
      playerCards.forEach((card) => {
        if (filter === "all" || card.dataset.category === filter) {
          card.style.opacity = "0";
          card.style.transform = "scale(0.95)";
          setTimeout(() => {
            card.style.display = "";
            requestAnimationFrame(() => {
              card.style.opacity = "1";
              card.style.transform = "";
            });
          }, 50);
        } else {
          card.style.opacity = "0";
          card.style.transform = "scale(0.95)";
          setTimeout(() => {
            card.style.display = "none";
          }, 300);
        }
      });
    });
  });

  // Animate stat bars on scroll
  const animateStatBars = () => {
    if (!statsChart) return;
    const rect = statsChart.getBoundingClientRect();
    if (rect.top < window.innerHeight - 100) {
      const fills = statsChart.querySelectorAll(".stat-bar-fill");
      fills.forEach((fill) => {
        const w = fill.style.width;
        fill.style.width = "0%";
        setTimeout(() => {
          fill.style.width = w;
        }, 100);
      });
      window.removeEventListener("scroll", animateStatBars);
    }
  };

  window.addEventListener("scroll", animateStatBars);
  // Initial check
  setTimeout(animateStatBars, 500);

  // Smooth reveal for timeline items
  const timelineItems = document.querySelectorAll(".timeline-item");
  const revealTimeline = () => {
    timelineItems.forEach((item) => {
      const rect = item.getBoundingClientRect();
      if (rect.top < window.innerHeight - 60) {
        item.style.opacity = "1";
        item.style.transform = "translateX(0)";
      }
    });
  };

  timelineItems.forEach((item) => {
    item.style.opacity = "0";
    item.style.transform = "translateX(-20px)";
    item.style.transition = "opacity 0.6s ease, transform 0.6s ease";
  });

  window.addEventListener("scroll", revealTimeline);
  setTimeout(revealTimeline, 300);

  // Parallax effect on hero
  const hero = document.querySelector(".hero");
  const heroContent = document.querySelector(".hero-content");
  const heroMedia = document.querySelector(".hero-media");

  if (hero && heroMedia) {
    window.addEventListener("scroll", () => {
      const scrollY = window.scrollY;
      if (scrollY < window.innerHeight) {
        heroMedia.style.transform = "translateY(" + scrollY * 0.15 + "px) scale(1.05)";
        if (heroContent) {
          heroContent.style.transform = "translateY(" + scrollY * 0.08 + "px)";
        }
      }
    });
  }

  // Particle animation effect
  const particles = document.querySelector("[data-particles]");
  if (particles) {
    let particleCount = 30;
    const isMobile = window.innerWidth < 768;
    if (isMobile) particleCount = 12;
    for (let i = 0; i < particleCount; i++) {
      const p = document.createElement("div");
      const size = Math.random() * 3 + 1;
      const x = Math.random() * 100;
      const y = Math.random() * 100;
      const dur = Math.random() * 6 + 4;
      const delay = Math.random() * 6;
      p.style.cssText = "position:absolute;border-radius:50%;pointer-events:none;background:" +
        (i % 3 === 0 ? "rgba(255,179,71," : i % 3 === 1 ? "rgba(0,212,255," : "rgba(255,107,53,") +
        (Math.random() * 0.5 + 0.2) + ");width:" + size + "px;height:" + size + "px;left:" + x + "%;top:" + y + "%;" +
        "animation:float" + (i % 3) + " " + dur + "s ease-in-out " + delay + "s infinite alternate";
      particles.appendChild(p);
    }
  }
});