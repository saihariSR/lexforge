/**
 * Screen 7: Amendment Simulator View
 * Matches lexforge_amendment_simulator/code.html with interactive amendment presets,
 * validation error handling, simulated loading state, and dynamic impact diff rendering.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderAmendmentSimulator(state) {
    const { AMENDMENT_SIMULATIONS } = LexForge.DATA;
    const { escapeHtml, getActiveMatter } = LexForge.store;
    const sim = state.simulator;
    const result = sim.activeResult;
    const matter = getActiveMatter();

    const presetButtons = AMENDMENT_SIMULATIONS.map((preset) => {
      const isSelected = sim.selectedPresetId === preset.id;
      const cls = isSelected
        ? 'bg-secondary-container text-on-secondary-container border-primary/60'
        : 'bg-surface-container-low text-on-surface-variant border-outline-variant hover:bg-surface-container-high hover:text-on-surface';
      return `
        <button
          type="button"
          data-action="select-sim-preset"
          data-preset-id="${preset.id}"
          class="px-3 py-1.5 rounded border font-label text-label-sm transition-colors duration-state-change cursor-pointer ${cls}"
        >
          ${escapeHtml(preset.label)}
        </button>
      `;
    }).join('');

    const errorAlert = sim.validationError
      ? `
        <div role="alert" class="bg-error-container/50 border border-error rounded p-3 flex items-center gap-2 text-on-error-container">
          <span class="material-symbols-outlined text-[18px] text-error" aria-hidden="true">error</span>
          <span class="font-body text-body-sm">${escapeHtml(sim.validationError)}</span>
        </div>
      `
      : '';

    const resultsBlock = sim.isSimulating
      ? LexForge.shell.renderLoadingState(
          'Running Hypothetical Amendment Simulation...',
          'Evaluating policy diffs and architectural impact (illustrative frontend simulation).'
        )
      : `
        <!-- Previous vs Updated Requirements -->
        <section class="grid grid-cols-1 lg:grid-cols-2 gap-gutter-md items-stretch">
          <article class="h-full bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-sm">
            <div class="flex items-center justify-between">
              <h3 class="font-headline text-headline-md text-on-surface">Previous Requirement</h3>
              <span class="font-mono text-mono-sm text-on-surface-variant">Baseline (Sample)</span>
            </div>
            <p class="font-body text-body-md text-on-surface-variant text-pretty">
              ${escapeHtml(result.previousRequirement)}
            </p>
          </article>

          <article class="h-full bg-surface-container border ${result.borderClass} rounded-md p-gutter-lg flex flex-col gap-gutter-sm">
            <div class="flex items-center justify-between gap-2">
              <h3 class="font-headline text-headline-md text-on-surface">Updated Requirement (Simulated)</h3>
              <span class="font-label text-label-sm px-2 py-0.5 rounded-sm ${result.badgeClass}">${escapeHtml(result.badgeLabel)}</span>
            </div>
            <p class="font-body text-body-md text-on-surface text-pretty">
              ${escapeHtml(result.updatedRequirement)}
            </p>
          </article>
        </section>

        <!-- Affected Architecture Decisions & Impact Report -->
        <section class="grid grid-cols-1 lg:grid-cols-3 gap-gutter-md items-stretch">
          <article class="lg:col-span-2 bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
            <h3 class="font-headline text-headline-md text-on-surface">Affected Architecture Decisions</h3>
            <div class="flex flex-col gap-gutter-sm">
              ${result.affectedDecisions
                .map(
                  (dec) => `
                <div class="p-gutter-md rounded bg-surface-container-low border ${dec.borderClass} flex items-start justify-between gap-gutter-md">
                  <div>
                    <p class="font-title text-title-md text-on-surface">${escapeHtml(dec.name)}</p>
                    <p class="font-body text-body-sm text-on-surface-variant">${escapeHtml(dec.detail)}</p>
                  </div>
                  <span class="font-label text-label-sm px-2 py-0.5 rounded-sm ${dec.statusClass} shrink-0">${escapeHtml(dec.status)}</span>
                </div>
              `
                )
                .join('')}
            </div>
          </article>

          <article class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col justify-between gap-gutter-md">
            <div class="flex flex-col gap-gutter-sm">
              <h3 class="font-headline text-headline-md text-on-surface">Impact Analysis Report</h3>
              <div class="flex items-center gap-2">
                <span class="font-display text-display-lg ${result.impactTone} tabular-nums">${escapeHtml(result.impactEffort)}</span>
                <span class="font-body text-body-sm text-on-surface-variant">Engineering Effort (Demo)</span>
              </div>
              <p class="font-body text-body-md text-on-surface-variant text-pretty">
                ${escapeHtml(result.impactSummary)}
              </p>
            </div>
            <a href="#/compliance-architecture" class="inline-flex items-center justify-center gap-gutter-sm px-gutter-md py-2.5 rounded bg-surface-container-high text-on-surface border border-outline-variant hover:bg-surface-container-highest transition-colors duration-state-change">
              <span class="font-label text-label-lg">Review Target Architecture</span>
            </a>
          </article>
        </section>
      `;

    return `
      <!-- Hypothetical Amendment Injection Card -->
      <section class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
        <div class="flex flex-wrap items-start justify-between gap-gutter-md">
          <div class="flex flex-col gap-1">
            <h2 class="font-headline text-headline-md text-on-surface">Inject Hypothetical Regulatory Amendment</h2>
            <p class="font-body text-body-sm text-on-surface-variant">Test how illustrative hypothetical amendments alter sample requirements, conflict severity, and architecture controls.</p>
          </div>
          <div class="flex flex-wrap items-center gap-gutter-xs" role="group" aria-label="Sample Amendment Presets">
            ${presetButtons}
          </div>
        </div>

        ${errorAlert}

        <label class="flex flex-col gap-gutter-xs">
          <span class="font-label text-label-lg text-on-surface">Proposed Amendment Clause (Illustrative Hypothetical Draft)</span>
          <textarea
            id="amendment-clause-input"
            data-input="amendment-clause"
            rows="3"
            placeholder="Enter a hypothetical regulatory amendment clause to simulate..."
            class="w-full rounded bg-surface-container-low border border-outline-variant px-gutter-md py-3 font-mono text-mono-sm text-on-surface focus:border-primary focus:ring-1 focus:ring-primary focus:outline-none"
          >${escapeHtml(sim.clauseText)}</textarea>
        </label>

        <div class="flex flex-wrap items-center justify-between gap-gutter-md">
          <span class="font-body text-body-sm text-on-surface-variant">Target Matter: <span class="font-mono text-primary">${escapeHtml(matter.id)}</span> (${escapeHtml(matter.fullName)})</span>
          <button
            type="button"
            data-action="run-simulation"
            data-component-id="button-primary"
            data-component-type="button"
            data-component-variant="primary"
            class="inline-flex items-center justify-center gap-gutter-sm px-gutter-lg py-2.5 rounded bg-primary-container text-on-primary-container hover:bg-secondary-container transition-colors duration-state-change cursor-pointer"
          >
            <span class="material-symbols-outlined text-[18px]" aria-hidden="true">play_arrow</span>
            <span data-design-text-token="label-lg" class="font-label text-label-lg">Simulate Amendment</span>
          </button>
        </div>
      </section>

      ${resultsBlock}
    `;
  }

  LexForge.views = LexForge.views || {};
  LexForge.views.amendmentSimulator = renderAmendmentSimulator;
})(window);
