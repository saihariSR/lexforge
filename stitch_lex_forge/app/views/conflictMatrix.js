/**
 * Screen 4: Conflict Matrix View
 * Matches lexforge_conflict_matrix/code.html with severity filtering and
 * working links to Compliance Architecture.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderConflictMatrix(state) {
    const { CONFLICTS } = LexForge.DATA;
    const { escapeHtml } = LexForge.store;
    const filter = state.conflictFilter || 'all';

    const filters = [
      { id: 'all', label: `All Conflicts (${CONFLICTS.length})` },
      { id: 'critical', label: 'Direct Conflict (Critical)' },
      { id: 'conditional', label: 'Conditional Overlap' },
    ];

    const filterButtons = filters
      .map((f) => {
        const active = filter === f.id;
        const cls = active
          ? 'bg-secondary-container text-on-secondary-container border-primary/60'
          : 'bg-surface-container text-on-surface-variant border-outline-variant hover:bg-surface-container-high hover:text-on-surface';
        return `
          <button
            type="button"
            data-action="filter-conflicts"
            data-filter="${f.id}"
            class="px-3 py-1.5 rounded border font-label text-label-lg transition-colors duration-state-change cursor-pointer ${cls}"
          >
            ${escapeHtml(f.label)}
          </button>
        `;
      })
      .join('');

    const visibleConflicts =
      filter === 'all' ? CONFLICTS : CONFLICTS.filter((c) => c.severity === filter);

    const conflictCards =
      visibleConflicts.length > 0
        ? visibleConflicts
            .map((cnf) => {
              const isCritical = cnf.severity === 'critical';
              const badgeId = isCritical ? 'badge-error' : 'badge-warning';
              const badgeVariant = isCritical ? 'error' : 'warning';
              const badgeBg = isCritical
                ? 'bg-error-container text-on-error-container'
                : 'bg-warning-container text-on-warning-container';
              const badgeIcon = isCritical ? 'error' : 'warning';

              const resolutionBlock = cnf.hasExplanationGrid
                ? `
                  <div class="grid grid-cols-1 lg:grid-cols-2 gap-gutter-md pt-gutter-xs">
                    <div class="flex flex-col gap-1">
                      <span class="font-label text-label-sm uppercase text-on-surface-variant">Conflict Explanation (Illustrative)</span>
                      <p class="font-body text-body-md text-on-surface-variant text-pretty">
                        ${escapeHtml(cnf.explanation)}
                      </p>
                    </div>
                    <div class="bg-success-container/30 border border-success/40 rounded p-gutter-md flex flex-col gap-1">
                      <div class="flex items-center justify-between gap-2">
                        <span class="font-label text-label-sm uppercase text-success">Proposed Technical Resolution</span>
                        <a href="#/compliance-architecture" class="font-label text-label-sm text-primary hover:underline">View in Architecture →</a>
                      </div>
                      <p class="font-body text-body-md text-on-surface text-pretty">
                        ${escapeHtml(cnf.resolution)}
                      </p>
                    </div>
                  </div>
                `
                : `
                  <div class="bg-success-container/30 border border-success/40 rounded p-gutter-md flex flex-col gap-1">
                    <div class="flex items-center justify-between gap-2">
                      <span class="font-label text-label-sm uppercase text-success">Proposed Technical Resolution</span>
                      <a href="#/compliance-architecture" class="font-label text-label-sm text-primary hover:underline">View in Architecture →</a>
                    </div>
                    <p class="font-body text-body-md text-on-surface text-pretty">
                      ${escapeHtml(cnf.resolution)}
                    </p>
                  </div>
                `;

              return `
                <article class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
                  <header class="flex flex-wrap items-center justify-between gap-gutter-sm border-b border-outline-variant pb-gutter-sm">
                    <div class="flex items-center gap-gutter-sm">
                      <span class="font-mono text-mono-md text-primary">${escapeHtml(cnf.id)}</span>
                      <h2 class="font-headline text-headline-md text-on-surface">${escapeHtml(cnf.title)}</h2>
                    </div>
                    <span data-component-id="${badgeId}" data-component-type="badge" data-component-variant="${badgeVariant}" role="status" class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm ${badgeBg}">
                      <span class="material-symbols-outlined text-[14px]" aria-hidden="true">${badgeIcon}</span>
                      <span data-design-text-token="label-sm" class="font-label text-label-sm">${escapeHtml(cnf.severityLabel)}</span>
                    </span>
                  </header>

                  <div class="grid grid-cols-1 lg:grid-cols-2 gap-gutter-md">
                    <div class="bg-surface-container-low border border-outline-variant rounded p-gutter-md flex flex-col gap-2">
                      <div class="flex items-center justify-between gap-2">
                        <span class="font-mono text-mono-sm ${cnf.leftClass}">${escapeHtml(cnf.leftClause)}</span>
                        <span class="font-label text-label-sm text-on-surface-variant">${escapeHtml(cnf.leftRegion)}</span>
                      </div>
                      <p class="font-body text-body-md text-on-surface">${escapeHtml(cnf.leftText)}</p>
                    </div>

                    <div class="bg-surface-container-low border border-outline-variant rounded p-gutter-md flex flex-col gap-2">
                      <div class="flex items-center justify-between gap-2">
                        <span class="font-mono text-mono-sm ${cnf.rightClass}">${escapeHtml(cnf.rightClause)}</span>
                        <span class="font-label text-label-sm text-on-surface-variant">${escapeHtml(cnf.rightRegion)}</span>
                      </div>
                      <p class="font-body text-body-md text-on-surface">${escapeHtml(cnf.rightText)}</p>
                    </div>
                  </div>

                  ${resolutionBlock}
                </article>
              `;
            })
            .join('')
        : LexForge.shell.renderEmptyState({
            title: 'No Conflicts Match This Filter',
            message: 'Try clearing the severity filter to view all illustrative cross-jurisdictional conflicts.',
            actionLabel: 'Show All Conflicts',
            actionAttr: 'data-action="filter-conflicts" data-filter="all"',
          });

    return `
      <div class="flex flex-wrap items-center justify-between gap-gutter-md">
        <div class="flex flex-wrap items-center gap-gutter-sm" role="group" aria-label="Filter conflicts by severity">
          ${filterButtons}
        </div>
        <a href="#/policy-specification" class="inline-flex items-center gap-1.5 font-label text-label-lg text-primary hover:underline">
          <span>View Generated Policy Spec</span>
          <span class="material-symbols-outlined text-[16px]" aria-hidden="true">arrow_forward</span>
        </a>
      </div>

      <section class="flex flex-col gap-gutter-lg">
        ${conflictCards}
      </section>
    `;
  }

  LexForge.views = LexForge.views || {};
  LexForge.views.conflictMatrix = renderConflictMatrix;
})(window);
