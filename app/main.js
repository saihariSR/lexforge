/**
 * Main Application Entry & Event Controller for LexForge Phase 1.
 */
(function (global) {
  const LexForge = (global.LexForge = global.LexForge || {});

  function renderApp() {
    const root = document.getElementById('lexforge-app');
    if (!root) return;

    const { state } = LexForge.store;
    const screen = LexForge.DATA.SCREENS.find((s) => s.route === state.activeRoute) || null;
    const viewRenderer = LexForge.router.getRendererForRoute(state.activeRoute);
    const viewHtml = viewRenderer ? viewRenderer(state) : '';

    root.innerHTML = LexForge.shell.renderLayout(screen, viewHtml, state);
  }

  function triggerDownload(filename, content, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function buildPolicyMarkdown() {
    const { POLICY_DATA } = LexForge.DATA;
    const matter = LexForge.store.getActiveMatter();
    return [
      `# ${POLICY_DATA.title}`,
      ``,
      `- **Policy ID:** ${POLICY_DATA.policyId}`,
      `- **Active Matter:** ${matter.id} (${matter.fullName})`,
      `- **Status:** ${POLICY_DATA.statusBadge}`,
      `- **Notice:** Illustrative compliance-engineering draft only. Not verified legal advice or corpus-checked findings.`,
      ``,
      `## 1. Mandatory Technical Requirements (Illustrative)`,
      ...POLICY_DATA.technicalRequirements.map((r) => `- **${r.id}** (${r.status}): ${r.text}`),
      ``,
      `## 2. Mandatory Rights Protection (Illustrative)`,
      ...POLICY_DATA.rightsProtections.map((p) => `- **${p.title}**: ${p.text}`),
      ``,
      `## Evidence References (Illustrative Samples)`,
      ...POLICY_DATA.evidenceReferences.map((e) => `- \`${e.clause}\`: ${e.note}`),
    ].join('\n');
  }

  function buildPolicyJson() {
    const { POLICY_DATA } = LexForge.DATA;
    const matter = LexForge.store.getActiveMatter();
    return JSON.stringify(
      {
        disclaimer:
          'ILLUSTRATIVE SAMPLE DRAFT ONLY. Not formal legal advice and not verified against an authoritative statutory corpus.',
        corpusVerified: false,
        matterId: matter.id,
        matterName: matter.fullName,
        policy: POLICY_DATA,
      },
      null,
      2
    );
  }

  function handleClick(event) {
    const actionEl = event.target.closest('[data-action]');
    if (!actionEl) return;

    const action = actionEl.getAttribute('data-action');
    const { store, DATA, router } = LexForge;

    switch (action) {
      case 'toggle-mobile-nav':
        store.setState((s) => {
          s.mobileNavOpen = !s.mobileNavOpen;
        });
        break;

      case 'set-ui-mode': {
        const mode = actionEl.getAttribute('data-mode') || 'ready';
        store.setState((s) => {
          s.uiMode = mode;
          s.routeNotFound = false;
        });
        break;
      }

      case 'select-matter': {
        const matterId = actionEl.getAttribute('data-matter-id');
        if (matterId) {
          store.setState((s) => {
            s.activeMatterId = matterId;
          });
          store.showToast(`Active sample matter switched to ${matterId}`, 'info');
        }
        break;
      }

      case 'load-scenario': {
        const scenarioId = actionEl.getAttribute('data-scenario-id');
        const scenario = DATA.EXAMPLE_SCENARIOS.find((sc) => sc.id === scenarioId);
        if (scenario) {
          store.setState((s) => {
            s.analysisForm.selectedScenarioId = scenario.id;
            s.analysisForm.featureName = scenario.featureName;
            s.analysisForm.featureDescription = scenario.description;
            s.analysisForm.jurisdictions = [...scenario.jurisdictions];
            s.analysisForm.frameworks = [...scenario.frameworks];
            s.analysisForm.validationError = '';
          });
          store.showToast(`Loaded illustrative scenario: ${scenario.title}`, 'info');
        }
        break;
      }

      case 'reset-analysis-form':
        store.setState((s) => {
          s.analysisForm.selectedScenarioId = '';
          s.analysisForm.featureName = '';
          s.analysisForm.featureDescription = '';
          s.analysisForm.jurisdictions = [];
          s.analysisForm.frameworks = [];
          s.analysisForm.validationError = '';
        });
        break;

      case 'clear-analysis-error':
        store.setState((s) => {
          s.analysisForm.validationError = '';
        });
        break;

      case 'filter-mapping': {
        const fwId = actionEl.getAttribute('data-framework-id') || 'all';
        store.setState((s) => {
          s.mappingFilter = s.mappingFilter === fwId && fwId !== 'all' ? 'all' : fwId;
        });
        break;
      }

      case 'filter-conflicts': {
        const filter = actionEl.getAttribute('data-filter') || 'all';
        store.setState((s) => {
          s.conflictFilter = filter;
        });
        break;
      }

      case 'select-arch-node': {
        const nodeId = actionEl.getAttribute('data-node-id');
        if (nodeId) {
          store.setState((s) => {
            s.selectedArchNode = nodeId;
          });
        }
        break;
      }

      case 'open-export-modal':
        store.setState((s) => {
          s.exportModalOpen = true;
        });
        break;

      case 'close-export-modal':
        store.setState((s) => {
          s.exportModalOpen = false;
        });
        break;

      case 'download-policy-md':
        triggerDownload('lexforge-illustrative-policy.md', buildPolicyMarkdown(), 'text/markdown;charset=utf-8');
        store.setState((s) => {
          s.exportModalOpen = false;
        });
        store.showToast('Downloaded illustrative Markdown policy draft.', 'success');
        break;

      case 'download-policy-json':
        triggerDownload('lexforge-illustrative-policy.json', buildPolicyJson(), 'application/json;charset=utf-8');
        store.setState((s) => {
          s.exportModalOpen = false;
        });
        store.showToast('Downloaded illustrative JSON policy draft.', 'success');
        break;

      case 'select-sim-preset': {
        const presetId = actionEl.getAttribute('data-preset-id');
        const preset = DATA.AMENDMENT_SIMULATIONS.find((p) => p.id === presetId);
        if (preset) {
          store.setState((s) => {
            s.simulator.selectedPresetId = preset.id;
            s.simulator.clauseText = preset.clause;
            s.simulator.activeResult = preset;
            s.simulator.validationError = '';
          });
        }
        break;
      }

      case 'run-simulation': {
        const text = (store.state.simulator.clauseText || '').trim();
        if (!text) {
          store.setState((s) => {
            s.simulator.validationError =
              'Please enter a hypothetical amendment clause before running the simulation.';
          });
          return;
        }

        const matchedPreset =
          DATA.AMENDMENT_SIMULATIONS.find((p) => p.id === store.state.simulator.selectedPresetId) ||
          DATA.AMENDMENT_SIMULATIONS[0];

        const customResult =
          text === matchedPreset.clause
            ? matchedPreset
            : {
                ...matchedPreset,
                badgeLabel: 'Simulated Custom Draft',
                badgeClass: 'bg-info-container text-on-info-container',
                borderClass: 'border-primary',
                updatedRequirement: `Simulated preview against custom amendment text: "${text.slice(0, 180)}${
                  text.length > 180 ? '...' : ''
                }" (Illustrative frontend preview — no AI analysis engine connected).`,
              };

        store.setState((s) => {
          s.simulator.validationError = '';
          s.simulator.isSimulating = true;
        });

        setTimeout(() => {
          store.setState((s) => {
            s.simulator.isSimulating = false;
            s.simulator.activeResult = customResult;
            s.simulator.lastRunAt = new Date().toISOString();
          });
          store.showToast('Illustrative amendment simulation updated.', 'success');
        }, 450);
        break;
      }

      case 'filter-evidence': {
        const filter = actionEl.getAttribute('data-filter') || 'all';
        store.setState((s) => {
          s.evidenceFilter = filter;
        });
        break;
      }

      case 'dismiss-toast':
        store.dismissToast();
        break;

      default:
        break;
    }

    // Ensure router reference remains intact if needed
    void router;
  }

  function handleChange(event) {
    const target = event.target;
    const action = target.getAttribute('data-action');
    if (!action) return;

    const { store } = LexForge;

    if (action === 'toggle-jurisdiction') {
      const value = target.value;
      store.setState((s) => {
        const list = s.analysisForm.jurisdictions;
        if (target.checked && !list.includes(value)) {
          list.push(value);
        } else if (!target.checked) {
          s.analysisForm.jurisdictions = list.filter((id) => id !== value);
        }
        s.analysisForm.validationError = '';
      });
    } else if (action === 'toggle-framework') {
      const value = target.value;
      store.setState((s) => {
        const list = s.analysisForm.frameworks;
        if (target.checked && !list.includes(value)) {
          list.push(value);
        } else if (!target.checked) {
          s.analysisForm.frameworks = list.filter((id) => id !== value);
        }
        s.analysisForm.validationError = '';
      });
    }
  }

  function handleInput(event) {
    const target = event.target;
    const inputKind = target.getAttribute('data-input');
    if (!inputKind) return;

    const { state } = LexForge.store;
    // Update state in-place without triggering a full DOM re-render so focus/caret stay intact
    if (inputKind === 'feature-name') {
      state.analysisForm.featureName = target.value;
      if (state.analysisForm.validationError) {
        LexForge.store.setState((s) => {
          s.analysisForm.validationError = '';
        });
      }
    } else if (inputKind === 'feature-desc') {
      state.analysisForm.featureDescription = target.value;
      if (state.analysisForm.validationError) {
        LexForge.store.setState((s) => {
          s.analysisForm.validationError = '';
        });
      }
    } else if (inputKind === 'amendment-clause') {
      state.simulator.clauseText = target.value;
      if (state.simulator.validationError) {
        LexForge.store.setState((s) => {
          s.simulator.validationError = '';
        });
      }
    }
  }

  function handleSubmit(event) {
    const form = event.target.closest('form[data-action="submit-analysis"]');
    if (!form) return;
    event.preventDefault();

    const { store, router } = LexForge;
    const { featureName, featureDescription, jurisdictions, frameworks } = store.state.analysisForm;

    if (!featureName.trim() || !featureDescription.trim()) {
      store.setState((s) => {
        s.analysisForm.validationError =
          'Feature Name and Product Feature Description are required to preview an analysis.';
      });
      return;
    }

    if (jurisdictions.length === 0 || frameworks.length === 0) {
      store.setState((s) => {
        s.analysisForm.validationError =
          'Select at least one Target Jurisdiction and one Regulatory Framework.';
      });
      return;
    }

    store.setState((s) => {
      s.analysisForm.validationError = '';
      s.analysisForm.isSubmitting = true;
    });

    setTimeout(() => {
      store.setState((s) => {
        s.analysisForm.isSubmitting = false;
        s.mappingFilter = 'all';
      });
      router.navigate('/regulatory-mapping');
      store.showToast(
        `Loaded illustrative mapping preview for "${featureName.trim()}"`,
        'success'
      );
    }, 450);
  }

  function handleKeydown(event) {
    if (event.key === 'Escape') {
      const { store } = LexForge;
      if (store.state.exportModalOpen || store.state.mobileNavOpen) {
        store.setState((s) => {
          s.exportModalOpen = false;
          s.mobileNavOpen = false;
        });
      }
    }
  }

  function init() {
    LexForge.store.subscribe(renderApp);
    document.addEventListener('click', handleClick);
    document.addEventListener('change', handleChange);
    document.addEventListener('input', handleInput);
    document.addEventListener('submit', handleSubmit);
    document.addEventListener('keydown', handleKeydown);
    global.addEventListener('hashchange', LexForge.router.syncRoute);

    if (!global.location.hash) {
      global.location.replace('#/dashboard');
    }
    LexForge.router.syncRoute();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})(window);
