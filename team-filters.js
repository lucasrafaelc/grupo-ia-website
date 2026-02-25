(function () {
    function initTeamFilters() {
        const teamCards = document.querySelectorAll('.team-card');
        const interestsContainers = document.querySelectorAll('.team-interests');
        const teamSection = document.getElementById('team');
        const container = teamSection.querySelector('.container');

        // 1. Create Clear Filter Button
        let clearBtn = document.createElement('button');
        clearBtn.className = 'btn-xs btn-outline';
        clearBtn.style.display = 'none';
        clearBtn.style.marginBottom = '1rem';
        clearBtn.textContent = 'Clear Filter ✕';
        clearBtn.onclick = () => filterTeam(null);

        // Insert before grid
        const grid = document.querySelector('.team-grid');
        grid.parentNode.insertBefore(clearBtn, grid);

        // 2. Parse text into badges
        interestsContainers.forEach(div => {
            const rawText = div.textContent;
            const interests = rawText.split(',').map(s => s.trim()).filter(s => s);

            div.innerHTML = ''; // Clear text

            interests.forEach(interest => {
                const badge = document.createElement('span');
                badge.className = 'team-badge';
                badge.textContent = interest;
                badge.onclick = (e) => {
                    e.stopPropagation(); // Prevent card click if any
                    filterTeam(interest);
                };
                div.appendChild(badge);
            });
        });

        // 3. Filter Logic
        function filterTeam(keyword) {
            const allBadges = document.querySelectorAll('.team-badge');

            if (!keyword) {
                // Show all
                teamCards.forEach(card => {
                    card.style.display = 'flex';
                    card.classList.remove('filtered-out');
                });
                allBadges.forEach(b => b.classList.remove('active'));
                clearBtn.style.display = 'none';
                return;
            }

            // Filter
            clearBtn.style.display = 'inline-block';
            clearBtn.textContent = `Filter: "${keyword}" ✕`;

            teamCards.forEach(card => {
                const cardBadges = Array.from(card.querySelectorAll('.team-badge'));
                const hasKeyword = cardBadges.some(b => b.textContent === keyword);

                if (hasKeyword) {
                    card.style.display = 'flex';
                    card.classList.remove('filtered-out');
                } else {
                    card.style.display = 'none';
                    card.classList.add('filtered-out');
                }
            });

            // Highlight active badges
            allBadges.forEach(b => {
                if (b.textContent === keyword) b.classList.add('active');
                else b.classList.remove('active');
            });
        }
    }

    document.addEventListener('DOMContentLoaded', initTeamFilters);
})();
