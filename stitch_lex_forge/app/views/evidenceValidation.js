/**
 * Screen 8: Evidence Validation View
 * Matches lexforge_evidence_validation/code.html while enforcing Data Integrity Rules:
 * explicitly states that corpus verification has NOT been run in Phase 1 and labels
 * sample match/verification badges as illustrative demonstration states.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderEvidenceValidation(state) {
    const { EVIDENCE_VALIDATION_DATA } = LexForge.DATA;
    const { escapeHtml } = LexForge.store;
    const filter = state.evidenceFilter || 'all';

    const kpisHtml = EVIDENCE_VALIDATION_DATA.kpis
      .map(
        (kpi) => `
      <article data-component-id="card-elevated" data-component-type="card" data-component-variant="elevated" class="h-full bg-surface-container border border-outline-variant rounded-md p-gutter-md flex flex-col justify-between gap-gutter-sm">
        <header class="flex items-center justify-between gap-gutter-xs">
          <h2 data-design-text-token="label-sm" class="font-label text-label-sm text-on-surface-variant">${escapeHtml(kpi.label)}</h2>
          <span class="material-symbols-outlined ${kpi.iconClass} text-[18px] shrink-0" aria-hidden="true">${kpi.icon}</span>
        </header>
        <div class="flex flex-col gap-1">
          <p data-design-text-token="display-lg" class="font-display text-display-lg ${kpi.valueClass} tabular-nums">${escapeHtml(kpi.value)}</p>
          <p data-design-text-token="body-sm" class="font-body text-body-sm text-on-surface-variant">${escapeHtml(kpi.subtext)}</p>
        </div>
      </article>
    `
      )
      .join('');

    const comparisonHtml = EVIDENCE_VALIDATION_DATA.comparisonCards
      .map(
        (card) => `
      <article class="h-full bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
        <header class="flex flex-wrap items-center justify-between gap-gutter-sm border-b border-outline-variant pb-gutter-sm">
          <div class="flex flex-col gap-0.5">
            <span class="font-mono text-mono-sm ${card.sourceTone}">${escapeHtml(card.source)}</span>
            <span class="font-body text-body-sm text-on-surface-variant">${escapeHtml(card.claimMeta)}</span>
          </div>
          <span role="status" class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm ${card.badgeClass}">
            <span class="material-symbols-outlined text-[14px]" aria-hidden="true">${card.badgeIcon}</span>
            <span data-design-text-token="label-sm" class="font-label text-label-sm">${escapeHtml(card.badge)}</span>
          </span>
        </header>

        <div class="flex flex-col gap-gutter-sm">
          <div class="bg-surface-container-lowest border border-outline-variant rounded p-3 flex flex-col gap-1">
            <span class="font-label text-label-sm uppercase text-on-surface-variant">Sample Statutory Quotation (Illustrative)</span>
            <p class="font-mono text-mono-sm text-on-surface leading-relaxed">${escapeHtml(card.quote)}</p>
          </div>
          <div class="bg-surface-container-low border ${card.claimBorderClass} rounded p-3 flex flex-col gap-1">
            <span class="font-label text-label-sm uppercase ${card.claimLabelClass}">${escapeHtml(card.claimLabel)}</span>
            <p class="font-body text-body-md text-on-surface text-pretty">${escapeHtml(card.claimText)}</p>
          </div>
        </div>
      </article>
    `
      )
      .join('');

    const filterTabs = [
      { id: 'all', label: `All (${EVIDENCE_VALIDATION_DATA.auditRows.length})` },
      { id: 'matched', label: 'Demo: Matched' },
      { id: 'insufficient', label: 'Demo: Insufficient' },
      { id: 'rejected', label: 'Demo: Rejected' },
    ];

    const filterButtons = filterTabs
      .map((tab) => {
        const active = filter === tab.id;
        const cls = active
          ? 'bg-secondary-container text-on-secondary-container border-primary/60'
          : 'bg-surface-container text-on-surface-variant border-outline-variant hover:bg-surface-container-high hover:text-on-surface';
        return `
          <button
            type="button"
            data-action="filter-evidence"
            data-filter="${tab.id}"
            class="px-3 py-1.5 rounded border font-label text-label-sm transition-colors duration-state-change cursor-pointer ${cls}"
          >
            ${escapeHtml(tab.label)}
          </button>
        `;
      })
      .join('');

    const visibleRows =
      filter === 'all'
        ? EVIDENCE_VALIDATION_DATA.auditRows
        : EVIDENCE_VALIDATION_DATA.auditRows.filter((r) => r.statusKey === filter);

    const tableSection =
      visibleRows.length > 0
        ? `
          <div class="w-full overflow-x-auto">
            <div data-component-id="table-standard" data-component-type="table" data-component-variant="standard" class="w-full bg-surface-container border border-outline-variant rounded-md overflow-hidden">
              <table class="w-full text-left border-collapse">
                <thead class="bg-surface-container-high border-b border-outline-variant">
                  <tr>
                    <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Claim ID</span></th>
                    <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Sample Source &amp; Section</span></th>
                    <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Sample Claim Summary</span></th>
                    <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Demo Match</span></th>
                    <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Demo Status</span></th>
                    <th scope="col" class="px-gutter-md py-3"><span data-design-text-token="label-sm" class="font-label text-label-sm uppercase text-on-surface-variant">Rights</span></th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-outline-variant">
                  ${visibleRows
                    .map(
                      (row) => `
                    <tr class="hover:bg-surface-container-high transition-colors duration-state-change">
                      <td class="px-gutter-md py-3.5"><span class="font-mono text-mono-md text-primary tabular-nums">${escapeHtml(row.id)}</span></td>
                      <td class="px-gutter-md py-3.5"><span class="font-mono text-mono-sm text-on-surface">${escapeHtml(row.source)}</span></td>
                      <td class="px-gutter-md py-3.5"><span class="font-body text-body-md text-on-surface">${escapeHtml(row.summary)}</span></td>
                      <td class="px-gutter-md py-3.5"><span class="font-mono text-mono-sm ${row.matchClass} tabular-nums">${escapeHtml(row.match)}</span></td>
                      <td class="px-gutter-md py-3.5"><span class="font-label text-label-sm px-2.5 py-1 rounded-sm ${row.statusClass}">${escapeHtml(row.statusLabel)}</span></td>
                      <td class="px-gutter-md py-3.5"><span class="font-label text-label-sm ${row.rightsClass}">${escapeHtml(row.rights)}</span></td>
                    </tr>
                  `
                    )
                    .join('')}
                </tbody>
              </table>
            </div>
          </div>
        `
        : LexForge.shell.renderEmptyState({
            title: 'No Audit Rows Match This Filter',
            message: 'Reset the validation status filter to inspect all illustrative audit records.',
            actionLabel: 'Show All Rows',
            actionAttr: 'data-action="filter-evidence" data-filter="all"',
          });

    return `
      <!-- Phase 1 Corpus Verification Notice -->
      <div role="note" class="bg-info-container/40 border border-info/40 rounded-md px-gutter-md py-3 flex flex-wrap items-center justify-between gap-gutter-sm">
        <div class="flex items-center gap-2 text-on-surface">
          <span class="material-symbols-outlined text-info text-[18px]" aria-hidden="true">policy</span>
          <span class="font-body text-body-sm">
            <strong>Demonstration Preview Only:</strong> Citation verification against an authoritative statutory corpus has not been executed in Phase 1. All match scores and statuses below are illustrative UI placeholders.
          </span>
        </div>
        <span class="font-mono text-mono-sm text-info">Corpus Check: Not Connected</span>
      </div>

      <!-- Validation Summary KPIs -->
      <section aria-label="Evidence Validation Metrics" class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-gutter-md items-stretch">
        ${kpisHtml}
      </section>

      <!-- Exact Quotation Matching Results -->
      <section class="flex flex-col gap-gutter-md">
        <div class="flex flex-wrap items-center justify-between gap-gutter-sm">
          <div>
            <h2 class="font-headline text-headline-md text-on-surface">Illustrative Quotation Matching Preview</h2>
            <p class="font-body text-body-sm text-on-surface-variant">Side-by-side layout preview of sample source excerpts against generated compliance claims (Unverified Demo).</p>
          </div>
          <span class="font-mono text-mono-sm text-primary px-2.5 py-1 rounded-sm bg-surface-container border border-outline-variant tabular-nums">85.7% Sample Match Demo (Unverified)</span>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-gutter-md items-stretch">
          ${comparisonHtml}
        </div>
      </section>

      <!-- Detailed Evidence Audit Table -->
      <section class="flex flex-col gap-gutter-sm">
        <div class="flex flex-wrap items-center justify-between gap-gutter-sm">
          <div>
            <h2 class="font-headline text-headline-md text-on-surface">Detailed Evidence Audit Table (Illustrative)</h2>
            <span class="font-body text-body-sm text-on-surface-variant">Showing ${visibleRows.length} of ${EVIDENCE_VALIDATION_DATA.auditRows.length} illustrative validation records (not verified legal findings)</span>
          </div>
          <div class="flex flex-wrap items-center gap-gutter-xs" role="group" aria-label="Filter evidence audit rows">
            ${filterButtons}
          </div>
        </div>

        ${tableSection}
      </section>
    `;
  }

  LexForge.views = LexForge.views || {};
  LexForge.views.evidenceValidation = renderEvidenceValidation;
})(window);
