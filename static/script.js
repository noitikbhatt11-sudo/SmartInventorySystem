function toggleTheme() {
    document.body.classList.toggle("dark-mode");
}

// Animated Counter
document.addEventListener("DOMContentLoaded", function () {
    const counters = document.querySelectorAll(".counter");

    counters.forEach(counter => {
        counter.innerText = 0;
        const target = +counter.getAttribute("data-target");
        const increment = target / 100;

        const update = () => {
            if (+counter.innerText < target) {
                counter.innerText = Math.ceil(+counter.innerText + increment);
                setTimeout(update, 20);
            } else {
                counter.innerText = target;
            }
        };

        update();
    });
});