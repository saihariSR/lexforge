/**
 * Screen 5: Compliance Architecture View
 * Matches lexforge_compliance_architecture/code.html with interactive topology node selection
 * highlighting the corresponding component explanation card.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderComplianceArchitecture(state) {
    const { ARCHITECTURE_DATA } = LexForge.DATA;
    const { escapeHtml } = LexForge.store;
    const selectedId = state.selectedArchNode || 'eu-vault';

    const vaultsHtml = ARCHITECTURE_DATA.vaults
      .map((vault) => {
        const isSelected = selectedId === vault.id;
        const activeRing = isSelected ? 'ring-2 ring-primary/60 bg-surface-container-high' : 'hover:bg-surface-container-high';
        return `
          <button
            type="button"
            data-action="select-arch-node"
            data-node-id="${vault.id}"
            aria-pressed="${isSelected ? 'true' : 'false'}"
            class="text-left bg-surface-container border ${vault.borderClass} ${activeRing} rounded p-3 flex items-center justify-between transition-all duration-state-change cursor-pointer"
          >
            <div>
              <p class="font-title text-title-md text-on-surface">${escapeHtml(vault.name)}</p>
              <p class="font-mono text-mono-sm ${vault.textClass}">${escapeHtml(vault.clause)}</p>
            </div>
            <span class="material-symbols-outlined ${vault.textClass} text-[20px]" aria-hidden="true">database</span>
          </button>
        `;
      })
      .join('');

    const gatesHtml = ARCHITECTURE_DATA.securityGates
      .map((gate) => {
        const isSelected = selectedId === gate.id;
        const activeRing = isSelected ? 'ring-2 ring-primary/60' : 'hover:bg-surface-container-highest';
        return `
          <button
            type="button"
            data-action="select-arch-node"
            data-node-id="${gate.id}"
            aria-pressed="${isSelected ? 'true' : 'false'}"
            class="text-left w-full bg-surface-container-high border ${gate.borderClass} ${activeRing} rounded-md p-gutter-md flex flex-col gap-2 transition-all duration-state-change cursor-pointer"
          >
            <div class="flex items-center gap-2">
              <span class="material-symbols-outlined ${gate.iconClass} text-[20px]" aria-hidden="true">${gate.icon}</span>
              <span class="font-title text-title-md text-on-surface">${escapeHtml(gate.name)}</span>
            </div>
            <p class="font-body text-body-sm text-on-surface-variant">${escapeHtml(gate.summary)}</p>
          </button>
        `;
      })
      .join('');

    const auditSelected = selectedId === ARCHITECTURE_DATA.auditControl.id;
    const auditRing = auditSelected ? 'ring-2 ring-primary/60 bg-surface-container-high' : 'hover:bg-surface-container-high';

    const componentCards = ARCHITECTURE_DATA.components
      .map((comp) => {
        const isHighlighted = selectedId === comp.id;
        const borderClass = isHighlighted ? 'border-primary bg-surface-container-high' : 'border-outline-variant bg-surface-container';
        return `
          <article class="h-full border ${borderClass} rounded-md p-gutter-lg flex flex-col gap-gutter-sm transition-colors duration-state-change">
            <div class="flex flex-col gap-1">
              <div class="flex items-center justify-between gap-2">
                <span class="font-mono text-mono-sm ${comp.refClass}">${escapeHtml(comp.refs)}</span>
                ${
                  isHighlighted
                    ? '<span class="font-mono text-mono-sm px-2 py-0.5 rounded-sm bg-secondary-container text-on-secondary-container">Selected Node</span>'
                    : ''
                }
              </div>
              <h3 class="font-headline text-headline-md text-on-surface">${escapeHtml(comp.title)}</h3>
            </div>
            <p class="font-body text-body-md text-on-surface-variant text-pretty">
              ${escapeHtml(comp.description)}
            </p>
          </article>
        `;
      })
      .join('');

    return `
      <!-- Visual Technical Architecture Diagram -->
      <section class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-gutter-md">
        <header class="flex flex-wrap items-center justify-between gap-gutter-sm">
          <div>
            <h2 class="font-headline text-headline-md text-on-surface">Federated Regional Compliance Topology</h2>
            <p class="font-body text-body-sm text-on-surface-variant">Click any topology node below to highlight its compliance-engineering control card (Illustrative Demo)</p>
          </div>
          <span class="font-mono text-mono-sm px-2.5 py-1 rounded-sm bg-success-container text-on-success-container">4/4 Sample Conflicts Addressed</span>
        </header>

        <!-- Diagram Canvas -->
        <div class="bg-surface-container-lowest border border-outline-variant rounded-md p-gutter-lg overflow-x-auto">
          <div class="min-w-[720px] grid grid-cols-3 gap-gutter-lg items-center">
            <!-- Column 1: Regional Edge & Storage Vaults -->
            <div class="flex flex-col gap-gutter-sm">
              <span class="font-label text-label-sm uppercase text-on-surface-variant text-center">1. Regional Storage Vaults</span>
              ${vaultsHtml}
            </div>

            <!-- Column 2: Encryption, Access Control & Local Inference -->
            <div class="flex flex-col gap-gutter-sm items-center">
              <span class="font-label text-label-sm uppercase text-on-surface-variant text-center">2. Security &amp; Policy Gate</span>
              ${gatesHtml}
            </div>

            <!-- Column 3: Audit Logging & Global Control Plane -->
            <div class="flex flex-col gap-gutter-sm">
              <span class="font-label text-label-sm uppercase text-on-surface-variant text-center">3. Global Audit &amp; Oversight</span>
              <button
                type="button"
                data-action="select-arch-node"
                data-node-id="${ARCHITECTURE_DATA.auditControl.id}"
                aria-pressed="${auditSelected ? 'true' : 'false'}"
                class="text-left bg-surface-container border border-success ${auditRing} rounded-md p-gutter-md flex flex-col gap-2 transition-all duration-state-change cursor-pointer"
              >
                <div class="flex items-center gap-2">
                  <span class="material-symbols-outlined text-success text-[20px]" aria-hidden="true">receipt_long</span>
                  <span class="font-title text-title-md text-on-surface">${escapeHtml(ARCHITECTURE_DATA.auditControl.name)}</span>
                </div>
                <p class="font-body text-body-sm text-on-surface-variant">${escapeHtml(ARCHITECTURE_DATA.auditControl.summary)}</p>
                <span class="font-mono text-mono-sm text-primary">${escapeHtml(ARCHITECTURE_DATA.auditControl.clause)}</span>
              </button>
            </div>
          </div>
        </div>

        <div class="flex flex-wrap items-center justify-between gap-gutter-sm pt-gutter-xs">
          <a href="#/policy-specification" class="inline-flex items-center gap-1.5 font-label text-label-lg text-primary hover:underline">
            <span>Inspect Policy Specification</span>
            <span class="material-symbols-outlined text-[16px]" aria-hidden="true">arrow_forward</span>
          </a>
          <a href="#/amendment-simulator" class="inline-flex items-center gap-1.5 font-label text-label-lg text-on-surface-variant hover:text-on-surface">
            <span class="material-symbols-outlined text-[16px]" aria-hidden="true">science</span>
            <span>Test Amendment Impact</span>
          </a>
        </div>
      </section>

      <!-- 4 Component Explanations -->
      <section class="grid grid-cols-1 md:grid-cols-2 gap-gutter-md items-stretch">
        ${componentCards}
      </section>
    `;
  }

  LexForge.views = LexForge.views || {};
  LexForge.views.complianceArchitecture = renderComplianceArchitecture;
})(window);
