
// ===== App Logic =====
let currentTab = 'all';
let currentDomain = 'all';
let yearFilter = 'all';
let searchQuery = '';
let currentSort = 'count-desc';
let currentPage = 1;
const PAGE_SIZE = 10;
const PAPER_PAGE_SIZE = 30;
let expandedCards = new Set();
let venuePaperQueries = {};
let venuePaperSorts = {};
let venuePaperPages = {};

let barChartInstance = null;
let pieChartInstance = null;
let typeChartInstance = null;
let yearChartInstance = null;
let trendChartInstance = null;

// Conference deadlines (approximate future dates for demo)
const DEADLINES = {
  'AAAI': '2026-08-15',
  'ICML': '2027-01-24',
  'ICLR': '2026-10-01',
  "S&P": '2027-06-05',
  'IJCAI': '2027-01-15',
  'INFOCOM': '2027-07-31',
  'CVPR': '2026-11-15',
  'SIGKDD': '2027-02-08',
  'CCS': '2027-01-09',
  'NDSS': '2027-01-10',
  'USENIX Security': '2027-02-04',
  'NeurIPS': '2027-05-10',
  'ICDCS': '2026-12-13',
  'ICDM': '2027-06-10',
  'SRDS': '2027-04-10',
  'ESORICS': '2027-04-20',
  'DSN': '2026-12-03',
  'SoCC': '2027-06-05'
};

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}

function getFilteredData() {
  let data = FL_DATA.map(v => {
    let papers = v.papers;
    if (yearFilter !== 'all') {
      papers = papers.filter(p => String(p.year) === yearFilter);
    }
    return { ...v, papers };
  });

  data = data.filter(v => {
    if (currentTab === 'journal' && v.type !== '期刊') return false;
    if (currentTab === 'conference' && v.type !== '会议') return false;
    if (currentTab === 'rank-a' && v.ccfRank !== 'A') return false;
    if (currentTab === 'rank-b' && v.ccfRank !== 'B') return false;
    if (currentTab === 'rank-c' && v.ccfRank !== 'C') return false;
    if (currentDomain !== 'all' && v.domain !== currentDomain) return false;
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      const venueMatch = v.venue.toLowerCase().includes(q) ||
                         (v.fullName && v.fullName.toLowerCase().includes(q));
      const paperMatch = v.papers.some(p =>
        p.title.toLowerCase().includes(q) ||
        (p.authors && p.authors.toLowerCase().includes(q)) ||
        (p.keywords && p.keywords.some(k => k.toLowerCase().includes(q)))
      );
      if (!venueMatch && !paperMatch) return false;
    }
    return true;
  });

  if (currentSort === 'count-desc') {
    data.sort((a, b) => b.papers.length - a.papers.length);
  } else if (currentSort === 'count-asc') {
    data.sort((a, b) => a.papers.length - b.papers.length);
  } else if (currentSort === 'rank') {
    const order = { 'A': 0, 'B': 1, 'C': 2 };
    data.sort((a, b) => (order[a.ccfRank] || 3) - (order[b.ccfRank] || 3));
  } else if (currentSort === 'name') {
    data.sort((a, b) => a.venue.localeCompare(b.venue));
  }
  return data;
}

function updateStats() {
  const data = getFilteredData();
  const totalPapers = data.reduce((s, v) => s + v.papers.length, 0);
  const aCount = data.filter(v => v.ccfRank === 'A').length;
  const bCount = data.filter(v => v.ccfRank === 'B').length;
  const cCount = data.filter(v => v.ccfRank === 'C').length;

  document.getElementById('statVenues').textContent = data.length;
  document.getElementById('statPapers').textContent = totalPapers;
  document.getElementById('statA').textContent = aCount;
  document.getElementById('statB').textContent = bCount;
  document.getElementById('statC').textContent = cCount;
}

