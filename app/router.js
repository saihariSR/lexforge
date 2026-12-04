/**
 * Hash-Based Client Router for LexForge Phase 1.
 * Maps all eight Stitch screens to clean hash routes (#/dashboard, etc.)
 * and handles invalid routes gracefully.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  const ROUTE_VIEW_MAP = {
    '/dashboard': () => LexForge.views.dashboard,
    '/new-analysis': () => LexForge.views.newAnalysis,
    '/regulatory-mapping': () => LexForge.views.regulatoryMapping,
    '/conflict-matrix': () => LexForge.views.conflictMatrix,
    '/compliance-architecture': () => LexForge.views.complianceArchitecture,
    '/policy-specification': () => LexForge.views.policySpecification,
    '/amendment-simulator': () => LexForge.views.amendmentSimulator,
    '/evidence-validation': () => LexForge.views.evidenceValidation,
  };

  function parseHash() {
    const raw = global.location.hash || '';
    if (!raw || raw === '#' || raw === '#/') {
      return '/dashboard';
    }
    const clean = raw.startsWith('#') ? raw.slice(1) : raw;
    return clean.startsWith('/') ? clean : `/${clean}`;
  }

  function navigate(route) {
    const normalized = route.startsWith('/') ? route : `/${route}`;
    if (global.location.hash !== `#${normalized}`) {
      global.location.hash = `#${normalized}`;
    } else {
      syncRoute();
    }
  }

  function syncRoute() {
    const route = parseHash();
    const isKnown = Object.prototype.hasOwnProperty.call(ROUTE_VIEW_MAP, route);
    const screen = LexForge.DATA.SCREENS.find((s) => s.route === route) || null;

    document.title = screen
      ? `LexForge — ${screen.navLabel}`
      : 'LexForge — Screen Not Found';

    LexForge.store.setState((s) => {
      s.activeRoute = route;
      s.routeNotFound = !isKnown;
      s.mobileNavOpen = false;
    });

    global.scrollTo({ top: 0, behavior: 'auto' });
  }

  function getRendererForRoute(route) {
    const getter = ROUTE_VIEW_MAP[route];
    return getter ? getter() : null;
  }

  LexForge.router = {
    parseHash,
    navigate,
    syncRoute,
    getRendererForRoute,
  };
})(window);
