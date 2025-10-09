(function () {
    const venueCards = document.querySelectorAll('.venue-card');
    const detailsTitle = document.querySelector('.details__title');
    const detailsLead = document.querySelector('.details__lead');
    const detailsList = document.querySelector('.details__list');
    const detailsBadge = document.querySelector('.details__badge');
    const detailsPrimaryPhoto = document.querySelector('.details__photo--primary');
    const detailsSecondaryPhoto = document.querySelector('.details__photo--secondary');
    const bookingForm = document.getElementById('booking-form');
    const formMessage = document.getElementById('form-message');
    const testimonialElements = Array.from(document.querySelectorAll('.testimonial'));
    const prevButton = document.querySelector('.carousel__control--prev');
    const nextButton = document.querySelector('.carousel__control--next');
    let currentTestimonial = 0;

    const venueData = window.initialVenueData || {};

    const scrollButtons = document.querySelectorAll('[data-scroll-target]');
    scrollButtons.forEach((btn) => {
        btn.addEventListener('click', () => {
            const target = document.querySelector(btn.dataset.scrollTarget);
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    function updateDetails(venueKey) {
        const data = venueData[venueKey];
        if (!data) {
            return;
        }

        venueCards.forEach((card) => {
            card.classList.toggle('venue-card--active', card.dataset.venue === venueKey);
        });

        detailsTitle.textContent = data.title;
        detailsLead.textContent = data.lead;
        detailsBadge.textContent = data.badge;
        detailsPrimaryPhoto.style.backgroundImage = `url('${data.photos[0]}')`;
        detailsSecondaryPhoto.style.backgroundImage = `url('${data.photos[1]}')`;

        detailsList.innerHTML = '';
        data.highlights.forEach((item) => {
            const li = document.createElement('li');
            li.textContent = item;
            detailsList.appendChild(li);
        });

        const restaurantSelect = bookingForm.querySelector('#restaurant');
        if (restaurantSelect) {
            restaurantSelect.value = data.selectValue;
        }
    }

    venueCards.forEach((card) => {
        card.addEventListener('click', () => updateDetails(card.dataset.venue));
    });

    function showTestimonial(index) {
        testimonialElements.forEach((item) => item.classList.remove('testimonial--active'));
        const target = testimonialElements[index];
        if (target) {
            target.classList.add('testimonial--active');
        }
    }

    function goToNextTestimonial(direction = 1) {
        currentTestimonial = (currentTestimonial + direction + testimonialElements.length) % testimonialElements.length;
        showTestimonial(currentTestimonial);
    }

    if (testimonialElements.length > 0) {
        showTestimonial(currentTestimonial);
        const autoAdvance = setInterval(() => goToNextTestimonial(1), 9000);

        [prevButton, nextButton].forEach((btn, index) => {
            if (!btn) {
                return;
            }

            btn.addEventListener('click', () => {
                goToNextTestimonial(index === 0 ? -1 : 1);
            });

            btn.addEventListener('mouseenter', () => clearInterval(autoAdvance));
        });
    }

    if (bookingForm) {
        bookingForm.addEventListener('submit', async (event) => {
            event.preventDefault();
            formMessage.textContent = '';
            formMessage.className = 'form__message';

            const formData = new FormData(bookingForm);
            const payload = Object.fromEntries(formData.entries());

            try {
                const response = await fetch('/api/leads', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(payload)
                });

                if (!response.ok) {
                    throw new Error('Ошибка отправки формы');
                }

                bookingForm.reset();
                formMessage.textContent = 'Спасибо! Мы получили вашу заявку и свяжемся в ближайшее время.';
                formMessage.classList.add('form__message--success');
            } catch (error) {
                formMessage.textContent = 'Не удалось отправить форму. Попробуйте позже или позвоните нам.';
                formMessage.classList.add('form__message--error');
            }
        });
    }

    const initialVenueKey = Object.keys(venueData)[0];
    if (initialVenueKey) {
        updateDetails(initialVenueKey);
    }
})();