function getVenueFilteredPapers(v) {
  let papers = v.papers;
  const query = (venuePaperQueries[v.venue] || '').trim().toLowerCase();
  if (query) {
    papers = papers.filter(p =>
      p.title.toLowerCase().includes(query) ||
      (p.authors && p.authors.toLowerCase().includes(query)) ||
      (p.keywords && p.keywords.some(k => k.toLowerCase().includes(query)))
    );
  }
  const sort = venuePaperSorts[v.venue] || 'year-desc';
  if (sort === 'year-desc') papers = [...papers].sort((a, b) => b.year - a.year);
  else if (sort === 'year-asc') papers = [...papers].sort((a, b) => a.year - b.year);
  else if (sort === 'title') papers = [...papers].sort((a, b) => a.title.localeCompare(b.title));
  return papers;
}

function renderList() {
  const filtered = getFilteredData();
  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  if (currentPage > totalPages) currentPage = totalPages;
  const start = (currentPage - 1) * PAGE_SIZE;
  const pageData = filtered.slice(start, start + PAGE_SIZE);

  const listEl = document.getElementById('venueList');
  if (pageData.length === 0) {
    listEl.innerHTML = '<div class="no-results"><div class="icon">🔍</div><p>没有找到匹配的期刊/会议</p></div>';
  } else {
    listEl.innerHTML = pageData.map((v, i) => renderVenueCard(v, start + i)).join('');
  }

  renderPagination(totalPages);
  updateStats();
  renderCharts(filtered);
  renderRanking(filtered);
  renderKeywordCloud(filtered);
}

function renderDeadlineBadge(venue, type) {
  if (type !== '会议') return '';
  const dl = DEADLINES[venue];
  if (!dl) return '';
  const now = new Date();
  const d = new Date(dl + 'T23:59:59');
  const days = Math.ceil((d - now) / (1000 * 60 * 60 * 24));
  if (days < 0) {
    return `<span class="deadline-badge deadline-passed">已截止</span>`;
  }
  return `<span class="deadline-badge deadline-active">⏰ ${days}天</span>`;
}

function renderVenueCard(v, index) {
  const isExpanded = expandedCards.has(v.venue);
  const badgeClass = v.ccfRank === 'A' ? 'ccf-a' : v.ccfRank === 'B' ? 'ccf-b' : 'ccf-c';
  const typeClass = v.type === '期刊' ? 'type-journal' : 'type-conference';
  const typeLabel = v.type === '期刊' ? '期刊' : '会议';

  let paperListHtml = '';
  if (isExpanded) {
    paperListHtml = renderVenuePapers(v);
  }

  return `
    <div class="venue-card ${isExpanded ? 'expanded' : ''}" data-index="${index}">
      <div class="venue-header" onclick="toggleCard('${escapeHtml(v.venue)}')">
        <div class="ccf-badge ${badgeClass}">${v.ccfRank}</div>
        <div class="venue-info">
          <div class="venue-name">
            <span class="venue-link" onclick="event.stopPropagation(); openTrendModal('${escapeHtml(v.venue)}')">${escapeHtml(v.venue)}</span>
            <span class="type-badge ${typeClass}">${typeLabel}</span>
            ${renderDeadlineBadge(v.venue, v.type)}
          </div>
          <div class="venue-fullname">${escapeHtml(v.fullName)}</div>
          <div class="venue-domain">${escapeHtml(v.domain || '')}</div>
        </div>
        <div class="paper-count">${v.papers.length} 篇</div>
        <div class="expand-icon">▼</div>
      </div>
      <div class="paper-list">
        <div class="paper-list-inner">
          ${paperListHtml}
        </div>
      </div>
    </div>
  `;
}

