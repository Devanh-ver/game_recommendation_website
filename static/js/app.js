/**
 * GameVault — Frontend Interactivity
 */

document.addEventListener('DOMContentLoaded', () => {
    initNavbar();
    initSearch();
    initStarRating();
    initAnimations();
    initFlashDismiss();
});

/* ─── Navbar ─── */
function initNavbar() {
    const navbar = document.getElementById('navbar');
    const toggle = document.getElementById('nav-toggle');
    const navLinks = document.querySelector('.nav-links');

    // Scroll effect
    let lastScroll = 0;
    window.addEventListener('scroll', () => {
        const curr = window.scrollY;
        if (curr > 60) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
        lastScroll = curr;
    });

    // Mobile toggle
    if (toggle && navLinks) {
        toggle.addEventListener('click', () => {
            navLinks.classList.toggle('open');
            toggle.classList.toggle('active');
        });
    }
}

/* ─── Live Search ─── */
function initSearch() {
    const input = document.getElementById('search-input');
    const results = document.getElementById('search-results');
    if (!input || !results) return;

    let debounce;
    input.addEventListener('input', () => {
        clearTimeout(debounce);
        const q = input.value.trim();
        if (q.length < 2) {
            results.innerHTML = '';
            results.classList.remove('active');
            return;
        }
        debounce = setTimeout(() => {
            fetch(`/api/search?q=${encodeURIComponent(q)}`)
                .then(r => r.json())
                .then(data => {
                    if (data.length === 0) {
                        results.innerHTML = '<div class="search-empty">No games found</div>';
                    } else {
                        results.innerHTML = data.map(g => `
                            <a href="/game/${g.id}" class="search-result-item">
                                <div class="search-result-thumb" style="background: linear-gradient(135deg, hsl(${(g.id * 47) % 360}, 70%, 30%), hsl(${(g.id * 83) % 360}, 80%, 20%));">🎮</div>
                                <div class="search-result-info">
                                    <span class="search-result-title">${g.title}</span>
                                    ${g.rating_avg ? `<span class="search-result-rating">⭐ ${g.rating_avg.toFixed(1)}</span>` : ''}
                                </div>
                            </a>
                        `).join('');
                    }
                    results.classList.add('active');
                });
        }, 300);
    });

    // Close on click outside
    document.addEventListener('click', (e) => {
        if (!e.target.closest('#nav-search')) {
            results.classList.remove('active');
        }
    });

    // Close on Escape
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            results.classList.remove('active');
            input.blur();
        }
    });
}

/* ─── Star Rating ─── */
function initStarRating() {
    const ratingContainer = document.querySelector('.star-rating');
    if (!ratingContainer) return;

    const gameId = ratingContainer.dataset.gameId;
    const stars = ratingContainer.querySelectorAll('.star-btn');

    stars.forEach(star => {
        star.addEventListener('mouseenter', () => {
            const val = parseInt(star.dataset.value);
            stars.forEach(s => {
                s.classList.toggle('hover', parseInt(s.dataset.value) <= val);
            });
        });

        star.addEventListener('mouseleave', () => {
            stars.forEach(s => s.classList.remove('hover'));
        });

        star.addEventListener('click', () => {
            const score = parseInt(star.dataset.value);
            fetch('/api/rate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ game_id: parseInt(gameId), score })
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    stars.forEach(s => {
                        s.classList.toggle('active', parseInt(s.dataset.value) <= score);
                    });
                    // Update displayed average
                    const avgEl = document.querySelector('.rating-big');
                    if (avgEl) avgEl.textContent = data.new_avg.toFixed(1);
                    const countEl = document.querySelector('.rating-count');
                    if (countEl) countEl.textContent = `${data.new_count} ratings`;
                    // Update star display
                    const displayStars = document.querySelectorAll('.star-display');
                    displayStars.forEach((s, i) => {
                        s.classList.toggle('filled', i < Math.round(data.new_avg));
                    });
                    showToast('Rating saved!', 'success');
                } else if (data.error === 'Not logged in') {
                    showToast('Please log in to rate games', 'error');
                } else {
                    showToast('Failed to save rating', 'error');
                }
            })
            .catch(() => showToast('Network error', 'error'));
        });
    });
}

/* ─── Toast Notifications ─── */
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${message}</span>`;
    container.appendChild(toast);

    requestAnimationFrame(() => toast.classList.add('show'));

    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/* ─── Scroll Animations ─── */
function initAnimations() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

    document.querySelectorAll('.game-card, .genre-chip, .animate-in').forEach(el => {
        observer.observe(el);
    });
}

/* ─── Flash Dismiss ─── */
function initFlashDismiss() {
    document.querySelectorAll('.flash').forEach(flash => {
        setTimeout(() => {
            flash.style.opacity = '0';
            flash.style.transform = 'translateY(-20px)';
            setTimeout(() => flash.remove(), 300);
        }, 5000);
    });
}
