// Works when served by Flask (same origin). If frontend is hosted separately,
// change API to your Flask/Render URL, e.g. "https://jobpulse.onrender.com/api".
const API = "/api";

async function fetchJSON(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
    return res.json();
}

function renderBar(canvasId, labels, values, color, horizontal = false) {
    new Chart(document.getElementById(canvasId), {
        type: "bar",
        data: {
            labels,
            datasets: [{ label: "Jobs", data: values, backgroundColor: color }],
        },
        options: {
            indexAxis: horizontal ? "y" : "x",
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { x: { beginAtZero: true }, y: { beginAtZero: true } },
        },
    });
}

function renderDoughnut(canvasId, labels, values) {
    new Chart(document.getElementById(canvasId), {
        type: "doughnut",
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: ["#10b981", "#f59e0b", "#3b82f6", "#ef4444"],
            }],
        },
        options: { responsive: true },
    });
}

async function init() {
    try {
        const [skills, remote, companies, locations, jobs] = await Promise.all([
            fetchJSON(`${API}/stats/top-skills`),
            fetchJSON(`${API}/stats/remote`),
            fetchJSON(`${API}/stats/top-companies`),
            fetchJSON(`${API}/stats/top-locations`),
            fetchJSON(`${API}/jobs`),
        ]);

        renderBar(
            "skillsChart",
            skills.map(d => d.skill),
            skills.map(d => d.count),
            "#3b82f6"
        );

        renderDoughnut(
            "remoteChart",
            remote.map(d => (d.is_remote === 1 ? "Remote" : "On-site")),
            remote.map(d => d.count)
        );

        renderBar(
            "companyChart",
            companies.map(d => d.company),
            companies.map(d => d.count),
            "#8b5cf6",
            true
        );

        renderBar(
            "locationChart",
            locations.map(d => d.location),
            locations.map(d => d.count),
            "#10b981",
            true
        );

        const list = document.getElementById("jobList");
        if (!jobs.length) {
            list.textContent = "No listings found. Run the scraper and cleaner first.";
            return;
        }
        list.innerHTML = jobs.map(j => `
            <div class="job-item">
                <strong>${escapeHtml(j.title)}</strong> —
                <span class="company">${escapeHtml(j.company)}</span>
                <span class="tags">${escapeHtml(j.location)}${j.tags ? " · " + escapeHtml(j.tags) : ""}</span>
            </div>
        `).join("");
    } catch (err) {
        console.error(err);
        document.getElementById("jobList").textContent =
            "Failed to load data. Is the Flask API running?";
    }
}

function escapeHtml(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

init();