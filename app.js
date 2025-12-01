// Global variables
let allData = [];
let filteredData = [];
let charts = {};

// Format numbers for display
function formatNumber(num) {
    if (!num || num === 0) return "0";
    if (num >= 1000000) return (num / 1000000).toFixed(2) + "M";
    if (num >= 1000) return (num / 1000).toFixed(2) + "K";
    return num.toLocaleString();
}

// Load data from JSON file
async function loadData() {
    try {
        const response = await fetch('data.json');
        allData = await response.json();
        
        // Convert string numbers to actual numbers
        allData = allData.map(row => {
            // Fix follower count data (if < 2000, likely meant thousands)
            let followers = parseFloat(row.followers) || 0;
            if (followers > 0 && followers < 2000) {
                followers *= 1000;
            }
            
            return {
                ...row,
                week_num: parseFloat(row.week_num) || 0,
                followers: followers,
                posts: parseFloat(row.posts) || 0,
                likes: parseFloat(row.likes) || 0,
                comments: parseFloat(row.comments) || 0,
                engagement_rate: parseFloat(row.engagement_rate) || 0
            };
        });
        
        initializeFilters();
        applyFilters();
        document.getElementById('loading').style.display = 'none';
        document.getElementById('dashboard').style.display = 'block';
    } catch (error) {
        console.error('Error loading data:', error);
        document.getElementById('loading').innerHTML = 'Error loading data. Please check that data.json exists.';
    }
}

// Initialize filter dropdowns
function initializeFilters() {
    const universities = [...new Set(allData.map(d => d.university))].sort();
    
    // Get weeks with dates
    const weeksMap = new Map();
    allData.forEach(d => {
        if (!weeksMap.has(d.week_num)) {
            weeksMap.set(d.week_num, d.week_date || '');
        }
    });
    const weeks = [...weeksMap.entries()].sort((a, b) => a[0] - b[0]);
    
    // Populate Universities
    const uniContainer = document.getElementById('universityOptions');
    uniContainer.innerHTML = '';
    universities.forEach(uni => {
        const label = document.createElement('label');
        label.className = 'custom-option selected';
        label.innerHTML = `<input type="checkbox" value="${uni}" checked onchange="updateTrigger('universityDropdown')"> ${uni}`;
        uniContainer.appendChild(label);
    });
    updateTrigger('universityDropdown');
    
    // Populate Weeks
    const weekContainer = document.getElementById('weekOptions');
    weekContainer.innerHTML = '';
    weeks.forEach(([week, date]) => {
        const label = document.createElement('label');
        const isSelected = week <= 7; // Default to first 7 weeks
        if (isSelected) label.classList.add('selected');
        
        const dateStr = date ? `(${date})` : '';
        label.innerHTML = `<input type="checkbox" value="${week}" ${isSelected ? 'checked' : ''} onchange="updateTrigger('weekDropdown')"> Week ${week} ${dateStr}`;
        weekContainer.appendChild(label);
    });
    updateTrigger('weekDropdown');
}

// Apply filters - Update to read from checkboxes
function applyFilters() {
    const getCheckedValues = (id) => {
        // Handle platformDropdown specially as it's hardcoded in HTML
        if (id === 'platformDropdown') {
            return Array.from(document.querySelectorAll(`#${id} input[type="checkbox"]:checked`)).map(cb => cb.value);
        }
        return Array.from(document.querySelectorAll(`#${id} input[type="checkbox"]:checked`)).map(cb => cb.value);
    };

    const selectedPlatforms = getCheckedValues('platformDropdown');
    const selectedUniversities = getCheckedValues('universityDropdown');
    const selectedWeeks = getCheckedValues('weekDropdown').map(v => parseFloat(v));
    
    filteredData = allData.filter(d => 
        selectedPlatforms.includes(d.platform) &&
        selectedUniversities.includes(d.university) &&
        selectedWeeks.includes(d.week_num)
    );
    
    updateMetrics();
    updateTop3();
    updateCharts();
    updateComparisonTable();
    updateInsights();
}

