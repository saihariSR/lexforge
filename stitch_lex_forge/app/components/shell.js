/**
 * Shared UI Shell & Reusable Components for LexForge.
 * Preserves the exact Stitch dark enterprise layout, colors, typography, and spacing.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderLogo(size) {
    return `
      <svg width="${size}" height="${size}" viewBox="0 0 32 32" fill="none" aria-hidden="true" class="shrink-0">
        <rect width="32" height="32" rx="8" fill="#2563EB"></rect>
        <path d="M9 11L16 7L23 11V17C23 21.5 19.8 24.8 16 26C12.2 24.8 9 21.5 9 17V11Z" stroke="#EEF0FF" stroke-width="2"></path>
        <path d="M13 16H19M16 13V19" stroke="#B4C5FF" stroke-width="2" stroke-linecap="round"></path>
      </svg>
    `;
  }

  function renderMobileHeader(state) {
    const isExpanded = state.mobileNavOpen ? 'true' : 'false';
    return `
      <div class="lg:hidden bg-surface-container-low border-b border-outline-variant px-gutter-md py-3 flex items-center justify-between sticky top-0 z-30">
        <a href="#/dashboard" class="flex items-center gap-gutter-sm">
          ${renderLogo(28)}
          <span class="font-display text-headline-md text-on-surface">LexForge</span>
        </a>
        <button
          type="button"
          data-action="toggle-mobile-nav"
          aria-expanded="${isExpanded}"
          aria-controls="mobile-nav"
          aria-label="Toggle navigation"
          class="inline-flex items-center justify-center w-9 h-9 rounded bg-surface-container text-on-surface border border-outline-variant hover:bg-surface-container-high transition-colors duration-state-change cursor-pointer"
        >
          <span class="material-symbols-outlined text-[20px]" aria-hidden="true">${state.mobileNavOpen ? 'close' : 'menu'}</span>
        </button>
      </div>
    `;
  }

  function renderSidebar(state) {
    const { SCREENS } = LexForge.DATA;
    const { escapeHtml, getActiveMatter } = LexForge.store;
    const matter = getActiveMatter();
    const visibilityClass = state.mobileNavOpen ? 'flex flex-col' : 'hidden lg:flex lg:flex-col';

    const navItems = SCREENS.map((screen) => {
      const isActive = !state.routeNotFound && state.activeRoute === screen.route;
      const baseClasses = isActive
        ? 'bg-secondary-container text-on-secondary-container'
        : 'text-on-surface-variant hover:bg-surface-container hover:text-on-surface transition-colors duration-state-change';
      const ariaCurrent = isActive ? 'aria-current="page"' : '';

      if (screen.badgeCount) {
        return `
          <a href="#${screen.route}" ${ariaCurrent} data-nav-route="${screen.route}" class="flex items-center justify-between gap-gutter-sm px-3 py-2.5 rounded font-label text-label-lg ${baseClasses}">
            <span class="flex items-center gap-gutter-sm">
              <span class="material-symbols-outlined text-[18px]" aria-hidden="true">${screen.icon}</span>
              <span>${escapeHtml(screen.navLabel)}</span>
            </span>
            <span data-component-id="badge-numeric" data-component-type="badge" data-component-variant="numeric" role="status" class="inline-flex items-center justify-center px-2 py-0.5 rounded-full bg-error-container text-on-error-container tabular-nums">
              <span data-design-text-token="label-sm" class="font-label text-label-sm">${screen.badgeCount}</span>
            </span>
          </a>
        `;
      }

      return `
        <a href="#${screen.route}" ${ariaCurrent} data-nav-route="${screen.route}" class="flex items-center gap-gutter-sm px-3 py-2.5 rounded font-label text-label-lg ${baseClasses}">
          <span class="material-symbols-outlined text-[18px]" aria-hidden="true">${screen.icon}</span>
          <span>${escapeHtml(screen.navLabel)}</span>
        </a>
      `;
    }).join('');

    return `
      <aside id="mobile-nav" class="${visibilityClass} lg:w-64 lg:shrink-0 bg-surface-container-low border-r border-outline-variant lg:min-h-screen justify-between">
        <div class="p-gutter-lg flex flex-col gap-gutter-lg">
          <a href="#/dashboard" class="flex items-center gap-gutter-sm group">
            ${renderLogo(32)}
            <div class="flex flex-col">
              <span class="font-display text-headline-md text-on-surface group-hover:text-primary transition-colors duration-state-change">LexForge</span>
              <span class="font-body text-body-sm text-on-surface-variant">Conflict Resolver</span>
            </div>
          </a>

          <nav aria-label="Primary Navigation" class="flex flex-col gap-1">
            ${navItems}
          </nav>
        </div>

        <div class="p-gutter-lg border-t border-outline-variant flex flex-col gap-gutter-sm">
          <div class="bg-surface-container rounded p-3 border border-outline-variant flex flex-col gap-1">
            <div class="flex items-center justify-between">
              <span class="font-label text-label-sm text-on-surface-variant">Active Matter (Demo)</span>
              <span class="w-2 h-2 rounded-full bg-primary" aria-hidden="true"></span>
            </div>
            <span class="font-mono text-mono-sm text-primary tabular-nums">${escapeHtml(matter.id)}</span>
            <span class="font-body text-body-sm text-on-surface truncate" title="${escapeHtml(matter.fullName)}">${escapeHtml(matter.shortName)}</span>
          </div>
        </div>
      </aside>
    `;
  }

  function renderTopHeader(screen, state) {
    const { escapeHtml } = LexForge.store;
    const title = state.routeNotFound
      ? 'Screen Not Found'
      : screen
      ? screen.pageTitle
      : 'Compliance Engineering Dashboard';

    const stateModes = [
      { id: 'ready', label: 'Demo View' },
      { id: 'loading', label: 'Loading' },
      { id: 'empty', label: 'Empty' },
      { id: 'error', label: 'Error' },
    ];

    const stateButtons = stateModes
      .map((m) => {
        const active = state.uiMode === m.id;
        const cls = active
          ? 'bg-secondary-container text-on-secondary-container border-primary/50'
          : 'bg-surface-container text-on-surface-variant border-outline-variant hover:text-on-surface hover:bg-surface-container-high';
        return `
          <button
            type="button"
            data-action="set-ui-mode"
            data-mode="${m.id}"
            class="px-2 py-1 rounded-sm border font-label text-label-sm transition-colors duration-state-change cursor-pointer ${cls}"
          >
            ${m.label}
          </button>
        `;
      })
      .join('');

    return `
      <header class="bg-surface-container-low border-b border-outline-variant px-gutter-lg py-gutter-md flex flex-wrap items-center justify-between gap-gutter-md">
        <div class="flex flex-col gap-0.5">
          <h1 class="font-headline text-headline-lg text-on-surface">${escapeHtml(title)}</h1>
          <p class="font-body text-body-sm text-on-surface-variant">Cross-Jurisdictional Regulatory Conflict Resolver · Phase 1 Frontend</p>
        </div>
        <div class="flex flex-wrap items-center gap-gutter-sm">
          <div class="hidden sm:flex items-center gap-1 bg-surface-container-lowest border border-outline-variant rounded p-1" role="group" aria-label="Preview UI States">
            <span class="font-mono text-mono-sm text-outline px-1.5">State:</span>
            ${stateButtons}
          </div>
          <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-sm bg-info-container text-on-info-container">
            <span class="material-symbols-outlined text-[14px]" aria-hidden="true">info</span>
            <span class="font-label text-label-sm">Illustrative Sample Data (Unverified)</span>
          </span>
          <a href="#/new-analysis" data-component-id="button-with-icon" data-component-type="button" data-component-variant="with-icon" class="inline-flex items-center justify-center gap-gutter-sm px-gutter-md py-2.5 rounded bg-primary-container text-on-primary-container hover:bg-secondary-container transition-colors duration-state-change">
            <span class="material-symbols-outlined text-[18px]" aria-hidden="true">add_circle</span>
            <span data-design-text-token="label-lg" class="font-label text-label-lg">New Compliance Analysis</span>
          </a>
        </div>
      </header>
    `;
  }

  function renderFooter() {
    return `
      <footer class="bg-surface-container-low border-t border-outline-variant px-gutter-lg py-3 flex flex-wrap items-center justify-between gap-gutter-sm">
        <div class="flex items-center gap-gutter-sm text-on-surface-variant">
          <span class="material-symbols-outlined text-[16px] text-primary" aria-hidden="true">gavel</span>
          <span class="font-body text-body-sm">LexForge provides compliance-engineering drafts for informational purposes only and does not constitute formal legal advice.</span>
        </div>
        <span class="font-mono text-mono-sm text-outline">Sample provisions are illustrative, not verified legal findings.</span>
      </footer>
    `;
  }

  function renderLoadingState(title = 'Loading Compliance Workspace...', subtitle = 'Preparing illustrative screen data and layout controls.') {
    const { escapeHtml } = LexForge.store;
    return `
      <section aria-busy="true" aria-live="polite" class="flex flex-col gap-gutter-lg">
        <div class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex items-center justify-between gap-gutter-md">
          <div class="flex items-center gap-gutter-md">
            <span class="material-symbols-outlined text-primary animate-spin text-[24px]" aria-hidden="true">progress_activity</span>
            <div class="flex flex-col gap-0.5">
              <h2 class="font-headline text-headline-md text-on-surface">${escapeHtml(title)}</h2>
              <p class="font-body text-body-sm text-on-surface-variant">${escapeHtml(subtitle)}</p>
            </div>
          </div>
          <button type="button" data-action="set-ui-mode" data-mode="ready" class="px-3 py-1.5 rounded bg-surface-container-high border border-outline-variant font-label text-label-sm text-on-surface hover:bg-surface-container-highest cursor-pointer">
            Cancel Preview
          </button>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-gutter-md">
          ${[1, 2, 3, 4]
            .map(
              () => `
            <div class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-3 animate-pulse">
              <div class="h-4 w-28 rounded bg-surface-container-highest"></div>
              <div class="h-9 w-20 rounded bg-surface-container-high"></div>
              <div class="h-3 w-36 rounded bg-surface-container-highest"></div>
            </div>
          `
            )
            .join('')}
        </div>
        <div class="bg-surface-container border border-outline-variant rounded-md p-gutter-lg flex flex-col gap-4 animate-pulse">
          <div class="h-5 w-64 rounded bg-surface-container-highest"></div>
          <div class="h-24 w-full rounded bg-surface-container-low"></div>
          <div class="h-24 w-full rounded bg-surface-container-low"></div>
        </div>
      </section>
    `;
  }

  function renderEmptyState(options = {}) {
    const { escapeHtml } = LexForge.store;
    const title = options.title || 'No Records Available';
    const message =
      options.message ||
      'No illustrative items match your current view or filter selection. Start a new analysis or restore the demonstration data.';
    const actionLabel = options.actionLabel || 'Restore Demo View';
    const actionAttr = options.actionAttr || 'data-action="set-ui-mode" data-mode="ready"';
    const secondaryHref = options.secondaryHref || '#/new-analysis';
    const secondaryLabel = options.secondaryLabel || 'New Compliance Analysis';

    return `
      <section class="bg-surface-container border border-outline-variant rounded-md p-gutter-xl flex flex-col items-center text-center gap-gutter-md max-w-xl mx-auto my-8">
        <div class="w-12 h-12 rounded-full bg-surface-container-high border border-outline-variant flex items-center justify-center">
          <span class="material-symbols-outlined text-primary text-[24px]" aria-hidden="true">inbox</span>
        </div>
        <div class="flex flex-col gap-1">
          <h2 class="font-headline text-headline-md text-on-surface">${escapeHtml(title)}</h2>
          <p class="font-body text-body-md text-on-surface-variant text-pretty">${escapeHtml(message)}</p>
        </div>
        <div class="flex flex-wrap items-center justify-center gap-gutter-sm pt-2">
          <button type="button" ${actionAttr} class="inline-flex items-center gap-2 px-gutter-md py-2.5 rounded bg-primary-container text-on-primary-container hover:bg-secondary-container font-label text-label-lg transition-colors duration-state-change cursor-pointer">
            <span class="material-symbols-outlined text-[18px]" aria-hidden="true">refresh</span>
            <span>${escapeHtml(actionLabel)}</span>
          </button>
          <a href="${secondaryHref}" class="inline-flex items-center gap-2 px-gutter-md py-2.5 rounded bg-surface-container-low text-on-surface border border-outline-variant hover:bg-surface-container-high font-label text-label-lg transition-colors duration-state-change">
            <span>${escapeHtml(secondaryLabel)}</span>
          </a>
        </div>
      </section>
    `;
  }

  function renderErrorState(options = {}) {
    const { escapeHtml } = LexForge.store;
    const title = options.title || 'Unable to Load Compliance View';
    const message =
      options.message ||
      'A simulated view error occurred. No backend analysis engine is connected in Phase 1; retry loading the illustrative workspace or return to the dashboard.';
    const code = options.code || 'ERR_PHASE1_DEMO_RECOVERY';

    return `
      <section role="alert" class="bg-surface-container border border-error/50 rounded-md p-gutter-xl flex flex-col items-center text-center gap-gutter-md max-w-xl mx-auto my-8">
        <div class="w-12 h-12 rounded-full bg-error-container text-on-error-container flex items-center justify-center">
          <span class="material-symbols-outlined text-[24px]" aria-hidden="true">error</span>
        </div>
        <div class="flex flex-col gap-1">
          <span class="font-mono text-mono-sm text-error">${escapeHtml(code)}</span>
          <h2 class="font-headline text-headline-md text-on-surface">${escapeHtml(title)}</h2>
          <p class="font-body text-body-md text-on-surface-variant text-pretty">${escapeHtml(message)}</p>
        </div>
        <div class="flex flex-wrap items-center justify-center gap-gutter-sm pt-2">
          <button type="button" data-action="set-ui-mode" data-mode="ready" class="inline-flex items-center gap-2 px-gutter-md py-2.5 rounded bg-primary-container text-on-primary-container hover:bg-secondary-container font-label text-label-lg transition-colors duration-state-change cursor-pointer">
            <span class="material-symbols-outlined text-[18px]" aria-hidden="true">refresh</span>
            <span>Retry View</span>
          </button>
          <a href="#/dashboard" class="inline-flex items-center gap-2 px-gutter-md py-2.5 rounded bg-surface-container-low text-on-surface border border-outline-variant hover:bg-surface-container-high font-label text-label-lg transition-colors duration-state-change">
            <span>Return to Dashboard</span>
          </a>
        </div>
      </section>
    `;
  }

  function renderExportModal(state) {
    if (!state.exportModalOpen) return '';
    const { POLICY_DATA } = LexForge.DATA;
    const { escapeHtml, getActiveMatter } = LexForge.store;
    const matter = getActiveMatter();

    return `
      <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-gutter-md" role="dialog" aria-modal="true" aria-labelledby="export-modal-title">
        <div class="w-full max-w-xl bg-surface-container border border-outline-variant rounded-md shadow-xl flex flex-col overflow-hidden">
          <header class="bg-surface-container-high border-b border-outline-variant px-gutter-lg py-gutter-md flex items-center justify-between">
            <div class="flex items-center gap-gutter-sm">
              <span class="material-symbols-outlined text-primary text-[20px]" aria-hidden="true">ios_share</span>
              <h2 id="export-modal-title" class="font-headline text-headline-md text-on-surface">Export Compliance Draft</h2>
            </div>
            <button type="button" data-action="close-export-modal" aria-label="Close modal" class="w-8 h-8 rounded bg-surface-container border border-outline-variant text-on-surface-variant hover:text-on-surface flex items-center justify-center cursor-pointer">
              <span class="material-symbols-outlined text-[18px]" aria-hidden="true">close</span>
            </button>
          </header>
          <div class="p-gutter-lg flex flex-col gap-gutter-md">
            <div class="bg-info-container/40 border border-info/40 rounded p-3 flex items-start gap-2">
              <span class="material-symbols-outlined text-info text-[18px] shrink-0 mt-0.5" aria-hidden="true">info</span>
              <p class="font-body text-body-sm text-on-surface">
                Exports an illustrative compliance-engineering draft for <span class="font-mono text-primary">${escapeHtml(matter.id)}</span> (${escapeHtml(POLICY_DATA.policyId)}). Outputs are clearly watermarked as unverified sample drafts.
              </p>
            </div>
            <div class="bg-surface-container-lowest border border-outline-variant rounded p-3 font-mono text-mono-sm text-on-surface-variant overflow-x-auto">
              <div>Policy: ${escapeHtml(POLICY_DATA.policyId)}</div>
              <div>Matter: ${escapeHtml(matter.fullName)}</div>
              <div>Technical Controls: ${POLICY_DATA.technicalRequirements.length} (Illustrative)</div>
              <div>Rights Protections: ${POLICY_DATA.rightsProtections.length} (Illustrative)</div>
              <div>Corpus Verification: NOT EXECUTED (Phase 1 Frontend)</div>
            </div>
          </div>
          <footer class="bg-surface-container-low border-t border-outline-variant px-gutter-lg py-gutter-md flex flex-wrap items-center justify-end gap-gutter-sm">
            <button type="button" data-action="close-export-modal" class="px-gutter-md py-2 rounded bg-surface-container border border-outline-variant text-on-surface font-label text-label-lg hover:bg-surface-container-high cursor-pointer">
              Cancel
            </button>
            <button type="button" data-action="download-policy-md" class="inline-flex items-center gap-2 px-gutter-md py-2 rounded bg-surface-container-high border border-outline-variant text-on-surface font-label text-label-lg hover:bg-surface-container-highest cursor-pointer">
              <span class="material-symbols-outlined text-[18px]" aria-hidden="true">description</span>
              <span>Download Markdown</span>
            </button>
            <button type="button" data-action="download-policy-json" class="inline-flex items-center gap-2 px-gutter-md py-2 rounded bg-primary-container text-on-primary-container font-label text-label-lg hover:bg-secondary-container cursor-pointer">
              <span class="material-symbols-outlined text-[18px]" aria-hidden="true">data_object</span>
              <span>Download JSON</span>
            </button>
          </footer>
        </div>
      </div>
    `;
  }

  function renderToast(state) {
    if (!state.toast) return '';
    const { escapeHtml } = LexForge.store;
    const toneMap = {
      success: 'bg-success-container text-on-success-container border-success/50',
      error: 'bg-error-container text-on-error-container border-error/50',
      warning: 'bg-warning-container text-on-warning-container border-warning/50',
      info: 'bg-info-container text-on-info-container border-info/50',
    };
    const cls = toneMap[state.toast.tone] || toneMap.info;
    return `
      <div role="status" aria-live="polite" class="fixed bottom-5 right-5 z-50 max-w-md border rounded-md px-4 py-3 shadow-lg flex items-center justify-between gap-3 ${cls}">
        <span class="font-body text-body-sm">${escapeHtml(state.toast.message)}</span>
        <button type="button" data-action="dismiss-toast" aria-label="Dismiss notification" class="opacity-80 hover:opacity-100 cursor-pointer">
          <span class="material-symbols-outlined text-[16px]" aria-hidden="true">close</span>
        </button>
      </div>
    `;
  }

  function renderLayout(screen, mainContentHtml, state) {
    let bodyContent = mainContentHtml;

    if (state.routeNotFound) {
      bodyContent = renderErrorState({
        code: 'HTTP_404_ROUTE_NOT_FOUND',
        title: 'Screen Not Found',
        message: `The requested route "${state.activeRoute}" does not match any of the eight LexForge screens.`,
      });
    } else if (state.uiMode === 'loading') {
      bodyContent = renderLoadingState();
    } else if (state.uiMode === 'empty') {
      bodyContent = renderEmptyState({
        title: `No ${screen ? screen.navLabel : 'Workspace'} Data Loaded`,
        message:
          'This preview shows the empty state for this screen. Restore the illustrative sample data or start a new compliance analysis.',
      });
    } else if (state.uiMode === 'error') {
      bodyContent = renderErrorState();
    }

    return `
      <div class="min-h-screen bg-background text-on-surface flex flex-col lg:flex-row">
        ${renderMobileHeader(state)}
        ${renderSidebar(state)}
        <div class="flex-1 flex flex-col min-w-0">
          ${renderTopHeader(screen, state)}
          <main class="flex-1 p-gutter-lg max-w-[1440px] w-full mx-auto flex flex-col gap-gutter-lg">
            ${bodyContent}
          </main>
          ${renderFooter()}
        </div>
      </div>
      ${renderExportModal(state)}
      ${renderToast(state)}
    `;
  }

  LexForge.shell = {
    renderLayout,
    renderLoadingState,
    renderEmptyState,
    renderErrorState,
  };
})(window);
