if (window.gsap && window.ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);
  gsap.matchMedia().add("(prefers-reduced-motion: no-preference)", () => {
    gsap.from(".hero-figure", {
      opacity: 0,
      y: 18,
      rotate: 1.25,
      duration: 0.85,
      ease: "power3.out",
      clearProps: "transform,opacity",
    });
    document.querySelectorAll("[data-picture-motion]").forEach((image) => {
      gsap.fromTo(
        image,
        { scale: 1.12 },
        {
          scale: 1,
          ease: "none",
          scrollTrigger: {
            trigger: image,
            start: "top 96%",
            end: "top 55%",
            scrub: true,
          },
        },
      );
    });
    const text = document.querySelector("[data-text-motion]");
    if (text) {
      gsap.fromTo(
        text,
        { opacity: 0.78, y: 12 },
        {
          opacity: 1,
          y: 0,
          ease: "none",
          scrollTrigger: {
            trigger: text,
            start: "top 95%",
            end: "top 65%",
            scrub: true,
          },
        },
      );
    }
  });
}
