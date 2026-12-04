/**
 * Screen 3: Regulatory Mapping View
 * Matches lexforge_regulatory_mapping/code.html with interactive framework filter strip
 * and clearly watermarked illustrative statutory excerpt cards.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderRegulatoryMapping(state) {
    const { REGULATORY_MAPPING_DATA } = LexForge.DATA;
    const { escapeHtml } = LexForge.store;
    const filter = state.mappingFilter || 'all';

    const summaryCards = REGULATORY_MAPPING_DATA.summaryCards
      .map((card) => {
        const isSelected = filter === card.id;
        const borderClass = isSelected ? 'border-primary bg-surface-container-high' : 'border-outline-variant bg-surface-container hover:bg-surface-container-high';
        return `
          <button
            type="button"
            data-action="filter-mapping"
            data-framework-id="${card.id}"
            aria-pressed="${isSelected ? 'true' : 'false'}"
            class="text-left h-full border ${borderClass} rounded-md p-gutter-md flex flex-col gap-1.5 transition-colors duration-state-change cursor-pointer"
          >
            <div class="flex items-center justify-between gap-2 w-full">
              <span class="font-mono text-mono-sm ${card.codeClass}">${escapeHtml(card.code)}</span>
              <span class="font-label text-label-sm px-2 py-0.5 rounded-sm ${card.badgeClass}">${escapeHtml(card.triggers)}</span>
            </div>
            <h2 class="font-title text-title-md text-on-surface">${escapeHtml(card.title)}</h2>
            <p class="font-body text-body-sm text-on-surface-variant">${escapeHtml(card.detail)}</p>
          </button>
        `;
      })
      .join('');

    const visibleEvidence =
      filter === 'all'
        ? REGULATORY_MAPPING_DATA.evidenceCards
        : REGULATORY_MAPPING_DATA.evidenceCards.filter((item) => item.frameworkId === filter);

    const evidenceHtml =
      visibleEvidence.length > 0
        ? visibleEvidence
            .map(
              (item) => `
          <article class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
            <header class="flex flex-wrap items-center justify-between gap-gutter-sm border-b border-outline-variant pb-gutter-sm">
              <div class="flex items-center gap-gutter-sm">
                <span class="font-mono text-mono-md ${item.badgeColor} bg-surface-container-high px-2.5 py-1 rounded-sm">${escapeHtml(item.badge)}</span>
                <h3 class="font-headline text-headline-md text-on-surface">${escapeHtml(item.title)}</h3>
              </div>
              <span class="font-label text-label-sm px-2.5 py-1 rounded-sm bg-info-container text-on-info-container">${escapeHtml(item.tag)}</span>
            </header>

            <div class="grid grid-cols-1 lg:grid-cols-2 gap-gutter-lg">
              <div class="bg-surface-container-lowest border border-outline-variant rounded p-gutter-md flex flex-col gap-gutter-xs">
                <span class="font-label text-label-sm uppercase text-on-surface-variant">Illustrative Sample Text (Not Corpus-Verified)</span>
                <blockquote class="font-mono text-mono-sm text-on-surface leading-relaxed">
                  ${escapeHtml(item.quote)}
                </blockquote>
                <span class="font-body text-body-sm text-outline pt-1">${escapeHtml(item.source)}</span>
              </div>

              <div class="flex flex-col justify-between gap-gutter-md">
                <div class="flex flex-col gap-1">
                  <span class="font-label text-label-sm uppercase text-on-surface-variant">Illustrative Applicability Notes</span>
                  <p class="font-body text-body-md text-on-surface text-pretty">
                    ${escapeHtml(item.explanation)}
                  </p>
                </div>
                <div class="flex flex-wrap items-center justify-between gap-gutter-sm pt-gutter-xs border-t border-outline-variant">
                  <span class="font-mono text-mono-sm text-on-surface-variant">${escapeHtml(item.docHash)}</span>
                  <a href="#/conflict-matrix" class="font-label text-label-lg text-primary hover:underline">Inspect Conflict →</a>
                </div>
              </div>
            </div>
          </article>
        `
            )
            .join('')
        : LexForge.shell.renderEmptyState({
            title: 'No Matching Mapping Cards',
            message: 'No sample statutory cards match the selected framework filter.',
            actionLabel: 'Show All Frameworks',
            actionAttr: 'data-action="filter-mapping" data-framework-id="all"',
          });

    return `
      <!-- Filter Toolbar -->
      <div class="flex flex-wrap items-center justify-between gap-gutter-sm">
        <p class="font-body text-body-sm text-on-surface-variant">
          Active Feature Context: <span class="font-label text-on-surface">${escapeHtml(state.analysisForm.featureName)}</span> (Illustrative Demo)
        </p>
        ${
          filter !== 'all'
            ? `<button type="button" data-action="filter-mapping" data-framework-id="all" class="font-label text-label-sm text-primary hover:underline cursor-pointer">Clear Filter (Show All)</button>`
            : '<span class="font-mono text-mono-sm text-outline">Click a framework card to filter</span>'
        }
      </div>

      <!-- Applicable Regulations Summary Strip -->
      <section aria-label="Sample Regulatory Frameworks" class="grid grid-cols-1 md:grid-cols-3 gap-gutter-md items-stretch">
        ${summaryCards}
      </section>

      <!-- Evidence Cards -->
      <section class="flex flex-col gap-gutter-md">
        ${evidenceHtml}
      </section>
    `;
  }

  LexForge.views = LexForge.views || {};
  LexForge.views.regulatoryMapping = renderRegulatoryMapping;
})(window);
