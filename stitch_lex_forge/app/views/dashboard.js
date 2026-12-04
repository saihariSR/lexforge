/**
 * Screen 1: Dashboard View
 * Matches lexforge_dashboard/code.html layout, KPIs, progress chart, SVG donut,
 * Priority Matter card, and Recent Analysis History table.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderDashboard(state) {
    const { DASHBOARD_DATA, MATTERS } = LexForge.DATA;
    const { escapeHtml, getActiveMatter } = LexForge.store;
    const activeMatter = getActiveMatter();

    const kpiCards = DASHBOARD_DATA.kpis
      .map(
        (kpi) => `
      <article data-component-id="card-elevated" data-component-type="card" data-component-variant="elevated" class="h-full bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col justify-between gap-gutter-sm">
        <header class="flex items-center justify-between gap-gutter-xs">
          <h2 data-design-text-token="${kpi.titleToken}" class="font-title text-title-md text-on-surface-variant">${escapeHtml(kpi.label)}</h2>
          <span class="material-symbols-outlined ${kpi.iconClass} text-[20px] shrink-0" aria-hidden="true">${kpi.icon}</span>
        </header>
        <div class="flex flex-col gap-1">
          <p data-design-text-token="display-lg" class="font-display text-display-lg text-on-surface tabular-nums">${escapeHtml(kpi.value)}</p>
          <p data-design-text-token="body-sm" class="font-body text-body-sm ${kpi.subtextClass}">${escapeHtml(kpi.subtext)}</p>
        </div>
      </article>
    `
      )
      .join('');

    const barsHtml = DASHBOARD_DATA.frameworkCoverage
      .map(
        (fw) => `
      <div class="flex flex-col gap-1.5">
        <div class="flex items-center justify-between text-body-sm">
          <span class="font-label text-label-lg text-on-surface">${escapeHtml(fw.name)}</span>
          <span class="font-mono text-mono-sm ${fw.textTone} tabular-nums">${escapeHtml(fw.label)}</span>
        </div>
        <div class="w-full h-2.5 rounded-full bg-surface-container-highest overflow-hidden">
          <div class="h-full ${fw.barTone} rounded-full" style="width: ${fw.pct}%"></div>
        </div>
      </div>
    `
      )
      .join('');

    const donutLegend = DASHBOARD_DATA.donutBreakdown
      .map(
        (item) => `
      <div class="flex items-center gap-2 text-body-sm text-on-surface-variant">
        <span class="w-2.5 h-2.5 rounded-full ${item.dotClass}"></span>
        <span>${escapeHtml(item.label)}</span>
      </div>
    `
      )
      .join('');

    const tableRows = MATTERS.map((matter) => {
      const isSelected = matter.id === state.activeMatterId;
      const toneBadge =
        matter.statusTone === 'error'
          ? 'bg-error-container text-on-error-container'
          : matter.statusTone === 'warning'
          ? 'bg-warning-container text-on-warning-container'
          : 'bg-success-container text-on-success-container';

      return `
        <tr
          data-action="select-matter"
          data-matter-id="${escapeHtml(matter.id)}"
          class="cursor-pointer transition-colors duration-state-change ${
            isSelected ? 'bg-surface-container-high/80' : 'hover:bg-surface-container-high'
          }"
        >
          <td class="px-gutter-md py-3.5">
            <span data-design-text-token="mono-md" class="font-mono text-mono-md text-primary tabular-nums">${escapeHtml(matter.id)}</span>
          </td>
          <td class="px-gutter-md py-3.5">
            <div class="flex items-center gap-2">
              <span data-design-text-token="body-md" class="font-body text-body-md text-on-surface">${escapeHtml(matter.fullName)}</span>
              ${
                isSelected
                  ? '<span class="font-mono text-mono-sm px-1.5 py-0.5 rounded-sm bg-secondary-container text-on-secondary-container">Active</span>'
                  : ''
              }
            </div>
          </td>
          <td class="px-gutter-md py-3.5"><span data-design-text-token="body-sm" class="font-body text-body-sm text-on-surface-variant">${escapeHtml(matter.jurisdictions)}</span></td>
          <td class="px-gutter-md py-3.5"><span data-design-text-token="label-sm" class="font-label text-label-sm px-2.5 py-1 rounded-sm ${toneBadge} tabular-nums">${escapeHtml(matter.statusLabel)}</span></td>
          <td class="px-gutter-md py-3.5"><span data-design-text-token="mono-sm" class="font-mono text-mono-sm text-on-surface-variant tabular-nums">${escapeHtml(matter.updated)}</span></td>
        </tr>
      `;
    }).join('');

    return `
      <!-- Overview KPI Cards -->
      <section aria-label="Compliance Overview Metrics" class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-gutter-md items-stretch">
        ${kpiCards}
      </section>

      <!-- Regulatory Compliance Overview + Priority Matter -->
      <section class="grid grid-cols-1 xl:grid-cols-3 gap-gutter-lg items-stretch">
        <article class="xl:col-span-2 bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
          <header class="flex flex-wrap items-center justify-between gap-gutter-sm">
            <div>
              <h2 class="font-headline text-headline-md text-on-surface">Regulatory Compliance Overview</h2>
              <p class="font-body text-body-sm text-on-surface-variant">Illustrative conflict density &amp; mitigation coverage across sample frameworks (Unverified Demo)</p>
            </div>
            <span class="font-mono text-mono-sm text-on-surface-variant px-2.5 py-1 rounded bg-surface-container-high border border-outline-variant">Q4 2026 (Demo)</span>
          </header>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-lg items-center pt-gutter-sm">
            <div class="flex flex-col gap-3">
              ${barsHtml}
            </div>

            <div class="bg-surface-container-low border border-outline-variant rounded-md p-gutter-md flex items-center gap-gutter-md">
              <svg width="96" height="96" viewBox="0 0 96 96" class="shrink-0" aria-hidden="true">
                <circle cx="48" cy="48" r="36" fill="none" stroke="#2F3444" stroke-width="10"></circle>
                <circle cx="48" cy="48" r="36" fill="none" stroke="#2563EB" stroke-width="10" stroke-dasharray="160 226" stroke-dashoffset="0" transform="rotate(-90 48 48)"></circle>
                <circle cx="48" cy="48" r="36" fill="none" stroke="#FCD34D" stroke-width="10" stroke-dasharray="42 226" stroke-dashoffset="-160" transform="rotate(-90 48 48)"></circle>
                <circle cx="48" cy="48" r="36" fill="none" stroke="#FFB4AB" stroke-width="10" stroke-dasharray="24 226" stroke-dashoffset="-202" transform="rotate(-90 48 48)"></circle>
                <text x="48" y="52" text-anchor="middle" fill="#E1E2ED" font-family="Archivo" font-size="16" font-weight="700">86%</text>
              </svg>
              <div class="flex flex-col gap-2">
                <span class="font-title text-title-md text-on-surface">Sample Readiness</span>
                ${donutLegend}
              </div>
            </div>
          </div>
        </article>

        <!-- Priority Matter Card -->
        <article class="bg-gradient-to-br from-surface-container to-secondary-container border border-outline-variant rounded-md p-gutter-lg flex flex-col justify-between gap-gutter-md">
          <div class="flex flex-col gap-gutter-sm">
            <span class="inline-flex self-start items-center gap-1.5 px-2.5 py-1 rounded-sm bg-surface-container-low text-primary font-mono text-mono-sm">Selected Sample Matter · ${escapeHtml(activeMatter.id)}</span>
            <h2 class="font-headline text-headline-md text-on-surface">${escapeHtml(activeMatter.fullName)}</h2>
            <p class="font-body text-body-md text-on-surface-variant text-pretty">
              ${escapeHtml(activeMatter.summary)}
            </p>
          </div>
          <div class="flex flex-col gap-gutter-sm">
            <a href="#/conflict-matrix" class="inline-flex items-center justify-center gap-gutter-sm px-gutter-md py-2.5 rounded bg-primary-container text-on-primary-container hover:bg-surface-container-high transition-colors duration-state-change">
              <span class="font-label text-label-lg">Inspect Conflict Matrix</span>
              <span class="material-symbols-outlined text-[18px]" aria-hidden="true">arrow_forward</span>
            </a>
            <a href="#/compliance-architecture" class="inline-flex items-center justify-center gap-gutter-sm px-gutter-md py-2.5 rounded bg-surface-container-low text-on-surface border border-outline-variant hover:bg-surface-container-high transition-colors duration-state-change">
              <span class="font-label text-label-lg">View Target Architecture</span>
            </a>
          </div>
        </article>
      </section>

      <!-- Recent Analysis History Table -->
      <section class="flex flex-col gap-gutter-sm">
        <div class="flex flex-wrap items-center justify-between gap-gutter-sm">
          <h2 class="font-headline text-headline-md text-on-surface">Recent Analysis History (Illustrative)</h2>
          <span class="font-body text-body-sm text-on-surface-variant">Click a row to set Active Matter · Showing 4 illustrative records</span>
        </div>
        <div class="w-full overflow-x-auto">
          <div data-component-id="table-standard" data-component-type="table" data-component-variant="standard" class="w-full bg-surface-container border border-outline-variant rounded-md overflow-hidden">
            <table class="w-full text-left border-collapse">
              <thead class="bg-surface-container-high border-b border-outline-variant">
                <tr>
                  <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Analysis ID</span></th>
                  <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Product Feature</span></th>
                  <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Jurisdictions</span></th>
                  <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Sample Status</span></th>
                  <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Updated</span></th>
                </tr>
              </thead>
              <tbody class="divide-y divide-outline-variant">
                ${tableRows}
              </tbody>
            </table>
          </div>
        </div>
      </section>
    `;
  }

  LexForge.views = LexForge.views || {};
  LexForge.views.dashboard = renderDashboard;
})(window);