// Update key metrics
function updateMetrics() {
    const metricsDiv = document.getElementById('metrics');
    
    // Calculate total followers correctly (sum of latest count for each university/platform)
    const platformUniPairs = new Set(filteredData.map(d => `${d.platform}-${d.university}`));
    let totalFollowers = 0;
    
    platformUniPairs.forEach(pair => {
        const [platform, uni] = pair.split('-');
        const latest = filteredData
            .filter(d => d.platform === platform && d.university === uni)
            .sort((a, b) => b.week_num - a.week_num)[0];
        if (latest) totalFollowers += (latest.followers || 0);
    });
    
    const totalLikes = filteredData.reduce((sum, d) => sum + (d.likes || 0), 0);
    const totalPosts = filteredData.reduce((sum, d) => sum + (d.posts || 0), 0);
    const totalComments = filteredData.reduce((sum, d) => sum + (d.comments || 0), 0);
    
    metricsDiv.innerHTML = `
        <div class="metric-card">
            <h3>Total Followers</h3>
            <div class="value">${formatNumber(totalFollowers)}</div>
        </div>
        <div class="metric-card">
            <h3>Total Likes</h3>
            <div class="value">${formatNumber(totalLikes)}</div>
        </div>
        <div class="metric-card">
            <h3>Total Posts</h3>
            <div class="value">${formatNumber(totalPosts)}</div>
        </div>
        <div class="metric-card">
            <h3>Total Comments</h3>
            <div class="value">${formatNumber(totalComments)}</div>
        </div>
    `;
}

// Helper to calculate engagement rate
function calculateEngagementRate(data) {
    // User Request: Average engagement rate per follower = (likes + comments) / followers * 100
    if (data.followers > 0) {
        return ((data.likes + data.comments) / data.followers) * 100;
    }
    return 0;
}

// Update Top 3 rankings
function updateTop3() {
    const top3Grid = document.getElementById('top3Grid');
    const platforms = [...new Set(filteredData.map(d => d.platform))];
    
    top3Grid.innerHTML = '';
    
    platforms.forEach(platform => {
        const platformData = filteredData.filter(d => d.platform === platform);
        
        // Top 3 by Likes
        const likesByUni = {};
        platformData.forEach(d => {
            if (!likesByUni[d.university]) likesByUni[d.university] = 0;
            likesByUni[d.university] += d.likes || 0;
        });
        const top3Likes = Object.entries(likesByUni)
            .sort((a, b) => b[1] - a[1])
            .slice(0, 3);
        
        // Top 3 by Engagement Rate
        const engagementByUni = {};
        platformData.forEach(d => {
            if (!engagementByUni[d.university]) engagementByUni[d.university] = [];
            engagementByUni[d.university].push(calculateEngagementRate(d));
        });
        
        const top3Engagement = Object.entries(engagementByUni)
            .map(([uni, rates]) => [uni, rates.reduce((a, b) => a + b, 0) / rates.length])
            .filter(([_, rate]) => !isNaN(rate))
            .sort((a, b) => b[1] - a[1])
            .slice(0, 3);
        
        const card = document.createElement('div');
        card.className = 'top3-card';
        card.innerHTML = `
            <h3>${platform.toUpperCase()}</h3>
            <div style="margin-bottom: 20px;">
                <strong>Top 3 by Likes:</strong>
                ${top3Likes.map(([uni, val], idx) => `
                    <div class="top3-item">
                        <span class="top3-rank">#${idx + 1}</span>
                        <span class="top3-name">${uni}</span>
                        <span class="top3-val">${formatNumber(val)}</span>
                    </div>
                `).join('')}
            </div>
            <div>
                <strong>Top 3 by Engagement:</strong>
                ${top3Engagement.map(([uni, val], idx) => `
                    <div class="top3-item">
                        <span class="top3-rank">#${idx + 1}</span>
                        <span class="top3-name">${uni}</span>
                        <span class="top3-val">${val.toFixed(2)}%</span>
                    </div>
                `).join('')}
            </div>
        `;
        top3Grid.appendChild(card);
    });
}