function renderVenuePapers(v) {
  const papers = getVenueFilteredPapers(v);
  const ppSize = PAPER_PAGE_SIZE;
  let pp = venuePaperPages[v.venue] || 1;
  const totalPP = Math.max(1, Math.ceil(papers.length / ppSize));
  if (pp > totalPP) pp = totalPP;
  const start = (pp - 1) * ppSize;
  const pagePapers = papers.slice(start, start + ppSize);

  const currentSort = venuePaperSorts[v.venue] || 'year-desc';

  let html = `
    <div class="paper-toolbar">
      <label>🔍 检索:</label>
      <input class="paper-search-input" data-venue="${escapeHtml(v.venue)}" placeholder="在该会议/期刊内搜索论文..." value="${escapeHtml(venuePaperQueries[v.venue] || '')}" oninput="onVenuePaperSearch(this)" />
      <label>排序:</label>
      <select class="paper-sort-select" data-venue="${escapeHtml(v.venue)}" onchange="onVenuePaperSort(this)">
        <option value="year-desc" ${currentSort==='year-desc'?'selected':''}>年份 ↓</option>
        <option value="year-asc" ${currentSort==='year-asc'?'selected':''}>年份 ↑</option>
        <option value="title" ${currentSort==='title'?'selected':''}>标题</option>
      </select>
      <span class="paper-count-info">共 ${papers.length} 篇匹配</span>
    </div>
  `;

  if (pagePapers.length === 0) {
    html += '<div style="text-align:center;padding:20px;color:var(--text-muted)">没有匹配的论文</div>';
  } else {
    html += pagePapers.map((p, idx) => {
      const pid = `p-${escapeHtml(v.venue)}-${start+idx}`;
      return `
        <div class="paper-item" id="${pid}" onclick="togglePaper('${pid}')">
          <div class="paper-title">${escapeHtml(p.title)}</div>
          <div class="paper-meta">
            <span class="paper-year">${p.year}</span>
            <span class="paper-authors">${escapeHtml(p.authors || '')}</span>
          </div>
          <div class="paper-abstract">
            ${escapeHtml(p.abstract || '')}
            ${(p.keywords && p.keywords.length) ? `<div class="paper-keywords">${p.keywords.map(k => `<span class="keyword-tag">${escapeHtml(k)}</span>`).join('')}</div>` : ''}
          </div>
        </div>
      `;
    }).join('');
  }

  if (papers.length > ppSize) {
    html += '<div class="paper-pagination">';
    html += `<button class="pp-btn ${pp===1?'disabled':''}" onclick="goPaperPage('${escapeHtml(v.venue)}', ${pp-1})">上一页</button>`;
    for (let i = 1; i <= totalPP; i++) {
      if (totalPP > 7 && Math.abs(i - pp) > 1 && i !== 1 && i !== totalPP) {
        if (i === pp - 2 || i === pp + 2) html += '<span style="color:var(--text-muted)">…</span>';
        continue;
      }
      html += `<button class="pp-btn ${i===pp?'active':''}" onclick="goPaperPage('${escapeHtml(v.venue)}', ${i})">${i}</button>`;
    }
    html += `<button class="pp-btn ${pp===totalPP?'disabled':''}" onclick="goPaperPage('${escapeHtml(v.venue)}', ${pp+1})">下一页</button>`;
    html += `<span class="pp-info">${pp}/${totalPP}</span>`;
    html += '</div>';
  }

  return html;
}

function toggleCard(venue) {
  if (expandedCards.has(venue)) {
    expandedCards.delete(venue);
  } else {
    expandedCards.add(venue);
  }
  renderList();
}

function togglePaper(pid) {
  const el = document.getElementById(pid);
  if (el) el.classList.toggle('expanded');
}

function goPaperPage(venue, p) {
  const papers = getVenueFilteredPapers(FL_DATA.find(v => v.venue === venue));
  const totalPP = Math.max(1, Math.ceil(papers.length / PAPER_PAGE_SIZE));
  if (p < 1 || p > totalPP) return;
  venuePaperPages[venue] = p;
  renderList();
}

