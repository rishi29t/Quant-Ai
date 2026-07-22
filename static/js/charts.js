// Chart.js Analytics Integration for QuantAI

document.addEventListener('DOMContentLoaded', async () => {
    try {
        // 1. Fetch data from Flask API
        const response = await fetch('/api/analytics');
        const data = await response.json();

        if (data.status !== 'success') {
            console.error('Failed to load analytics data');
            return;
        }

        const labels = data.labels;
        const counts = data.data;

        // Custom Neon Theme Colors
        const chartColors = [
            '#6366f1', // Indigo (ChatGPT)
            '#10b981', // Emerald (Claude)
            '#f59e0b', // Amber (Gemini)
            '#3b82f6', // Blue (Copilot)
            '#ec4899', // Pink
            '#8b5cf6'  // Purple
        ];

        // 2. Initialize Bar Chart
        const barCtx = document.getElementById('barChart').getContext('2d');
        new Chart(barCtx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Prompts Used',
                    data: counts,
                    backgroundColor: chartColors,
                    borderRadius: 8,
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#9ca3af', font: { family: 'Outfit' } }
                    },
                    y: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#9ca3af', font: { family: 'Outfit' } }
                    }
                }
            }
        });

        // 3. Initialize Doughnut Chart
        const doughnutCtx = document.getElementById('doughnutChart').getContext('2d');
        new Chart(doughnutCtx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: counts,
                    backgroundColor: chartColors,
                    borderWidth: 2,
                    borderColor: '#0a0b0e'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#9ca3af',
                            font: { family: 'Outfit', size: 12 },
                            padding: 15
                        }
                    }
                },
                cutout: '70%'
            }
        });

    } catch (error) {
        console.error('Error rendering charts:', error);
    }
});