// Update all charts
function updateCharts() {
    updateGrowthCharts();
    updateComparisonCharts();
    updateEngagementCharts();
}

// Update growth trend charts
function updateGrowthCharts() {
    const container = document.getElementById('growthCharts');
    container.innerHTML = '';
    
    const platforms = [...new Set(filteredData.map(d => d.platform))];
    
    platforms.forEach(platform => {
        const platformData = filteredData.filter(d => d.platform === platform);
        
        // Followers growth
        const followersData = {};
        platformData.forEach(d => {
            if (!followersData[d.university]) followersData[d.university] = [];
            followersData[d.university].push({week: d.week_num, value: d.followers || 0});
        });
        
        const chartDiv = document.createElement('div');
        chartDiv.className = 'chart-container';
        chartDiv.innerHTML = `<div class="chart-title">${platform.toUpperCase()} - Followers Growth</div><canvas id="chart-followers-${platform}"></canvas>`;
        container.appendChild(chartDiv);
        
        const ctx = document.getElementById(`chart-followers-${platform}`);
        if (charts[`followers-${platform}`]) charts[`followers-${platform}`].destroy();
        
        charts[`followers-${platform}`] = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [...new Set(platformData.map(d => `Week ${d.week_num}`))].sort(),
                datasets: Object.entries(followersData).slice(0, 8).map(([uni, data]) => ({
                    label: uni,
                    data: data.sort((a, b) => a.week - b.week).map(d => d.value),
                    borderWidth: 2,
                    tension: 0.4
                }))
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'right' }
                },
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
        
        // Likes growth
        const likesData = {};
        platformData.forEach(d => {
            if (!likesData[d.university]) likesData[d.university] = [];
            likesData[d.university].push({week: d.week_num, value: d.likes || 0});
        });
        
        const chartDiv2 = document.createElement('div');
        chartDiv2.className = 'chart-container';
        chartDiv2.innerHTML = `<div class="chart-title">${platform.toUpperCase()} - Likes Growth</div><canvas id="chart-likes-${platform}"></canvas>`;
        container.appendChild(chartDiv2);
        
        const ctx2 = document.getElementById(`chart-likes-${platform}`);
        if (charts[`likes-${platform}`]) charts[`likes-${platform}`].destroy();
        
        charts[`likes-${platform}`] = new Chart(ctx2, {
            type: 'line',
            data: {
                labels: [...new Set(platformData.map(d => `Week ${d.week_num}`))].sort(),
                datasets: Object.entries(likesData).slice(0, 8).map(([uni, data]) => ({
                    label: uni,
                    data: data.sort((a, b) => a.week - b.week).map(d => d.value),
                    borderWidth: 2,
                    tension: 0.4
                }))
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'right' }
                },
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
    });
}

