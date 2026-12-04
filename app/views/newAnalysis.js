/**
 * Screen 2: New Analysis View
 * Matches lexforge_new_analysis/code.html with reactive checkboxes, scenario presets,
 * inline form validation error state, and simulated analysis loading transition.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderNewAnalysis(state) {
    const { JURISDICTIONS, FRAMEWORKS, EXAMPLE_SCENARIOS } = LexForge.DATA;
    const { escapeHtml } = LexForge.store;
    const form = state.analysisForm;

    if (form.isSubmitting) {
      return LexForge.shell.renderLoadingState(
        `Staging Analysis for "${form.featureName || 'Feature'}"...`,
        'Preparing illustrative Regulatory Mapping preview (Phase 1 frontend — no live legal engine connected).'
      );
    }

    const jurisdictionCheckboxes = JURISDICTIONS.map((jur) => {
      const checked = form.jurisdictions.includes(jur.id);
      const borderClass = checked ? 'border-primary' : 'border-outline-variant';
      return `
        <label class="flex items-center gap-gutter-sm p-3 rounded bg-surface-container-low border ${borderClass} cursor-pointer hover:bg-surface-container-high transition-colors duration-state-change">
          <input
            type="checkbox"
            data-action="toggle-jurisdiction"
            value="${jur.id}"
            ${checked ? 'checked' : ''}
            class="rounded bg-surface-container border-outline text-primary-container focus:ring-primary"
          >
          <span class="font-body text-body-md text-on-surface">${escapeHtml(jur.label)}</span>
        </label>
      `;
    }).join('');

    const frameworkCheckboxes = FRAMEWORKS.map((fw) => {
      const checked = form.frameworks.includes(fw.id);
      const borderClass = checked ? 'border-primary' : 'border-outline-variant';
      return `
        <label class="flex items-center justify-between p-3 rounded bg-surface-container-low border ${borderClass} cursor-pointer hover:bg-surface-container-high transition-colors duration-state-change">
          <span class="flex items-center gap-gutter-sm">
            <input
              type="checkbox"
              data-action="toggle-framework"
              value="${fw.id}"
              ${checked ? 'checked' : ''}
              class="rounded bg-surface-container border-outline text-primary-container focus:ring-primary"
            >
            <span class="font-body text-body-md text-on-surface">${escapeHtml(fw.label)}</span>
          </span>
          <span class="font-mono text-mono-sm ${fw.tagClass}">${escapeHtml(fw.tag)}</span>
        </label>
      `;
    }).join('');

    const scenarioCards = EXAMPLE_SCENARIOS.map((sc) => {
      const active = form.selectedScenarioId === sc.id;
      const cls = active
        ? 'bg-surface-container-high border-primary'
        : 'bg-surface-container-low border-outline-variant hover:bg-surface-container-high';
      const badgeTone = active ? 'text-primary' : 'text-on-surface-variant';
      return `
        <button
          type="button"
          data-action="load-scenario"
          data-scenario-id="${sc.id}"
          class="text-left p-gutter-md rounded border transition-colors duration-state-change flex flex-col gap-1.5 cursor-pointer ${cls}"
        >
          <div class="flex items-center justify-between gap-2">
            <span class="font-title text-title-md text-on-surface">${escapeHtml(sc.title)}</span>
            <span class="font-mono text-mono-sm ${badgeTone}">${escapeHtml(sc.badge)}</span>
          </div>
          <p class="font-body text-body-sm text-on-surface-variant">${escapeHtml(sc.summary)}</p>
        </button>
      `;
    }).join('');

    const validationBanner = form.validationError
      ? `
        <div role="alert" class="bg-error-container/50 border border-error rounded p-3 flex items-center justify-between gap-3">
          <div class="flex items-center gap-2 text-on-error-container">
            <span class="material-symbols-outlined text-[18px] text-error" aria-hidden="true">error</span>
            <span class="font-body text-body-sm">${escapeHtml(form.validationError)}</span>
          </div>
          <button type="button" data-action="clear-analysis-error" aria-label="Dismiss error" class="text-on-error-container hover:opacity-80 cursor-pointer">
            <span class="material-symbols-outlined text-[16px]" aria-hidden="true">close</span>
          </button>
        </div>
      `
      : '';

    return `
      <div class="grid grid-cols-1 xl:grid-cols-3 gap-gutter-lg items-start">
        <!-- Main Form Column -->
        <form id="new-analysis-form" data-action="submit-analysis" class="xl:col-span-2 bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-lg" novalidate>
          <div class="flex flex-col gap-1">
            <h2 class="font-headline text-headline-md text-on-surface">Product Feature Specification</h2>
            <p class="font-body text-body-md text-on-surface-variant">Describe the data flows, processing purpose, retention window, and cross-border transfers to preview illustrative conflict mapping.</p>
          </div>

          ${validationBanner}

          <label data-component-id="input-field-text" data-component-type="input-field" data-component-variant="text" class="flex flex-col gap-gutter-xs">
            <span data-design-text-token="label-lg" class="font-label text-label-lg text-on-surface">Feature Name</span>
            <input
              id="feature-name"
              type="text"
              data-input="feature-name"
              value="${escapeHtml(form.featureName)}"
              placeholder="e.g., Global Biometric Fraud Telemetry v2.4"
              class="w-full rounded bg-surface-container-low border border-outline-variant px-gutter-md py-2.5 text-body-md text-on-surface focus:border-primary focus:ring-1 focus:ring-primary focus:outline-none"
            >
          </label>

          <label class="flex flex-col gap-gutter-xs">
            <span class="font-label text-label-lg text-on-surface">Product Feature Description</span>
            <textarea
              id="feature-desc"
              rows="6"
              data-input="feature-desc"
              placeholder="Describe data categories, regional processing nodes, retention period, and automated decisions..."
              class="w-full rounded bg-surface-container-low border border-outline-variant px-gutter-md py-3 text-body-md text-on-surface focus:border-primary focus:ring-1 focus:ring-primary focus:outline-none"
            >${escapeHtml(form.featureDescription)}</textarea>
            <span class="font-body text-body-sm text-on-surface-variant">Include data categories (PII, biometrics), storage regions, and automated decisioning scope.</span>
          </label>

          <!-- Jurisdiction Selection -->
          <div class="flex flex-col gap-gutter-sm">
            <div class="flex items-center justify-between">
              <span class="font-label text-label-lg text-on-surface">Target Jurisdictions</span>
              <span class="font-mono text-mono-sm text-on-surface-variant tabular-nums">${form.jurisdictions.length} selected</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-gutter-sm">
              ${jurisdictionCheckboxes}
            </div>
          </div>

          <!-- Regulatory Framework Selection -->
          <div class="flex flex-col gap-gutter-sm">
            <div class="flex items-center justify-between">
              <span class="font-label text-label-lg text-on-surface">Regulatory Frameworks</span>
              <span class="font-mono text-mono-sm text-on-surface-variant tabular-nums">${form.frameworks.length} selected</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-gutter-sm">
              ${frameworkCheckboxes}
            </div>
          </div>

          <div class="pt-gutter-sm border-t border-outline-variant flex flex-wrap items-center justify-between gap-gutter-md">
            <span class="font-body text-body-sm text-on-surface-variant">Transitions to illustrative statutory mapping, conflict matrix, and target architecture.</span>
            <div class="flex items-center gap-gutter-sm">
              <button
                type="button"
                data-action="reset-analysis-form"
                class="px-gutter-md py-3 rounded bg-surface-container-low border border-outline-variant text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high font-label text-label-lg transition-colors duration-state-change cursor-pointer"
              >
                Clear Form
              </button>
              <button
                type="submit"
                data-component-id="button-primary"
                data-component-type="button"
                data-component-variant="primary"
                class="inline-flex items-center justify-center gap-gutter-sm px-gutter-lg py-3 rounded bg-primary-container text-on-primary-container hover:bg-secondary-container transition-colors duration-state-change cursor-pointer"
              >
                <span class="material-symbols-outlined text-[18px]" aria-hidden="true">bolt</span>
                <span data-design-text-token="label-lg" class="font-label text-label-lg">Analyze Feature</span>
              </button>
            </div>
          </div>
        </form>

        <!-- Example Product Scenarios Sidebar -->
        <aside class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
          <div class="flex flex-col gap-1">
            <h2 class="font-headline text-headline-md text-on-surface">Example Product Scenarios</h2>
            <p class="font-body text-body-sm text-on-surface-variant">Select an illustrative scenario to populate the specification editor and selections.</p>
          </div>

          <div class="flex flex-col gap-gutter-sm">
            ${scenarioCards}
          </div>
        </aside>
      </div>
    `;
  }

  LexForge.views = LexForge.views || {};
  LexForge.views.newAnalysis = renderNewAnalysis;
})(window);
