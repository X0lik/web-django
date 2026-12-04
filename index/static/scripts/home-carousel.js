(function () {
    'use strict';
    const element = document.getElementById('myCarousel');
    const button = document.getElementById('carousel-pause');
    if (!element || !button) return;

    const carousel = bootstrap.Carousel.getOrCreateInstance(element);
    let paused = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    function updatePlayback() {
        if (paused) carousel.pause();
        else carousel.cycle();
        button.textContent = paused ? 'Продолжить слайды' : 'Остановить слайды';
        button.setAttribute('aria-pressed', String(paused));
    }

    button.addEventListener('click', function () {
        paused = !paused;
        updatePlayback();
    });
    element.addEventListener('mouseleave', function () {
        if (paused) carousel.pause();
    });
    element.addEventListener('slid.bs.carousel', function () {
        if (paused) carousel.pause();
    });
    updatePlayback();
}());