function renderPagination(totalPages) {
  const el = document.getElementById('pagination');
  if (totalPages <= 1) { el.innerHTML = ''; return; }

  let html = `<button class="page-btn ${currentPage===1?'disabled':''}" onclick="goPage(${currentPage-1})">上一页</button>`;
  for (let i = 1; i <= totalPages; i++) {
    if (totalPages > 7 && Math.abs(i - currentPage) > 2 && i !== 1 && i !== totalPages) {
      if (i === currentPage - 3 || i === currentPage + 3) html += '<span style="color:var(--text-muted)">…</span>';
      continue;
    }
    html += `<button class="page-btn ${i===currentPage?'active':''}" onclick="goPage(${i})">${i}</button>`;
  }
  html += `<button class="page-btn ${currentPage===totalPages?'disabled':''}" onclick="goPage(${currentPage+1})">下一页</button>`;
  html += `<span class="page-info">${currentPage}/${totalPages}</span>`;
  el.innerHTML = html;
}

function goPage(p) {
  const totalPages = Math.ceil(getFilteredData().length / PAGE_SIZE);
  if (p < 1 || p > totalPages) return;
  currentPage = p;
  renderList();
  document.getElementById('venueList').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderCharts(data) {
  const yearCounts = { '2024': 0, '2025': 0, '2026': 0 };
  data.forEach(v => {
    v.papers.forEach(p => {
      if (yearCounts[String(p.year)] !== undefined) yearCounts[String(p.year)]++;
    });
  });
  if (yearChartInstance) yearChartInstance.destroy();
  yearChartInstance = new Chart(document.getElementById('yearChart'), {
    type: 'bar',
    data: {
      labels: ['2024', '2025', '2026'],
      datasets: [{ label: '论文数量', data: [yearCounts['2024'], yearCounts['2025'], yearCounts['2026']], backgroundColor: ['#3b82f6', '#8b5cf6', '#06b6d4'], borderRadius: 8 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: '#94a3b8' }, grid: { display: false } },
        y: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } }
      }
    }
  });

  const aCount = data.filter(v => v.ccfRank === 'A').length;
  const bCount = data.filter(v => v.ccfRank === 'B').length;
  const cCount = data.filter(v => v.ccfRank === 'C').length;
  if (pieChartInstance) pieChartInstance.destroy();
  pieChartInstance = new Chart(document.getElementById('pieChart'), {
    type: 'doughnut',
    data: {
      labels: ['A类', 'B类', 'C类'],
      datasets: [{ data: [aCount, bCount, cCount], backgroundColor: ['#ef4444', '#f59e0b', '#10b981'], borderWidth: 0 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { position: 'bottom', labels: { color: '#94a3b8', padding: 16 } } },
      cutout: '55%'
    }
  });

  const jCount = data.filter(v => v.type === '期刊').length;
  const cConf = data.filter(v => v.type === '会议').length;
  if (typeChartInstance) typeChartInstance.destroy();
  typeChartInstance = new Chart(document.getElementById('typeChart'), {
    type: 'doughnut',
    data: {
      labels: ['期刊', '会议'],
      datasets: [{ data: [jCount, cConf], backgroundColor: ['#8b5cf6', '#06b6d4'], borderWidth: 0 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { position: 'bottom', labels: { color: '#94a3b8', padding: 16 } } },
      cutout: '55%'
    }
  });
}

function renderRanking(data) {
  const sorted = [...data].sort((a, b) => b.papers.length - a.papers.length).slice(0, 10);
  const maxCount = sorted.length > 0 ? sorted[0].papers.length : 1;
  const el = document.getElementById('rankingList');
  el.innerHTML = sorted.map((v, i) => {
    const rankClass = i < 3 ? `top${i+1}` : '';
    const barWidth = (v.papers.length / maxCount * 100).toFixed(0);
    return `
      <div class="ranking-item">
        <div class="ranking-rank ${rankClass}">${i+1}</div>
        <div class="ranking-name">${escapeHtml(v.venue)} <span style="color:var(--text-muted);font-size:0.75rem">(${v.ccfRank})</span></div>
        <div class="ranking-count">${v.papers.length}篇</div>
        <div class="ranking-bar"><div class="ranking-bar-fill" style="width:${barWidth}%"></div></div>
      </div>
    `;
  }).join('');
}

function renderKeywordCloud(data) {
  const kwCounts = {};
  data.forEach(v => {
    v.papers.forEach(p => {
      if (p.keywords) {
        p.keywords.forEach(k => {
          kwCounts[k] = (kwCounts[k] || 0) + 1;
        });
      }
    });
  });
  const sorted = Object.entries(kwCounts).sort((a, b) => b[1] - a[1]).slice(0, 30);
  const el = document.getElementById('keywordCloud');
  el.innerHTML = sorted.map(([k, c]) =>
    `<span class="keyword-cloud-item" onclick="searchByKeyword('${escapeHtml(k)}')">${escapeHtml(k)}<span class="count">${c}</span></span>`
  ).join('');
}

function searchByKeyword(keyword) {
  document.getElementById('searchInput').value = keyword;
  searchQuery = keyword;
  currentPage = 1;
  renderList();
}

// ===== Trend Modal =====

function openTrendModal(venue) {
  const v = FL_DATA.find(x => x.venue === venue);
  if (!v) return;

  const yearCounts = { '2024': 0, '2025': 0, '2026': 0 };
  v.papers.forEach(p => {
    if (yearCounts[String(p.year)] !== undefined) yearCounts[String(p.year)]++;
  });

  document.getElementById('modalTitle').textContent = `${venue} 论文发表趋势`;
  const dl = DEADLINES[venue];
  const dlEl = document.getElementById('modalDeadlineInfo');
  if (dl) {
    const now = new Date();
    const d = new Date(dl + 'T23:59:59');
    const days = Math.ceil((d - now) / (1000 * 60 * 60 * 24));
    if (days >= 0) {
      dlEl.innerHTML = `<span style="color:var(--accent-red);font-weight:700">截稿倒计时: ${days} 天</span> &nbsp;|&nbsp; 截稿日期: ${dl}`;
    } else {
      dlEl.innerHTML = `<span style="color:var(--text-muted)">已截止 &nbsp;|&nbsp; 截稿日期: ${dl}</span>`;
    }
  } else {
    dlEl.innerHTML = v.type === '会议' ? '暂无截稿日期信息' : '期刊接受滚动投稿';
  }

  if (trendChartInstance) trendChartInstance.destroy();
  trendChartInstance = new Chart(document.getElementById('trendChart'), {
    type: 'bar',
    data: {
      labels: ['2024', '2025', '2026'],
      datasets: [{ label: '论文数量', data: [yearCounts['2024'], yearCounts['2025'], yearCounts['2026']], backgroundColor: ['#3b82f6', '#8b5cf6', '#06b6d4'], borderRadius: 8 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: '#94a3b8' }, grid: { display: false } },
        y: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' }, beginAtZero: true }
      }
    }
  });

  document.getElementById('trendModal').classList.add('active');
}

