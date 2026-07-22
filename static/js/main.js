// Real-time API Updates and Live Countdown Timers for QuantAI (Behavior B)

document.addEventListener('DOMContentLoaded', () => {
    startLiveTimers();
});

const autoResetting = {};

// Helper function to parse "YYYY-MM-DD HH:MM:SS" strictly in local browser timezone
function parseLocalDateTime(dateStr) {
    if (!dateStr || typeof dateStr !== 'string') return null;
    const parts = dateStr.trim().split(/[- :]/);
    if (parts.length < 6) return null;
    // year, monthIndex (0-11), day, hours, minutes, seconds
    return new Date(
        parseInt(parts[0], 10),
        parseInt(parts[1], 10) - 1,
        parseInt(parts[2], 10),
        parseInt(parts[3], 10),
        parseInt(parts[4], 10),
        parseInt(parts[5], 10)
    ).getTime();
}

function startLiveTimers() {
    const cards = document.querySelectorAll('.card');
    
    function updateClocks() {
        const now = new Date().getTime();

        cards.forEach(card => {
            const nextResetStr = card.getAttribute('data-next-reset');
            const cardId = card.id.replace('card-', '');
            const timerElement = document.getElementById(`timer-${cardId}`);
            
            if (!timerElement) return;

            const interval = timerElement.getAttribute('data-interval') || '24h';

            // Behavior B: If no active reset timestamp (count is 0), display static interval text
            if (!nextResetStr || nextResetStr.trim() === '') {
                timerElement.innerText = `Resets every ${interval}`;
                return;
            }

            const resetTime = parseLocalDateTime(nextResetStr);
            
            if (!resetTime || isNaN(resetTime)) {
                timerElement.innerText = `Resets every ${interval}`;
                return;
            }

            const diff = resetTime - now;

            if (diff <= 0) {
                if (!autoResetting[cardId]) {
                    autoResetting[cardId] = true;
                    timerElement.innerText = "Resetting counter...";
                    performAutoReset(cardId);
                }
            } else {
                const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
                const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
                const seconds = Math.floor((diff % (1000 * 60)) / 1000);

                const formatted = `${String(hours).padStart(2, '0')}h ${String(minutes).padStart(2, '0')}m ${String(seconds).padStart(2, '0')}s`;
                timerElement.innerText = `Resets in: ${formatted}`;
            }
        });
    }

    updateClocks();
    setInterval(updateClocks, 1000);
}

async function performAutoReset(platformId) {
    try {
        const response = await fetch('/api/reset', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ platform_id: platformId }),
        });

        const data = await response.json();
        if (data.status === 'success') {
            location.reload();
        }
    } catch (error) {
        console.error('Error during auto-reset:', error);
    }
}

async function updateUsage(platformId, change) {
    try {
        const response = await fetch('/api/usage', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                platform_id: platformId,
                change: change
            }),
        });

        const data = await response.json();
        if (data.status === 'success') {
            location.reload();
        } else {
            alert(data.message || 'Error updating usage');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

async function resetUsage(platformId) {
    if (!confirm('Are you sure you want to reset this prompt counter?')) return;

    try {
        const response = await fetch('/api/reset', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                platform_id: platformId
            }),
        });

        const data = await response.json();
        if (data.status === 'success') {
            location.reload();
        } else {
            alert(data.message || 'Error resetting usage');
        }
    } catch (error) {
        console.error('Error:', error);
    }
}
