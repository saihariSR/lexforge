/**
 * Centralized Frontend Application State for LexForge (Phase 1).
 * Manages active route, active matter context, form inputs, filters,
 * loading/empty/error UI states, and interactive feedback.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  const initialScenario = LexForge.DATA.EXAMPLE_SCENARIOS[0];
  const initialSim = LexForge.DATA.AMENDMENT_SIMULATIONS[0];

  const state = {
    activeRoute: '/dashboard',
    routeNotFound: false,
    mobileNavOpen: false,
    uiMode: 'ready', // 'ready' | 'loading' | 'empty' | 'error'
    activeMatterId: 'LF-2026-084',

    // New Analysis form state
    analysisForm: {
      selectedScenarioId: initialScenario.id,
      featureName: initialScenario.featureName,
      featureDescription: initialScenario.description,
      jurisdictions: [...initialScenario.jurisdictions],
      frameworks: [...initialScenario.frameworks],
      validationError: '',
      isSubmitting: false,
    },

    // Regulatory Mapping filter
    mappingFilter: 'all',

    // Conflict Matrix filter
    conflictFilter: 'all', // 'all' | 'critical' | 'conditional'

    // Compliance Architecture selected node
    selectedArchNode: 'eu-vault',

    // Policy Specification export modal
    exportModalOpen: false,

    // Amendment Simulator state
    simulator: {
      selectedPresetId: initialSim.id,
      clauseText: initialSim.clause,
      activeResult: initialSim,
      isSimulating: false,
      validationError: '',
      lastRunAt: null,
    },

    // Evidence Validation filter
    evidenceFilter: 'all', // 'all' | 'matched' | 'insufficient' | 'rejected'

    // Toast notification
    toast: null,
  };

  const listeners = new Set();
  let toastTimer = null;

  function subscribe(fn) {
    listeners.add(fn);
    return () => listeners.delete(fn);
  }

  function notify() {
    listeners.forEach((fn) => fn(state));
  }

  function setState(updater) {
    if (typeof updater === 'function') {
      updater(state);
    } else {
      Object.assign(state, updater);
    }
    notify();
  }

  function showToast(message, tone = 'info') {
    if (toastTimer) clearTimeout(toastTimer);
    state.toast = { message, tone };
    notify();
    toastTimer = setTimeout(() => {
      state.toast = null;
      notify();
    }, 3500);
  }

  function dismissToast() {
    if (toastTimer) clearTimeout(toastTimer);
    state.toast = null;
    notify();
  }

  function escapeHtml(value) {
    return String(value ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function getActiveMatter() {
    return (
      LexForge.DATA.MATTERS.find((m) => m.id === state.activeMatterId) ||
      LexForge.DATA.MATTERS[0]
    );
  }

  LexForge.store = {
    state,
    subscribe,
    setState,
    notify,
    showToast,
    dismissToast,
    escapeHtml,
    getActiveMatter,
  };
})(window);