function closeTrendModal(e) {
  if (e && e.target !== document.getElementById('trendModal')) return;
  document.getElementById('trendModal').classList.remove('active');
}

// ===== Calendar Widget =====

let calendarIndex = 0;
const calendarConfs = Object.entries(DEADLINES).map(([name, date]) => ({ name, date })).sort((a, b) => new Date(a.date) - new Date(b.date));

function updateCalendar() {
  const now = new Date();
  const dateStr = now.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', weekday: 'short' });
  document.getElementById('calendarDate').textContent = dateStr;

  if (calendarConfs.length === 0) return;

  // Find next upcoming
  let idx = calendarConfs.findIndex(c => new Date(c.date + 'T23:59:59') > now);
  if (idx < 0) idx = 0;
  if (calendarIndex < 0 || calendarIndex >= calendarConfs.length) calendarIndex = idx;

  const conf = calendarConfs[calendarIndex];
  const d = new Date(conf.date + 'T23:59:59');
  const days = Math.ceil((d - now) / (1000 * 60 * 60 * 24));

  document.getElementById('calendarConfName').textContent = conf.name;
  if (days >= 0) {
    document.getElementById('calendarConfDate').textContent = `截稿: ${conf.date} · 剩余 ${days} 天`;
    document.getElementById('countdownDays').textContent = days;
    document.getElementById('countdownDays').style.color = days <= 30 ? 'var(--accent-red)' : 'var(--accent-green)';
    document.getElementById('countdownRing').style.stroke = days <= 30 ? 'var(--accent-red)' : 'var(--accent-green)';
  } else {
    document.getElementById('calendarConfDate').textContent = `截稿: ${conf.date} · 已截止`;
    document.getElementById('countdownDays').textContent = '0';
    document.getElementById('countdownDays').style.color = 'var(--text-muted)';
    document.getElementById('countdownRing').style.stroke = 'var(--text-muted)';
  }

  // Update ring progress (max 180 days for full ring)
  const maxDays = 180;
  const progress = Math.max(0, Math.min(1, days / maxDays));
  const offset = 264 * (1 - progress);
  document.getElementById('countdownRing').style.strokeDashoffset = offset;

  // Render nav
  const navEl = document.getElementById('calendarNav');
  navEl.innerHTML = `
    <button class="calendar-nav-btn ${calendarIndex===0?'disabled':''}" onclick="changeCalendar(-1)">上一个</button>
    <button class="calendar-nav-btn active" onclick="resetCalendar()">下一个截止</button>
    <button class="calendar-nav-btn ${calendarIndex===calendarConfs.length-1?'disabled':''}" onclick="changeCalendar(1)">下一个</button>
  `;
}