// Update comparison charts
function updateComparisonCharts() {
    const container = document.getElementById('comparisonCharts');
    container.innerHTML = '';
    
    const platforms = [...new Set(filteredData.map(d => d.platform))];
    
    platforms.forEach(platform => {
        const platformData = filteredData.filter(d => d.platform === platform);
        
        // Likes comparison
        const likesByUni = {};
        platformData.forEach(d => {
            if (!likesByUni[d.university]) likesByUni[d.university] = 0;
            likesByUni[d.university] += d.likes || 0;
        });
        
        const sortedLikes = Object.entries(likesByUni).sort((a, b) => b[1] - a[1]);
        
        const chartDiv = document.createElement('div');
        chartDiv.className = 'chart-container';
        chartDiv.innerHTML = `<div class="chart-title">${platform.toUpperCase()} - Total Likes Comparison</div><canvas id="chart-comp-likes-${platform}"></canvas>`;
        container.appendChild(chartDiv);
        
        const ctx = document.getElementById(`chart-comp-likes-${platform}`);
        if (charts[`comp-likes-${platform}`]) charts[`comp-likes-${platform}`].destroy();
        
        charts[`comp-likes-${platform}`] = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: sortedLikes.map(([uni]) => uni),
                datasets: [{
                    label: 'Total Likes',
                    data: sortedLikes.map(([_, val]) => val),
                    backgroundColor: 'rgba(52, 152, 219, 0.8)'
                }]
            },
            options: {
                responsive: true,
                indexAxis: 'y',
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: { beginAtZero: true }
                }
            }
        });
        
        // Posts comparison
        const postsByUni = {};
        platformData.forEach(d => {
            if (!postsByUni[d.university]) postsByUni[d.university] = 0;
            postsByUni[d.university] += d.posts || 0;
        });
        
        const sortedPosts = Object.entries(postsByUni).sort((a, b) => b[1] - a[1]);
        
        const chartDiv2 = document.createElement('div');
        chartDiv2.className = 'chart-container';
        chartDiv2.innerHTML = `<div class="chart-title">${platform.toUpperCase()} - Total Posts Comparison</div><canvas id="chart-comp-posts-${platform}"></canvas>`;
        container.appendChild(chartDiv2);
        
        const ctx2 = document.getElementById(`chart-comp-posts-${platform}`);
        if (charts[`comp-posts-${platform}`]) charts[`comp-posts-${platform}`].destroy();
        
        charts[`comp-posts-${platform}`] = new Chart(ctx2, {
            type: 'bar',
            data: {
                labels: sortedPosts.map(([uni]) => uni),
                datasets: [{
                    label: 'Total Posts',
                    data: sortedPosts.map(([_, val]) => val),
                    backgroundColor: 'rgba(46, 204, 113, 0.8)'
                }]
            },
            options: {
                responsive: true,
                indexAxis: 'y',
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: { beginAtZero: true }
                }
            }
        });
    });
}

// Update engagement charts
function updateEngagementCharts() {
    const container = document.getElementById('engagementCharts');
    container.innerHTML = '';
    
    const platforms = [...new Set(filteredData.map(d => d.platform))];
    
    platforms.forEach(platform => {
        const platformData = filteredData.filter(d => d.platform === platform);
        
        // Average engagement rate
        const engagementByUni = {};
        platformData.forEach(d => {
            if (!engagementByUni[d.university]) engagementByUni[d.university] = [];
            engagementByUni[d.university].push(calculateEngagementRate(d));
        });
        
        const avgEngagement = Object.entries(engagementByUni)
            .map(([uni, rates]) => [uni, rates.reduce((a, b) => a + b, 0) / rates.length])
            .filter(([_, rate]) => !isNaN(rate))
            .sort((a, b) => b[1] - a[1]);
        
        const chartDiv = document.createElement('div');
        chartDiv.className = 'chart-container';
        chartDiv.innerHTML = `<div class="chart-title">${platform.toUpperCase()} - Average Engagement Rate</div><canvas id="chart-engagement-${platform}"></canvas>`;
        container.appendChild(chartDiv);
        
        const ctx = document.getElementById(`chart-engagement-${platform}`);
        if (charts[`engagement-${platform}`]) charts[`engagement-${platform}`].destroy();
        
        charts[`engagement-${platform}`] = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: avgEngagement.map(([uni]) => uni),
                datasets: [{
                    label: 'Engagement Rate (%)',
                    data: avgEngagement.map(([_, val]) => val),
                    backgroundColor: 'rgba(155, 89, 182, 0.8)'
                }]
            },
            options: {
                responsive: true,
                indexAxis: 'y',
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: { beginAtZero: true }
                }
            }
        });
    });
}

