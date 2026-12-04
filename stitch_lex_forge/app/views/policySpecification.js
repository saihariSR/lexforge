/**
 * Screen 6: Policy Specification View
 * Matches lexforge_policy_specification/code.html with working Export Compliance Report modal
 * and links to Evidence Validation.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderPolicySpecification() {
    const { POLICY_DATA } = LexForge.DATA;
    const { escapeHtml } = LexForge.store;

    const techReqs = POLICY_DATA.technicalRequirements
      .map(
        (req) => `
      <li class="bg-surface-container-low border border-outline-variant rounded p-gutter-md flex flex-col gap-1">
        <div class="flex items-center justify-between gap-2">
          <span class="font-mono text-mono-sm text-primary">${escapeHtml(req.id)}</span>
          <span class="font-label text-label-sm text-success">${escapeHtml(req.status)}</span>
        </div>
        <p class="font-body text-body-md text-on-surface">${escapeHtml(req.text)}</p>
      </li>
    `
      )
      .join('');

    const rightsList = POLICY_DATA.rightsProtections
      .map(
        (item) => `
      <li class="bg-surface-container-low border border-outline-variant rounded p-gutter-md flex flex-col gap-1">
        <span class="font-title text-title-md text-on-surface">${escapeHtml(item.title)}</span>
        <p class="font-body text-body-md text-on-surface-variant">${escapeHtml(item.text)}</p>
      </li>
    `
      )
      .join('');

    const evidenceRefs = POLICY_DATA.evidenceReferences
      .map(
        (ref) => `
      <a href="#/evidence-validation" class="p-3 rounded bg-surface-container-low border border-outline-variant hover:border-primary/60 hover:bg-surface-container-high transition-colors duration-state-change flex flex-col gap-1">
        <span class="font-mono text-mono-sm ${ref.tone}">${escapeHtml(ref.clause)}</span>
        <span class="font-body text-body-sm text-on-surface-variant">${escapeHtml(ref.note)}</span>
      </a>
    `
      )
      .join('');

    return `
      <!-- Formal Policy Document Header -->
      <section class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-wrap items-center justify-between gap-gutter-md">
        <div class="flex flex-col gap-1">
          <div class="flex flex-wrap items-center gap-gutter-sm">
            <span class="font-mono text-mono-md text-primary">${escapeHtml(POLICY_DATA.policyId)}</span>
            <span class="font-label text-label-sm px-2 py-0.5 rounded-sm bg-warning-container text-on-warning-container">${escapeHtml(POLICY_DATA.statusBadge)}</span>
          </div>
          <h2 class="font-headline text-headline-md text-on-surface">${escapeHtml(POLICY_DATA.title)}</h2>
        </div>
        <button
          type="button"
          data-action="open-export-modal"
          data-component-id="button-primary"
          data-component-type="button"
          data-component-variant="primary"
          class="inline-flex items-center justify-center gap-gutter-sm px-gutter-md py-2.5 rounded bg-primary-container text-on-primary-container hover:bg-secondary-container transition-colors duration-state-change cursor-pointer"
        >
          <span class="material-symbols-outlined text-[18px]" aria-hidden="true">ios_share</span>
          <span data-design-text-token="label-lg" class="font-label text-label-lg">Export Compliance Report</span>
        </button>
      </section>

      <!-- Policy Sections -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-gutter-lg items-start">
        <div class="lg:col-span-2 flex flex-col gap-gutter-md">
          <article class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
            <h3 class="font-headline text-headline-md text-on-surface border-b border-outline-variant pb-gutter-sm">1. Mandatory Technical Requirements (Illustrative)</h3>
            <ul class="flex flex-col gap-gutter-sm">
              ${techReqs}
            </ul>
          </article>

          <article class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
            <h3 class="font-headline text-headline-md text-on-surface border-b border-outline-variant pb-gutter-sm">2. Mandatory Rights Protection (Illustrative)</h3>
            <ul class="flex flex-col gap-gutter-sm">
              ${rightsList}
            </ul>
          </article>
        </div>

        <!-- Evidence References Sidebar -->
        <aside class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
          <div class="flex items-center justify-between border-b border-outline-variant pb-gutter-sm">
            <h3 class="font-headline text-headline-md text-on-surface">Evidence References</h3>
            <span class="font-mono text-mono-sm text-outline">Sample</span>
          </div>
          <div class="flex flex-col gap-gutter-sm">
            ${evidenceRefs}
          </div>
          <a href="#/evidence-validation" class="inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded bg-surface-container-low border border-outline-variant text-primary hover:bg-surface-container-high font-label text-label-lg transition-colors duration-state-change">
            <span class="material-symbols-outlined text-[16px]" aria-hidden="true">fact_check</span>
            <span>Open Evidence Validation</span>
          </a>
        </aside>
      </div>
    `;
  }

  LexForge.views = LexForge.views || {};
  LexForge.views.policySpecification = renderPolicySpecification;
})(window);