function changeCalendar(dir) {
  calendarIndex += dir;
  if (calendarIndex < 0) calendarIndex = 0;
  if (calendarIndex >= calendarConfs.length) calendarIndex = calendarConfs.length - 1;
  updateCalendar();
}

function resetCalendar() {
  const now = new Date();
  const idx = calendarConfs.findIndex(c => new Date(c.date + 'T23:59:59') > now);
  calendarIndex = idx >= 0 ? idx : 0;
  updateCalendar();
}

// ===== Event Handlers =====

function onVenuePaperSearch(input) {
  const venue = input.getAttribute('data-venue');
  venuePaperQueries[venue] = input.value;
  venuePaperPages[venue] = 1;
  renderList();
  setTimeout(() => {
    const newInput = Array.from(document.querySelectorAll('.paper-search-input')).find(el => el.dataset.venue === venue);
    if (newInput) {
      newInput.focus();
      newInput.setSelectionRange(newInput.value.length, newInput.value.length);
    }
  }, 0);
}

function onVenuePaperSort(select) {
  const venue = select.getAttribute('data-venue');
  venuePaperSorts[venue] = select.value;
  venuePaperPages[venue] = 1;
  renderList();
}

document.querySelectorAll('#navTabs .nav-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('#navTabs .nav-tab').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
    currentTab = tab.dataset.tab;
    currentPage = 1;
    renderList();
  });
});

document.querySelectorAll('#yearTabs .nav-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('#yearTabs .nav-tab').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
    yearFilter = tab.dataset.year;
    currentPage = 1;
    expandedCards.clear();
    renderList();
  });
});

document.getElementById('domainFilter').addEventListener('change', e => {
  currentDomain = e.target.value;
  currentPage = 1;
  renderList();
});

document.getElementById('searchInput').addEventListener('input', e => {
  searchQuery = e.target.value;
  currentPage = 1;
  renderList();
});

document.getElementById('sortSelect').addEventListener('change', e => {
  currentSort = e.target.value;
  currentPage = 1;
  renderList();
});

// Initial render
renderList();
updateCalendar();
setInterval(updateCalendar, 60000);