// Update comparison table
function updateComparisonTable() {
    const table = document.getElementById('comparisonTable');
    const platforms = [...new Set(filteredData.map(d => d.platform))];
    const universities = [...new Set(filteredData.map(d => d.university))].sort();
    
    let html = '<thead><tr><th>Platform</th><th>University</th><th>Total Followers</th><th>Total Posts</th><th>Total Likes</th><th>Total Comments</th><th>Avg Engagement Rate</th></tr></thead><tbody>';
    
    platforms.forEach(platform => {
        universities.forEach(uni => {
            const uniData = filteredData.filter(d => d.platform === platform && d.university === uni);
            if (uniData.length === 0) return;
            
            const latestFollowers = uniData.sort((a, b) => b.week_num - a.week_num)[0]?.followers || 0;
            const totalPosts = uniData.reduce((sum, d) => sum + (d.posts || 0), 0);
            const totalLikes = uniData.reduce((sum, d) => sum + (d.likes || 0), 0);
            const totalComments = uniData.reduce((sum, d) => sum + (d.comments || 0), 0);
            
            // Recalculate engagement for table too
            const avgEngagement = uniData.reduce((sum, d) => sum + calculateEngagementRate(d), 0) / uniData.length;
            
            html += `<tr>
                <td>${platform.toUpperCase()}</td>
                <td>${uni}</td>
                <td>${formatNumber(latestFollowers)}</td>
                <td>${formatNumber(totalPosts)}</td>
                <td>${formatNumber(totalLikes)}</td>
                <td>${formatNumber(totalComments)}</td>
                <td>${avgEngagement.toFixed(2)}%</td>
            </tr>`;
        });
    });
    
    html += '</tbody>';
    table.innerHTML = html;
}

// Update insights
function updateInsights() {
    const insightsList = document.getElementById('insightsList');
    const insights = [];
    
    const platforms = [...new Set(filteredData.map(d => d.platform))];
    
    platforms.forEach(platform => {
        const platformData = filteredData.filter(d => d.platform === platform);
        
        // Top performer by likes
        const likesByUni = {};
        platformData.forEach(d => {
            if (!likesByUni[d.university]) likesByUni[d.university] = 0;
            likesByUni[d.university] += d.likes || 0;
        });
        const topUni = Object.entries(likesByUni).sort((a, b) => b[1] - a[1])[0];
        if (topUni) {
            insights.push(`<strong>${platform.toUpperCase()}</strong>: 🏆 ${topUni[0]} leads with ${formatNumber(topUni[1])} total likes`);
        }
        
        // Most active
        const postsByUni = {};
        platformData.forEach(d => {
            if (!postsByUni[d.university]) postsByUni[d.university] = 0;
            postsByUni[d.university] += d.posts || 0;
        });
        const mostActive = Object.entries(postsByUni).sort((a, b) => b[1] - a[1])[0];
        if (mostActive) {
            insights.push(`<strong>${platform.toUpperCase()}</strong>: 📝 ${mostActive[0]} is most active with ${Math.round(mostActive[1])} total posts`);
        }
    });
    
    // Add some strategic recommendations
    insights.push('<strong>Strategic Tip:</strong> High engagement rates on specific posts suggest that user-generated content and campus event highlights perform best.');
    insights.push('<strong>Recommendation:</strong> Focus on consistent posting schedules to maintain follower growth momentum.');
    
    insightsList.innerHTML = insights.map(insight => `<li>${insight}</li>`).join('');
}

// Tab switching
function switchTab(tabName) {
    document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
    
    // Fix event handling
    let target = event.target;
    // If clicked on child, get parent
    if (!target.classList.contains('tab')) target = target.closest('.tab');
    
    target.classList.add('active');
    document.getElementById(tabName + 'Tab').classList.add('active');
}

// Load data when page loads
window.addEventListener('DOMContentLoaded', loadData);
